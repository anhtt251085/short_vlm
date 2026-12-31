"""One place for calls to Claude. Everything in the app also works without a key, with simpler results."""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path

MODEL = os.environ.get("BRIEF_MODEL", "claude-haiku-5-5")            # writes scripts
REVIEW_MODEL = os.environ.get("REVIEW_MODEL", MODEL)                  # watches the finished video


def key() -> str | None:
    """The API key: ANTHROPIC_API_KEY, or the one the TLA workspace already has."""
    return os.environ.get("ANTHROPIC_API_KEY") or (None if os.environ.get("ANTHROPIC_AUTH_TOKEN") else os.environ.get("TLA_LLM_API_KEY")) or None


def available() -> bool:
    return bool(key() or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def ask(system: str, text: str, schema: dict, images: list[Path] = (), model: str | None = None, max_tokens: int = 16000, wait: float = 75) -> dict:
    """Ask for an answer that fits a JSON schema. Raises if there is no complete answer.
    wait: seconds before a request that hangs is sent again; a normal answer is much faster."""
    import anthropic
    content = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.standard_b64encode(Path(p).read_bytes()).decode()}}
               for p in images]
    reply = anthropic.Anthropic(api_key=key(), timeout=wait, max_retries=4).messages.create(
        model=model or MODEL, max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": [*content, {"type": "text", "text": text}]}],
        output_config={"format": {"type": "json_schema", "schema": schema}})
    if reply.stop_reason != "end_turn":
        raise RuntimeError(f"no usable answer: {reply.stop_reason}")
    return json.loads(next(b.text for b in reversed(reply.content) if b.type == "text"))


def obj(**properties) -> dict:
    """Schema for an object where every field is required."""
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


STR = {"type": "string"}


def list_of(item: dict) -> dict:
    return {"type": "array", "items": item}
