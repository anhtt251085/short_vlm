"""Posting to YouTube and TikTok through their official APIs, with the owner's own accounts.

The owner signs in once per account (OAuth). Tokens stay on this computer in data/accounts.json.
An account can belong to one character, or to all of them.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import time
import threading
from pathlib import Path
from urllib.parse import urlencode

import httpx

from . import store
from .cast import CAST
from .review import post_text
from .schemas import Episode, Post

FILE = store.DATA / "accounts.json"
PUBLIC_URL = os.environ.get("PUBLIC_URL", "http://localhost:8000").rstrip("/")
GOOGLE = "https://www.googleapis.com"
TIKTOK = "https://open.tiktokapis.com/v2"
_lock = threading.RLock()
_waiting: dict[str, dict] = {}            # sign-ins in progress: state -> details


class PostError(Exception):
    """The platform refused, with a reason to show. sure=False: the video may have gone out anyway."""
    def __init__(self, message: str, sure: bool = True):
        super().__init__(message)
        self.sure = sure


def http() -> httpx.Client:
    return httpx.Client(timeout=httpx.Timeout(60, write=300, read=300))


def keys(platform: str) -> tuple[str, str]:
    a, b = {"youtube": ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET"), "tiktok": ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET")}[platform]
    return os.environ.get(a, ""), os.environ.get(b, "")


def tiktok_direct() -> bool:
    """inbox (default): the video lands in the TikTok app's inbox and the owner finishes it there. direct: posted at once."""
    return os.environ.get("TIKTOK_MODE", "inbox") == "direct"


# ------------------------------------------------------------------ accounts

def _read() -> list[dict]:
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []


def _write(items: list[dict]) -> None:
    store.write_file(FILE, json.dumps(items, ensure_ascii=False, indent=1), private=True)


def accounts() -> list[dict]:
    """Connected accounts, without their tokens."""
    return [{k: a[k] for k in ("id", "platform", "name", "character")} for a in _read()]


def forget(account: str) -> None:
    with _lock:
        _write([a for a in _read() if a["id"] != account])


def account_for(platform: str, character: str) -> dict | None:
    """The character's own account, or the one shared by everybody."""
    mine = [a for a in _read() if a["platform"] == platform and a["character"] in (character, "")]
    return max(mine, key=lambda a: a["character"] == character, default=None)


def sign_in_url(platform: str, character: str = "") -> str:
    key, secret = keys(platform)
    if not key or not secret:
        raise PostError(f"Set the {platform} app keys on the server first (see the README).")
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(64)
    for k in [k for k, v in _waiting.items() if v["at"] < time.time() - 900]:
        _waiting.pop(k, None)
    _waiting[state] = dict(platform=platform, character=character, verifier=verifier, at=time.time())
    back = f"{PUBLIC_URL}/api/connect/{platform}/callback"
    if platform == "youtube":
        return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(dict(
            client_id=key, redirect_uri=back, response_type="code", access_type="offline", prompt="consent", state=state,
            scope=f"{GOOGLE}/auth/youtube.upload {GOOGLE}/auth/youtube.readonly"))
    return "https://www.tiktok.com/v2/auth/authorize/?" + urlencode(dict(
        client_key=key, redirect_uri=back, response_type="code", state=state,
        scope="user.info.basic," + ("video.publish" if tiktok_direct() else "video.upload"),
        code_challenge=hashlib.sha256(verifier.encode()).hexdigest(), code_challenge_method="S256"))      # TikTok wants hex here


def _token(platform: str, **form) -> dict:
    key, secret = keys(platform)
    url = "https://oauth2.googleapis.com/token" if platform == "youtube" else f"{TIKTOK}/oauth/token/"
    with http() as c:
        r = c.post(url, data={"client_id" if platform == "youtube" else "client_key": key, "client_secret": secret, **form})
    d = _json(r)
    if r.status_code >= 400 or not d.get("access_token"):
        raise PostError(f"{platform}: sign-in failed ({d.get('error_description') or d.get('error') or r.status_code}). Connect the account again.")
    return d


def finish_sign_in(platform: str, state: str, code: str) -> dict:
    w = _waiting.pop(state, None)
    if not w or w["platform"] != platform or w["at"] < time.time() - 900:
        raise PostError("This sign-in link has expired. Start again.")
    form = dict(grant_type="authorization_code", code=code, redirect_uri=f"{PUBLIC_URL}/api/connect/{platform}/callback")
    if platform == "tiktok":
        form["code_verifier"] = w["verifier"]
    t = _token(platform, **form)
    head = {"Authorization": f"Bearer {t['access_token']}"}
    with http() as c:
        if platform == "youtube":
            items = _json(c.get(f"{GOOGLE}/youtube/v3/channels", params=dict(part="snippet", mine="true"), headers=head)).get("items") or []
            if not items:
                raise PostError("This Google account has no YouTube channel.")
            uid, name = items[0]["id"], items[0]["snippet"]["title"]
        else:
            user = _json(c.get(f"{TIKTOK}/user/info/", params=dict(fields="open_id,display_name"), headers=head)).get("data", {}).get("user", {})
            uid, name = t["open_id"], user.get("display_name") or "TikTok account"
    a = dict(id=f"{platform}-{uid}-{w['character'] or 'all'}", platform=platform, name=name, character=w["character"], access=t["access_token"],
             refresh=t.get("refresh_token", ""), until=time.time() + t.get("expires_in", 3600))
    with _lock:         # one account per platform and character; signing in again replaces it
        _write([x for x in _read() if (x["platform"], x["character"]) != (platform, a["character"])] + [a])
    return a


def _access(account: dict) -> str:
    """A valid access token, renewed when it is about to run out."""
    with _lock:
        a = next((x for x in _read() if x["id"] == account["id"]), None)
        if not a:
            raise PostError("The account is no longer connected.")
        if a["until"] < time.time() + 300:
            t = _token(a["platform"], grant_type="refresh_token", refresh_token=a["refresh"])
            a.update(access=t["access_token"], refresh=t.get("refresh_token") or a["refresh"], until=time.time() + t.get("expires_in", 3600))
            _write([a if x["id"] == a["id"] else x for x in _read()])
        return a["access"]


def _json(r: httpx.Response) -> dict:
    try:
        d = r.json()
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


# ------------------------------------------------------------------ YouTube

def youtube_details(ep: Episode, post: Post) -> dict:
    clean = lambda s: s.replace("<", "").replace(">", "")
    tags, size = [], 0
    for t in [h.lstrip("#") for h in ep.brief.hashtags] + [CAST[ep.character].name]:
        size += len(t) + 3
        if size < 480:
            tags.append(t)
    return {
        "snippet": dict(title=clean(ep.title or ep.brief.hook)[:100], description=clean(post_text(ep))[:4900], tags=tags,
                        categoryId=CAST[ep.character].youtube_category, defaultLanguage=ep.language, defaultAudioLanguage=ep.language),
        # YouTube asks for this label on realistic synthetic scenes only; a cartoon is not one. The description still says AI was used.
        "status": dict(privacyStatus=post.privacy, selfDeclaredMadeForKids=False, containsSyntheticMedia=False),
        "paidProductPlacementDetails": dict(hasPaidProductPlacement=ep.sponsored),
    }


def send_youtube(ep: Episode, post: Post, account: dict, video: Path) -> None:
    head, data = {"Authorization": f"Bearer {_access(account)}"}, video.read_bytes()
    with http() as c:
        try:
            r = c.post(f"{GOOGLE}/upload/youtube/v3/videos", params=dict(uploadType="resumable", part="snippet,status,paidProductPlacementDetails"),
                       headers={**head, "X-Upload-Content-Length": str(len(data)), "X-Upload-Content-Type": "video/mp4"}, json=youtube_details(ep, post))
        except httpx.HTTPError as e:
            raise PostError(f"YouTube could not be reached: {e}") from e
        if r.status_code != 200 or "location" not in r.headers:
            raise PostError(f"YouTube refused the upload: {_json(r).get('error', {}).get('message') or r.status_code}")
        where, start = r.headers["location"], 0
        for attempt in range(5):                    # carry on where a broken upload stopped
            try:
                if attempt:
                    time.sleep(min(2 ** attempt, 20))
                    r = c.put(where, headers={**head, "Content-Range": f"bytes */{len(data)}"})
                    if r.status_code == 308:
                        start = int(r.headers["range"].split("-")[1]) + 1 if "range" in r.headers else 0
                if not attempt or r.status_code == 308:
                    extra = {"Content-Range": f"bytes {start}-{len(data) - 1}/{len(data)}"} if start else {}
                    r = c.put(where, content=data[start:], headers={**head, "Content-Type": "video/mp4", **extra})
            except httpx.HTTPError:
                continue
            if r.status_code in (200, 201):
                post.remote_id = _json(r).get("id", "")
                post.url, post.status = f"https://www.youtube.com/shorts/{post.remote_id}", "posted"
                return
            if r.status_code < 500 and r.status_code != 308:
                raise PostError(f"YouTube stopped the upload: {_json(r).get('error', {}).get('message') or r.status_code}")
    raise PostError("The connection to YouTube broke off. Look in YouTube Studio before sending it again.", sure=False)


# ------------------------------------------------------------------ TikTok

def _tiktok(c: httpx.Client, path: str, token: str, body: dict | None = None) -> dict:
    try:
        r = c.post(f"{TIKTOK}/post/publish/{path}/", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"},
                   content=json.dumps(body or {}))
    except httpx.HTTPError as e:
        raise PostError(f"TikTok could not be reached: {e}") from e
    d = _json(r)
    err = d.get("error", {})
    if err.get("code") != "ok":
        hint = {"unaudited_client_can_only_post_to_private_accounts": "TikTok has not audited your app yet, so it can only post to a private account.",
                "spam_risk_too_many_pending_share": "Five videos are already waiting in the TikTok inbox. Finish those first."}
        raise PostError(f"TikTok: {hint.get(err.get('code')) or err.get('message') or err.get('code') or r.status_code}")
    return d.get("data", {})


def chunks(size: int) -> tuple[int, int]:
    """Chunk size and count. Files up to 64 MB go in one piece; leftovers join the last chunk."""
    if size <= 64_000_000:
        return size, 1
    return 32_000_000, size // 32_000_000


def send_tiktok(ep: Episode, post: Post, account: dict, video: Path) -> None:
    token, data = _access(account), video.read_bytes()
    size, count = chunks(len(data))
    body: dict = {"source_info": dict(source="FILE_UPLOAD", video_size=len(data), chunk_size=size, total_chunk_count=count)}
    with http() as c:
        if tiktok_direct():
            level = {"public": "PUBLIC_TO_EVERYONE", "unlisted": "FOLLOWER_OF_CREATOR", "private": "SELF_ONLY"}[post.privacy]
            who = _tiktok(c, "creator_info/query", token)
            if level not in who.get("privacy_level_options", []):
                raise PostError(f"TikTok does not offer this audience for {who.get('creator_nickname', 'this account')}. Offered: {', '.join(who.get('privacy_level_options', []))}")
            if ep.seconds > who.get("max_video_post_duration_sec", 600):
                raise PostError("The video is longer than this TikTok account may post.")
            if ep.sponsored and level == "SELF_ONLY":
                raise PostError("TikTok does not allow paid partnerships to be private.")
            body["post_info"] = dict(title=post_text(ep)[:2200], privacy_level=level, is_aigc=True, brand_content_toggle=ep.sponsored, brand_organic_toggle=False,
                                     disable_comment=who.get("comment_disabled", False), disable_duet=who.get("duet_disabled", False),
                                     disable_stitch=who.get("stitch_disabled", False))
        d = _tiktok(c, "video/init" if tiktok_direct() else "inbox/video/init", token, body)
        post.remote_id = d["publish_id"]
        for i in range(count):
            a, b = i * size, len(data) if i == count - 1 else (i + 1) * size
            try:
                r = c.put(d["upload_url"], content=data[a:b], headers={"Content-Type": "video/mp4", "Content-Range": f"bytes {a}-{b - 1}/{len(data)}"})
            except httpx.HTTPError as e:
                raise PostError("The connection to TikTok broke off. Look in the TikTok app before sending it again.", sure=False) from e
            if r.status_code not in (200, 201, 206):
                raise PostError(f"TikTok stopped the upload ({r.status_code}).")
    post.status = "processing"


def follow_tiktok(post: Post, account: dict) -> None:
    """Ask how a sent video is doing."""
    with http() as c:
        d = _tiktok(c, "status/fetch", _access(account), {"publish_id": post.remote_id})
    s = d.get("status")
    if s == "FAILED":
        post.status, post.error = "failed", f"TikTok: {d.get('fail_reason', 'unknown reason')}"
    elif s == "SEND_TO_USER_INBOX":
        post.status = "in_inbox"
    elif s == "PUBLISH_COMPLETE":
        post.status = "posted"


def send(ep: Episode, post: Post, video: Path) -> None:
    """Send one approved video. Changes `post`; raises PostError with a readable reason."""
    account = account_for(post.platform, ep.character)
    if not account:
        raise PostError(f"No {post.platform} account is connected for {CAST[ep.character].name}.")
    (send_youtube if post.platform == "youtube" else send_tiktok)(ep, post, account, video)
