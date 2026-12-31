"""The characters' voices, made on this computer with VieNeu-TTS v3 Turbo. Each one is set in cast.py.

The model and its built-in voices are Apache-2.0, and the author states that generated audio may be
used commercially. The first use downloads the model; after that no internet is needed.
If the voice cannot be made, the video gets captions only. It never switches to another speaker.
"""

from __future__ import annotations

import logging
import os
import threading
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import listen

# The Fox: chosen from twelve built-in men for a deep pitch (109 Hz) and clear words
VOICE = os.environ.get("FOX_VOICE", "Phạm Tuyên")
RATE = 48000
LOUDNESS = 0.11                       # average level of the spoken parts
TAKES = 3                             # tries per line
log = logging.getLogger(__name__)
_one_at_a_time = threading.Lock()


@lru_cache(maxsize=1)
def _model():
    from vieneu import Vieneu
    return listen.from_disk(Vieneu)


def level(a: np.ndarray) -> np.ndarray:
    """The same loudness for every line, without clipping."""
    speech = a[np.abs(a) > 0.02 * max(np.abs(a).max(), 1e-6)]
    if not len(speech):
        return a
    a = a * (LOUDNESS / max(float(np.sqrt((speech ** 2).mean())), 1e-6))
    return a * min(1.0, 0.95 / np.abs(a).max())


def plausible(seconds: float, text: str) -> bool:
    """Speech models sometimes stop early or ramble. People say about 2 to 8 short words a second."""
    n = max(len(text.split()), 1)
    return n / 9 <= seconds <= n / 1.6 + 1.5


def best_take(text: str, lang: str, voice: str) -> np.ndarray:
    """Speak a line. If the length is wrong or the listener misses a word, try again, and keep the clearest take."""
    best, most = None, -1.0
    for _ in range(TAKES):
        a = np.asarray(_model().infer(text, voice=voice), np.float32).ravel()
        share = 1.0
        if not plausible(len(a) / RATE, text):
            share = 0.0
        elif listen.available():
            try:
                share, _missed = listen.compare(listen.hear(a[::3], lang), text, lang)
            except Exception:
                log.exception("The listener failed; this take is kept")
        if share > most:
            best, most = a, share
        if share == 1:
            break
    if most < 0.8:
        log.warning("No clear take (%.0f%%): %s", most * 100, text)
    return best


def make_voice(text: str, lang: str, out: Path, voice: str | None = None) -> Path | None:
    """Speak the text into a WAV file next to `out`. Returns None if the voice is unavailable."""
    try:
        with _one_at_a_time:
            a = best_take(text, lang, voice or VOICE)
        out = out.with_suffix(".raw.wav")
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
            w.writeframes((level(a) * 32767).astype("<i2").tobytes())
        return out
    except Exception:
        log.exception("The voice could not be made")
        return None
