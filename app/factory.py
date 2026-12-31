"""The production line: story -> script -> video -> checks -> approval -> post.

Two threads work in the background: one writes and films (one video at a time), one sends approved videos when they are due.
Every step is saved, so the line carries on after a restart.
"""

from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timezone

from . import publish, review, store, writer
from .brief import find_claims
from .cast import CAST, choose_outfit
from .render import render_video
from .schemas import Brief, Episode, EpisodeIn, Post

log = logging.getLogger(__name__)
MOST_FIXES = 2                              # the AI corrects its own work at most this often, then a person decides
wake = threading.Event()
_stop = threading.Event()
_threads: list[threading.Thread] = []


class NotNow(Exception):
    """This step is not possible in the episode's current state."""


def need(ep: Episode, *states: str) -> None:
    if ep.status not in states:
        raise NotNow(f"This episode is '{ep.status}'. That step needs: {', '.join(states)}.")


# ------------------------------------------------------------------ what people and agents can do

def submit(data: EpisodeIn) -> Episode:
    ep = store.add(data)
    wake.set()
    return ep


def edit(eid: str, brief: Brief, title: str, who: str) -> Episode:
    """A new script. Any earlier approval is gone, because the video has to be filmed again."""
    def fn(ep: Episode):
        need(ep, "script", "review", "approved", "rejected", "failed")
        if any(p.status in ("sending", "processing") for p in ep.posts):
            raise NotNow("A post is being sent right now. Try again in a minute.")
        brief.presenter = ep.character
        brief.claims_flags = find_claims(" ".join([brief.hook, brief.caption] + [b.voiceover for b in brief.beats]))
        ep.brief, ep.outfit, ep.title, ep.brief_source, ep.status = brief, brief.outfit, title or ep.title, "user", "script"
        ep.checks, ep.has_video, ep.reviewed_by, ep.error = review.check_script(ep), False, "", ""
        ep.posts = [p for p in ep.posts if p.status != "waiting"]
    return store.change(eid, fn, who, "script edited")


def film(eid: str, who: str) -> Episode:
    def fn(ep: Episode):
        need(ep, "script", "rejected", "failed")
        if not ep.brief:
            ep.status = "writing"          # writing failed before; start there
            return
        ep.status, ep.error, ep.reviewed_by = "queued", "", ""
    ep = store.change(eid, fn, who, "sent to filming")
    wake.set()
    return ep


def rewrite(eid: str, note: str, who: str, then_film: bool = False) -> Episode:
    """Ask the AI writer to change the script. The result waits for someone to read it, or is filmed right away."""
    need(store.get(eid), "script", "review", "rejected", "failed")
    ep = store.change(eid, lambda e: setattr(e, "status", "writing"), who, f"rewrite: {note[:200]}")
    try:
        writer.write(ep, note)
    except Exception:
        store.change(eid, lambda e: setattr(e, "status", "script" if e.brief else "failed"))
        raise

    checks = proofread(ep, f"The owner also asked for this: {note}")

    def fn(e: Episode):
        e.brief, e.verify, e.title, e.brief_source = ep.brief, ep.verify, ep.title, ep.brief_source
        e.checks = checks
        go = then_film and not blocked(e.checks)
        e.status, e.has_video, e.reviewed_by, e.review_note, e.error, e.fixes = "queued" if go else "script", False, "", "", "", 0
        e.posts = [p for p in e.posts if p.status != "waiting"]
    ep = store.change(eid, fn, "AI writer", "script rewritten")
    wake.set()
    return ep


def approve(eid: str, who: str, note: str = "") -> Episode:
    def fn(ep: Episode):
        need(ep, "review", "rejected")
        if not ep.has_video:
            raise NotNow("There is no video to approve yet.")
        ep.status, ep.reviewed_by, ep.review_note = "approved", who, note
    ep = store.change(eid, fn, who, "approved")
    wake.set()
    return ep


def reject(eid: str, who: str, note: str) -> Episode:
    def fn(ep: Episode):
        need(ep, "review", "approved", "script")
        if any(p.status in ("sending", "processing") for p in ep.posts):
            raise NotNow("A post is being sent right now.")
        ep.status, ep.reviewed_by, ep.review_note = "rejected", who, note
        ep.posts = [p for p in ep.posts if p.status != "waiting"]
    return store.change(eid, fn, who, f"rejected: {note[:200]}")


def post(eid: str, wanted: Post, who: str) -> Episode:
    at = None
    if wanted.at:
        t = datetime.fromisoformat(wanted.at.replace("Z", "+00:00"))
        if t.tzinfo is None:
            raise ValueError("Give the time with a time zone.")
        at = t.astimezone(timezone.utc).isoformat(timespec="seconds")

    def fn(ep: Episode):
        need(ep, "approved")
        if any(p.platform == wanted.platform and p.status not in ("failed",) for p in ep.posts):
            raise NotNow(f"There already is a {wanted.platform} post for this video.")
        if not publish.account_for(wanted.platform, ep.character):
            raise NotNow(f"Connect a {wanted.platform} account first.")
        ep.posts = [p for p in ep.posts if p.platform != wanted.platform] + [Post(platform=wanted.platform, privacy=wanted.privacy, at=at)]
    ep = store.change(eid, fn, who, f"{wanted.platform} post planned" + (f" for {at}" if at else ""))
    wake.set()
    return ep


def cancel_post(eid: str, platform: str, who: str) -> Episode:
    """Take back a planned post, or clear one that failed or whose result is unknown."""
    def fn(ep: Episode):
        if any(p.platform == platform and p.status in ("sending", "processing", "posted", "in_inbox") for p in ep.posts):
            raise NotNow("It has already been sent.")
        ep.posts = [p for p in ep.posts if p.platform != platform]
    return store.change(eid, fn, who, f"{platform} post removed")


# ------------------------------------------------------------------ the work itself

def blocked(checks) -> bool:
    return any(not c.ok and c.level == "must" for c in checks)


def proofread(ep: Episode, wish: str = "") -> list:
    """The checks a script can pass before it is filmed."""
    return review.check_script(ep) + ([review.compare(ep, wish)] if ep.brief_source == "llm" else [])


def write_script(ep: Episode) -> None:
    text = f"{ep.title} {ep.story} {ep.context}"
    if ep.character == "auto":
        ep.character = writer.pick_character(text)
    if ep.outfit == "auto":
        ep.outfit = choose_outfit(ep.character, f"{ep.title} {ep.story}")
    writer.write(ep)
    checks = proofread(ep)
    while ep.brief_source == "llm" and ep.fixes < MOST_FIXES:            # broke a field rule, or made something up: write it again
        wrong = ["This breaks a rule and must change: " + c.detail for c in checks if not c.ok and c.level == "must"] + [c.fix for c in checks if not c.ok and c.fix]
        if not wrong:
            break
        ep.fixes += 1
        try:
            writer.write(ep, "; ".join(wrong))
        except RuntimeError:
            break
        checks = proofread(ep)
    stop = blocked(checks)

    def fn(e: Episode):
        for k in ("character", "outfit", "title", "brief", "brief_source", "verify"):
            setattr(e, k, getattr(ep, k))
        e.checks, e.fixes = checks, 0
        e.status = "script" if e.check_script_first or stop else "queued"
    store.change(ep.id, fn, CAST[ep.character].name, "script written" + (", stopped by the field rules" if stop else ""))


def make_video(ep: Episode) -> None:
    store.change(ep.id, lambda e: setattr(e, "status", "rendering"), what="filming")
    if not CAST[ep.character].ready(ep.outfit):
        raise RuntimeError(f"{CAST[ep.character].name}'s pictures are not installed yet.")
    began, out = time.time(), store.video(ep.id)
    _, voice = render_video(ep.brief, ep.title, ep.language, store.EPISODES / f"{ep.id}_work", out, ep.target_seconds, None, ep.use_voice)

    def filmed(e: Episode):
        e.status, e.has_video, e.has_voice = "checking", True, voice
    ep = store.change(ep.id, filmed, what=f"filmed in {time.time() - began:.0f} s")
    check_video(ep)


def check_video(ep: Episode) -> None:
    checks, seconds = review.check(ep, store.video(ep.id))
    if correct(ep, checks):
        return

    def checked(e: Episode):
        e.checks, e.seconds, e.status = checks, seconds, "review"
        if review.ai_may_approve(e):
            e.status, e.reviewed_by = "approved", "AI reviewer"
    store.change(ep.id, checked, what=f"checked: {sum(c.ok for c in checks)} of {len(checks)} fine")


def correct(ep: Episode, checks) -> bool:
    """The AI reviewer found something a new script can solve: change it and film again, without asking anyone."""
    fix = "; ".join(c.fix for c in checks if not c.ok and c.fix)
    if not fix or ep.brief_source != "llm" or ep.fixes >= MOST_FIXES:
        return False
    try:
        writer.write(ep, fix)
    except Exception:
        log.exception("Could not correct %s; a person decides", ep.id)
        return False
    script = proofread(ep)
    if blocked(script):
        return False

    def fn(e: Episode):
        e.brief, e.verify, e.checks, e.fixes, e.status, e.has_video = ep.brief, ep.verify, script, e.fixes + 1, "queued", False
    store.change(ep.id, fn, "AI reviewer", f"asked for a correction: {fix[:200]}")
    return True


def work_once() -> bool:
    """Do the next piece of writing or filming, oldest first. Returns False when there is nothing to do."""
    todo = [e for e in reversed(store.everyone()) if e.status in ("writing", "queued", "checking")]
    if not todo:
        return False
    ep = min(todo, key=lambda e: ["checking", "writing", "queued"].index(e.status))
    try:
        {"writing": write_script, "queued": make_video, "checking": check_video}[ep.status](ep)
    except Exception as e:
        log.exception("Episode %s failed", ep.id)
        reason = str(e)[:300] or type(e).__name__

        def fn(x: Episode):
            x.status, x.error = "failed", reason
        try:
            store.change(ep.id, fn, what="failed")
        except KeyError:
            pass                                      # deleted while it was being made
    return True


def post_once() -> None:
    """Send what is due, and ask TikTok about videos it is still processing."""
    now = store.now()
    for ep in store.everyone():
        for p in ep.posts:
            due = p.status == "waiting" and ep.status == "approved" and (not p.at or p.at <= now)
            if not due and p.status != "processing":
                continue

            def put(e: Episode, new=p):
                e.posts = [new if q.platform == new.platform else q for q in e.posts]

            def claim(e: Episode, new=p):              # approval may have been withdrawn a moment ago
                need(e, "approved")
                if not any(q.platform == new.platform and q.status == "waiting" for q in e.posts):
                    raise NotNow("The post was removed.")
                new.status = "sending"
                put(e, new)
            try:
                if due:
                    store.change(ep.id, claim)
                    publish.send(ep, p, store.video(ep.id))
                    p.error = ""
                    store.change(ep.id, put, what=f"sent to {p.platform}")
                else:
                    account = publish.account_for(p.platform, ep.character)
                    if account:
                        publish.follow_tiktok(p, account)
                        if p.status != "processing":
                            store.change(ep.id, put, what=f"{p.platform}: {p.status.replace('_', ' ')}")
            except (NotNow, KeyError):
                continue
            except Exception as e:
                if not due:
                    log.warning("Could not ask %s about %s: %s", p.platform, ep.id, e)
                    continue
                known = isinstance(e, publish.PostError)
                if not known:
                    log.exception("Posting %s failed", ep.id)
                p.status = "failed" if known and e.sure else "unknown"
                p.error = str(e) if known else "Something went wrong while sending. Look at the account before sending it again."
                store.change(ep.id, put, what=f"{p.platform} post {p.status}")


def recover() -> None:
    """After a restart: film again what was cut off, but never send a post twice."""
    for ep in store.everyone():
        if ep.status == "rendering":
            store.change(ep.id, lambda e: setattr(e, "status", "queued"), what="restarted")
        if any(p.status == "sending" for p in ep.posts):
            def fn(e: Episode):
                for p in e.posts:
                    if p.status == "sending":
                        p.status, p.error = "unknown", "The app stopped while sending. Look at the account before sending it again."
            store.change(ep.id, fn)


def _run(job, pause: float) -> None:
    while not _stop.is_set():
        try:
            if job():
                continue
        except Exception:
            log.exception("The production line hit a problem")
        wake.wait(pause)
        wake.clear()


def start() -> None:
    recover()
    _stop.clear()
    for name, job, pause in (("factory", work_once, 3), ("posting", post_once, 10)):
        t = threading.Thread(target=_run, args=(job, pause), name=name, daemon=True)
        t.start()
        _threads.append(t)


def stop() -> None:
    _stop.set()
    wake.set()
    _threads.clear()
