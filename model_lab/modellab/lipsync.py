"""Lip-sync for spoken Vietnamese (approximate for other languages): from text and audio to mouth movement.

Plain numpy, no Blender. Used by blender/talk.py (full 3D) and by the video app (picture library).
"""

from __future__ import annotations

import math
import wave

import numpy as np

from .visemes_vi import to_units

# Mouth shapes: open (0..1.2), w (half width), lift (how far the corners rise), purse (lips forward), tongue, bite
SHAPES = {
    "rest":   dict(open=0.0, w=0.375, lift=0.14, purse=0.0, tongue=0.0, bite=0.0),
    "MBP":    dict(open=0.0, w=0.34, lift=0.075, purse=0.2, tongue=0.0, bite=0.0),
    "slight": dict(open=0.34, w=0.36, lift=0.12, purse=0.0, tongue=0.0, bite=0.0),
    "A":      dict(open=1.0, w=0.33, lift=0.09, purse=0.0, tongue=0.2, bite=0.0),
    "O":      dict(open=0.95, w=0.235, lift=-0.045, purse=0.8, tongue=0.0, bite=0.0),
    "U":      dict(open=0.58, w=0.165, lift=-0.035, purse=1.0, tongue=0.0, bite=0.0),
    "E":      dict(open=0.48, w=0.37, lift=0.14, purse=0.0, tongue=-0.6, bite=0.0),
    "FV":     dict(open=0.26, w=0.33, lift=0.08, purse=0.0, tongue=0.0, bite=1.0),
}
SHAPES["mid"] = {k: (SHAPES["A"][k] + SHAPES["slight"][k]) / 2 for k in SHAPES["A"]}      # â, ơ
KEYS = ("open", "w", "lift", "purse", "tongue", "bite")
vec = lambda name: np.array([SHAPES[name][k] for k in KEYS])


def hissing(path, hop=0.01):
    """How much of each frame is high-pitched noise, 0..1. High for s, x, ch, tr; near 0 for vowels."""
    with wave.open(str(path)) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    n = int(sr * hop)
    f = np.abs(np.fft.rfft(a[: len(a) // n * n].reshape(-1, n) * np.hanning(n), 512, axis=1)) ** 2
    hz = np.fft.rfftfreq(512, 1 / sr)
    share = f[:, hz > 3000].sum(1) / (f[:, hz > 80].sum(1) + 1e-9)
    share[f.sum(1) < 1e-4 * np.percentile(f.sum(1), 97)] = 0      # silence is not hiss
    return np.clip(np.convolve(share, np.ones(3) / 3, "same") * 1.6, 0, 1)


def loudness(path, hop=0.01):
    with wave.open(str(path)) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    n = int(sr * hop)
    e = np.sqrt((a[: len(a) // n * n].reshape(-1, n) ** 2).mean(1))
    return np.convolve(e, np.ones(3) / 3, "same") / np.percentile(e, 97)


def align(e, units, hiss=None, hop=0.01):
    """Place syllables and pauses on the audio, all at once.

    Every syllable wants a length in proportion to its sounds. An edge before a stop consonant
    wants a quiet spot, because those sounds begin in silence. Pauses must be quiet, and are
    cheaper where the text has punctuation. Returns [(text, start, end)] in seconds, one per unit.
    """
    n = len(e) + 1
    loud = np.r_[0, np.cumsum(e)]
    hush = np.r_[0, np.cumsum(e < 0.06)]
    run, speech = 0, 0                       # frames of speech: everything except silences over 0.12 s
    for q in np.r_[e < 0.06, False]:
        if q:
            run += 1
        else:
            speech += 1 + (run if run <= 12 else 0)
            run = 0
    unit = speech / sum(u.size for u in units)
    edge = np.r_[e, 0.0]
    if hiss is not None:                     # average hiss over the 50 ms after each possible edge
        c = np.r_[0, np.cumsum(hiss), np.full(5, hiss.sum())]
        noise = np.r_[(c[5:5 + len(e)] - c[:len(e)]) / 5, 0]
    best = np.full(n, np.inf)
    best[0] = 0
    back = []
    for u in units:
        new, frm = np.full(n, np.inf), np.arange(n)
        if not u.text:
            # Any length of quiet, or none at all
            c = np.full(n, np.inf)
            c[7:] = (best - 0.5 * loud)[:-7]
            m = np.minimum.accumulate(c)
            at = np.maximum.accumulate(np.where(c <= m, np.arange(n) - 7, 0))
            new, frm = m + 0.5 * loud + 4.0 * (1 - u.pause) ** 2, np.maximum(at, 0)
            best = best + (2.5 * u.pause if back else 0.0)      # punctuation with no pause is unusual
            keep = best < new
            new, frm = np.where(keep, best, new), np.where(keep, np.arange(n), frm)
        else:
            want = u.size * unit
            for d in range(5, min(80, n)):
                c = best[:-d] + 1.2 * math.log(d / want) ** 2 + 0.12 * np.maximum(hush[d:] - hush[:-d] - 9, 0)
                if u.stop:
                    c = c + 1.6 * np.minimum(edge[:-d], 0.6)
                if hiss is not None:
                    c = c + (1.5 * (1 - noise[:-d]) if u.hiss else 0.8 * noise[:-d])
                better = c < new[d:]
                new[d:] = np.where(better, c, new[d:])
                frm[d:] = np.where(better, np.arange(n - d), frm[d:])
        best = new
        back.append(frm)
    if not np.isfinite(best[-1]):
        raise ValueError("the audio is too short for this text")
    j, out = n - 1, []
    for u, frm in zip(units[::-1], back[::-1]):
        i = int(frm[j])
        out.append((u.text, i * hop, j * hop))
        j = i
    return out[::-1]


def mouth_keys(units, spans):
    """Timed mouth shapes: [(seconds, shape)]."""
    keys = [(0.0, "rest")]
    for u, (_, a, b) in zip(units, spans):
        if u.text:
            w = np.array([x for _, x in u.shapes])
            keys += [(a + (b - a) * m, name) for (name, _), m in zip(u.shapes, (np.cumsum(w) - w / 2) / w.sum())]
        elif b - a > 0.22:                    # long enough for the mouth to come to rest
            keys += [(a + 0.10, "rest"), (max(a + 0.11, b - 0.08), "rest")]
    return sorted(keys, key=lambda k: k[0])


def phrases(spans, gap=0.25):
    """Stretches of speech between real pauses: [(start, end)]."""
    out = []
    for text, a, b in spans:
        if not text:
            continue
        if out and a - out[-1][1] < gap:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


def mouth_track(keys, e, times, hop=0.01):
    """Smooth mouth values for each time. Lips lead the sound slightly, and quiet speech opens less."""
    kt = np.array([k[0] for k in keys]) - 0.03
    kv = np.array([vec(k[1]) for k in keys])
    fine = np.arange(0, times[-1] + 0.3, 0.005)
    m = np.stack([np.interp(fine, kt, kv[:, i]) for i in range(len(KEYS))], 1)
    ker = np.hanning(13); ker /= ker.sum()
    m = np.stack([np.convolve(np.pad(c, 6, "edge"), ker, "valid") for c in m.T], 1)
    loud = np.interp(fine + 0.02, np.arange(len(e)) * hop, e)
    m[:, 0] *= 0.62 + 0.45 * np.clip(loud, 0, 1)
    for t, s in keys:            # lips must meet on M, B, P, for longer than one frame
        if s == "MBP":
            m[:, 0] *= 1 - np.exp(-((fine - t + 0.03) / 0.040) ** 4)
    return np.stack([np.interp(times, fine, c) for c in m.T], 1)


def blink_times(parts, end):
    """Blink in the pauses, and at least every four seconds."""
    out = [0.12]
    for a, _ in parts[1:] + [(end, 0)]:
        a -= 0.22
        while a - out[-1] > 4.0:
            out.append(out[-1] + 3.1)
        if a - out[-1] > 0.8:
            out.append(a)
    return out
