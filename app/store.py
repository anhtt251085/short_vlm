"""Episodes on disk: one JSON file and one video each. Every change is atomic."""

from __future__ import annotations

import os
import re
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .schemas import Episode, EpisodeIn

DATA = Path(os.environ.get("DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
EPISODES = DATA / "episodes"
EPISODES.mkdir(parents=True, exist_ok=True)
_lock = threading.RLock()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_file(path: Path, text: str, private: bool = False) -> None:
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex[:6]}")
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600 if private else 0o644), "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def video(eid: str) -> Path:
    return EPISODES / f"{eid}.mp4"


def get(eid: str) -> Episode:
    """Raises KeyError if there is no such episode."""
    path = EPISODES / f"{eid}.json"
    if not re.fullmatch(r"[0-9a-f]{12}", eid) or not path.exists():
        raise KeyError(eid)
    with _lock:
        return Episode.model_validate_json(path.read_text(encoding="utf-8"))


def _save(ep: Episode) -> Episode:
    ep.updated_at = datetime.now(timezone.utc).isoformat(timespec="milliseconds")     # fine enough to tell two quick changes apart
    write_file(EPISODES / f"{ep.id}.json", ep.model_dump_json(indent=1))
    return ep


def add(data: EpisodeIn) -> Episode:
    with _lock:
        ep = Episode(**data.model_dump(), id=uuid.uuid4().hex[:12], created_at=now())
        ep.log.append({"at": now(), "who": data.created_by, "what": "story received"})
        return _save(ep)


def change(eid: str, fn, who: str = "", what: str = "") -> Episode:
    """Read, change, and save without anyone else getting in between. fn may raise to stop the change."""
    with _lock:
        ep = get(eid)
        fn(ep)
        if what:
            ep.log = [*ep.log, {"at": now(), "who": who or "factory", "what": what}][-60:]
        return _save(ep)


def everyone() -> list[Episode]:
    """All episodes, newest first."""
    with _lock:
        eps = [Episode.model_validate_json(p.read_text(encoding="utf-8")) for p in EPISODES.glob("*.json") if not p.name.startswith(".")]
    return sorted(eps, key=lambda e: e.created_at, reverse=True)


def remove(eid: str) -> None:
    with _lock:
        get(eid)
        video(eid).unlink(missing_ok=True)
        (EPISODES / f"{eid}.json").unlink()
