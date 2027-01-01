"""Speak a story's lines in English with Kokoro (Apache-2.0), and note when every word and sound starts.

  python voices.py stories/boss.json --out out/boss/voices

Needs its own Python 3.12 with `pip install kokoro soundfile torch==2.7.1`; Blender is not used here. Writes one WAV per line and
`lines.json`, which `stage.Speech` reads to move the mouths. A line may end with [start, end]: seconds to cut off, for
the small extra sounds this voice sometimes adds. Always listen to the result.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

RATE = 24000
CAST = {"otto": ("am_onyx", .90, 1.0), "pip": ("am_puck", .88, 1.20), "miso": ("bf_emma", .86, 1.0)}      # voice, speed, pitch


def speak(engine, text, voice, speed, pitch, trim=(0, 0)):
    """The sound, and [start, end, sounds, word] for every word."""
    parts, words, t0 = [], [], 0.0
    for r in engine(text, voice=voice, speed=speed / pitch):
        for t in r.tokens or []:
            if t.start_ts is not None:
                words.append([(t0 + t.start_ts) / pitch, (t0 + t.end_ts) / pitch, t.phonemes, t.text])
        parts.append(r.audio.numpy())
        t0 += len(parts[-1]) / RATE
    a = np.concatenate(parts)
    a = np.interp(np.arange(int(len(a) / pitch)) * pitch, np.arange(len(a)), a)                            # faster playback, higher voice
    a = a / np.abs(a).max() * .85
    loud = np.flatnonzero(np.abs(a) > .02)
    last = max(w[1] for w in words if any(c.isalnum() for c in w[3]))
    s = max(0, loud[0] - 600) + int(trim[0] * RATE)
    e = min(len(a), loud[-1] + 1800, int((last + .07) * RATE)) - int(trim[1] * RATE)
    a = a[s:e].copy()
    k = int((.03 if trim[1] else .05) * RATE)
    a[:240] *= np.linspace(0, 1, 240); a[-k:] *= np.linspace(1, 0, k)
    return a, [[round(x - s / RATE, 3), round(y - s / RATE, 3), p, w] for x, y, p, w in words]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("story", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p = p.parse_args()
    p.out.mkdir(parents=True, exist_ok=True)
    engines, out = {}, {}
    for key, who, text, *trim in json.loads(p.story.read_text())["lines"]:
        voice, speed, pitch = CAST[who]
        if voice[0] not in engines:
            engines[voice[0]] = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")
        a, words = speak(engines[voice[0]], text, voice, speed, pitch, *trim)
        sf.write(p.out / f"{key}.wav", a, RATE, subtype="PCM_16")
        out[key] = dict(who=who, text=text, dur=round(len(a) / RATE, 3), words=words)
        print(key, who, out[key]["dur"], text)
    (p.out / "lines.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
