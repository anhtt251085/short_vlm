"""Web API of the factory. People use it through the dashboard; AI agents can call it directly."""

from __future__ import annotations

import hmac
import os
from functools import lru_cache
from html import escape
from io import BytesIO
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response
from pydantic import BaseModel, Field

from . import actors, factory, llm, publish, review, store, writer, world
from .cast import CAST, choose, choose_outfit
from .schemas import Brief, Episode, EpisodeIn, Platform, Post

router = APIRouter(prefix="/api")


def owner(x_owner_pin: str = Header(default="")) -> None:
    """Approving, posting, and connecting accounts belong to the owner. Set OWNER_PIN when agents or other people can reach the app."""
    pin = os.environ.get("OWNER_PIN", "")
    if pin and not hmac.compare_digest(pin.encode(), x_owner_pin.encode()):
        raise HTTPException(401, "This step needs the owner's PIN.")


def attempt(fn, *args):
    try:
        return show(fn(*args))
    except KeyError:
        raise HTTPException(404, "episode not found") from None
    except (factory.NotNow, publish.PostError) as e:
        raise HTTPException(409, str(e)) from e
    except ValueError as e:
        raise HTTPException(422, str(e)) from e


def show(ep: Episode) -> dict:
    d = ep.model_dump()
    if ep.brief:
        d["post_text"] = review.post_text(ep)
    return d


class Edit(BaseModel):
    brief: Brief
    title: str = Field(default="", max_length=100)
    who: str = Field(default="person", max_length=60)


class Note(BaseModel):
    who: str = Field(default="person", max_length=60)
    note: str = Field(default="", max_length=1000)
    film: bool = False                          # rewrite: film the new script right away


class Theme(BaseModel):
    character: str
    theme: str = Field(default="", max_length=300)
    count: int = Field(default=5, ge=1, le=10)
    language: Literal["vi", "en"] = "vi"


@router.get("/characters")
def characters() -> list[dict]:
    return [dict(id=c.id, name=c.name, species=c.species, domain=c.domain, domain_vi=c.domain_vi, voice=c.voice, colour=c.background, accent=c.accent,
                 rules=c.rules, ready=c.ready(), outfits=[dict(id=o, name=n, ready=c.ready(o)) for o, (n, _) in c.outfits.items()]) for c in CAST.values()]


@lru_cache(maxsize=16)
def _portrait(cid: str) -> bytes:
    from PIL import Image
    from . import presenter
    im = Image.new("RGB", (1080, 1920), CAST[cid].background)
    calm = dict(wag=0, reach=0, gesture="idle", face="neutral", amount=0, blink=0, mouth=[0.0] * 6, mood=1.0, tilt=0, nod=(0, 0))
    who = presenter.character(cid)
    who.draw(im, 540, presenter.TOP, calm)
    x0, y0, x1, y1 = (round(q * presenter.SIZE) for q in who.head_box)
    side, cy = max(x1 - x0, y1 - y0) + 40, presenter.TOP + (y0 + y1) // 2 + 20
    out = BytesIO()
    im.crop((540 - side // 2, cy - side // 2, 540 + side // 2, cy + side // 2)).resize((320, 320), Image.LANCZOS).save(out, "WEBP", quality=88)
    return out.getvalue()


@router.get("/characters/{cid}/portrait")
def portrait(cid: str) -> Response:
    if cid not in CAST or not CAST[cid].ready():
        raise HTTPException(404, "no pictures yet")
    return Response(_portrait(cid), media_type="image/webp", headers={"Cache-Control": "max-age=3600"})


@router.get("/suggest")
def suggest(text: str = Query(max_length=4000)) -> dict:
    """Which character and outfit suit this story."""
    c = choose(text)
    return {"character": c, "outfit": choose_outfit(c, text)}


@router.post("/ideas")
def ideas(t: Theme) -> list[dict]:
    if t.character not in CAST:
        raise HTTPException(422, "unknown character")
    if not llm.available():
        raise HTTPException(409, "Story ideas need an AI key (ANTHROPIC_API_KEY).")
    try:
        return writer.ideas(t.character, t.theme, t.count, t.language)
    except Exception as e:
        raise HTTPException(502, f"The AI could not write ideas: {e}") from e


@router.get("/world")
def the_world() -> dict:
    """Places, things, and people a scene can show."""
    return dict(looks={k: v.label for k, v in actors.LOOKS.items()}, actions=actors.ACTIONS, feelings=list(actors.FEELINGS), outfits=actors.OUTFITS, colours=actors.COLOURS, places={k: v[0] for k, v in world.PLACES.items() if world.place_file(k)}, things={k: v[0] for k, v in world.OBJECTS.items() if world.object_file(k).exists()})


@router.get("/status")
def status() -> dict:
    return dict(ai=llm.available(), ai_approval=os.environ.get("ALLOW_AI_APPROVAL") == "1", pin=bool(os.environ.get("OWNER_PIN")), accounts=publish.accounts(),
                keys={p: all(publish.keys(p)) for p in ("youtube", "tiktok")}, tiktok_mode="direct" if publish.tiktok_direct() else "inbox")


# ------------------------------------------------------------------ episodes

@router.post("/episodes")
def create(data: EpisodeIn) -> dict:
    return show(factory.submit(data))


@router.post("/episodes/batch")
def create_many(items: list[EpisodeIn]) -> list[dict]:
    if not 1 <= len(items) <= 50:
        raise HTTPException(422, "Send 1 to 50 stories at a time.")
    return [show(factory.submit(d)) for d in items]


@router.get("/episodes")
def episodes() -> list[dict]:
    keep = {"id", "title", "character", "outfit", "status", "created_at", "updated_at", "has_video", "seconds", "posts", "error", "created_by", "story"}
    return [{**e.model_dump(include=keep), "story": e.story[:120], "problems": sum(not c.ok for c in e.checks)} for e in store.everyone()]


@router.get("/episodes/{eid}")
def episode(eid: str) -> dict:
    return attempt(store.get, eid)


@router.get("/episodes/{eid}/video")
def video(eid: str) -> FileResponse:
    ep = attempt(store.get, eid)
    if not ep["has_video"] or not store.video(eid).exists():
        raise HTTPException(404, "no video yet")
    return FileResponse(store.video(eid), media_type="video/mp4", filename=f"{ep['character']}-{eid}.mp4", content_disposition_type="inline")


@router.put("/episodes/{eid}/script")
def edit(eid: str, e: Edit) -> dict:
    return attempt(factory.edit, eid, e.brief, e.title, e.who)


@router.post("/episodes/{eid}/film")
def film(eid: str, n: Note) -> dict:
    return attempt(factory.film, eid, n.who)


@router.post("/episodes/{eid}/rewrite")
def rewrite(eid: str, n: Note) -> dict:
    try:
        return attempt(factory.rewrite, eid, n.note, n.who, n.film)
    except RuntimeError as e:
        raise HTTPException(409, str(e)) from e


@router.post("/episodes/{eid}/approve", dependencies=[Depends(owner)])
def approve(eid: str, n: Note) -> dict:
    return attempt(factory.approve, eid, n.who, n.note)


@router.post("/episodes/{eid}/reject")
def reject(eid: str, n: Note) -> dict:
    return attempt(factory.reject, eid, n.who, n.note)


@router.post("/episodes/{eid}/post", dependencies=[Depends(owner)])
def post(eid: str, p: Post) -> dict:
    return attempt(factory.post, eid, p, "owner")


@router.delete("/episodes/{eid}/post/{platform}", dependencies=[Depends(owner)])
def cancel(eid: str, platform: Platform) -> dict:
    return attempt(factory.cancel_post, eid, platform, "owner")


@router.delete("/episodes/{eid}", dependencies=[Depends(owner)])
def delete(eid: str) -> dict:
    ep = attempt(store.get, eid)
    if ep["status"] in ("rendering", "checking") or any(p["status"] in ("sending", "processing") for p in ep["posts"]):
        raise HTTPException(409, "It is being worked on. Try again in a minute.")
    store.remove(eid)
    return {"deleted": eid}


# ------------------------------------------------------------------ accounts

@router.post("/connect/{platform}", dependencies=[Depends(owner)])
def connect(platform: Platform, character: str = "") -> dict:
    if character and character not in CAST:
        raise HTTPException(422, "unknown character")
    try:
        return {"url": publish.sign_in_url(platform, character)}
    except publish.PostError as e:
        raise HTTPException(409, str(e)) from e


@router.get("/connect/{platform}/callback")
def callback(platform: Platform, state: str = "", code: str = "", error: str = ""):
    try:
        if error or not code:
            raise publish.PostError(error or "No code came back.")
        publish.finish_sign_in(platform, state, code)
    except publish.PostError as e:
        return HTMLResponse(f"<p>The account was not connected: {escape(str(e))}</p><p><a href='/'>Back to the factory</a></p>", 400)
    return RedirectResponse("/#accounts", 303)


@router.delete("/connect/{account}", dependencies=[Depends(owner)])
def disconnect(account: str) -> list[dict]:
    publish.forget(account)
    return publish.accounts()
