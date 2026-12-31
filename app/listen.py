"""Listens to a voice and says which words were not recognised. Optional: works when faster-whisper is installed.

The listener makes mistakes of its own, so a missed word is a reason to listen, not proof of a wrong word.
"""

from __future__ import annotations

import importlib.util
import os
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent.parent / "model_lab"))
from modellab.textnorm_vi import normalize  # noqa: E402


def available() -> bool:
    return importlib.util.find_spec("faster_whisper") is not None


def from_disk(load):
    """Load a model from this computer; ask the download site only when it is not here yet. Asking each time is slow and gets refused."""
    from huggingface_hub import constants
    before, constants.HF_HUB_OFFLINE = constants.HF_HUB_OFFLINE, True
    try:
        return load()
    except Exception:
        if before:
            raise
        constants.HF_HUB_OFFLINE = False
        return load()
    finally:
        constants.HF_HUB_OFFLINE = before


@lru_cache(maxsize=1)
def _listener():
    from faster_whisper import WhisperModel
    return from_disk(lambda: WhisperModel(os.environ.get("LISTEN_MODEL", "small"), compute_type="int8", cpu_threads=4))


def hear(sound: np.ndarray, language: str) -> str:
    """What is said in this sound (16 kHz)."""
    return " ".join(s.text for s in _listener().transcribe(sound, language=language)[0])


def words(text: str, language: str = "vi") -> list[str]:
    """Lower-case words, with numbers written out the way they are said."""
    if language == "vi":
        text = normalize(text)
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())


def compare(said: str, wanted: str, language: str = "vi") -> tuple[float, list[str]]:
    """Share of the wanted words that were heard, in order, and the ones that were not."""
    a, b = words(wanted, language), words(said, language)
    table = np.zeros((len(a) + 1, len(b) + 1), int)
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            table[i, j] = table[i + 1, j + 1] + 1 if a[i] == b[j] else max(table[i + 1, j], table[i, j + 1])
    i = j = 0
    missed = []
    while i < len(a):
        if j < len(b) and a[i] == b[j]:
            i, j = i + 1, j + 1
        elif j < len(b) and table[i, j + 1] >= table[i + 1, j]:
            j += 1
        else:
            missed.append(a[i]); i += 1
    return (1 - len(missed) / len(a) if a else 1.0), missed
