"""The Fox's voice: a deep, clear Vietnamese man, made on this computer with VieNeu-TTS v3 Turbo.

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

# Chosen from twelve built-in men for a deep pitch (109 Hz) and clear words. Others that read clearly:
# "Đức Trí" (south, deeper, slower storyteller) and "Minh Đức" (north, higher, news reader)
VOICE = os.environ.get("FOX_VOICE", "Phạm Tuyên")
RATE = 48000
LOUDNESS = 0.11                       # average level of the spoken parts
log = logging.getLogger(__name__)
_one_at_a_time = threading.Lock()


@lru_cache(maxsize=1)
def _model():
    from vieneu import Vieneu
    return Vieneu()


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


def make_voice(text: str, lang: str, out: Path) -> Path | None:
    """Speak the text into a WAV file next to `out`. Returns None if the voice is unavailable."""
    try:
        with _one_at_a_time:
            for _ in range(3):
                a = np.asarray(_model().infer(text, voice=VOICE), np.float32).ravel()
                if plausible(len(a) / RATE, text):
                    break
            else:
                log.warning("Voice length does not fit the text: %s", text)
        out = out.with_suffix(".raw.wav")
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
            w.writeframes((level(a) * 32767).astype("<i2").tobytes())
        return out
    except Exception:
        log.exception("The voice could not be made")
        return None
