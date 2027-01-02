"""Music and sound effects, composed here note by note, so nobody else has rights in them.

The music follows the story: quiet and minor while there is trouble, brighter with a beat when it turns out well. It steps back
whenever somebody speaks. Every cut, thing, and feeling can have a small sound of its own (see CUES).
"""

from __future__ import annotations

import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 48000
LOUD = -14.0                    # how loud phones play short videos (LUFS)

# presenter: (beats a minute, key as a MIDI note, plucked sound, drums, notes of the melody inside the key)
STYLES = {
    "fox": (92, 57, "keys", "soft", (0, 2, 4, 7, 9)), "raccoon": (88, 55, "keys", "brush", (0, 2, 4, 7, 9)), "cat": (100, 57, "synth", "tight", (0, 2, 4, 7, 11)),
    "rabbit": (84, 60, "bell", "brush", (0, 2, 4, 7, 9)), "buffalo": (76, 55, "zither", "drum", (0, 2, 5, 7, 9)), "tiger": (112, 57, "synth", "tight", (0, 2, 4, 7, 9)),
    "leopard": (104, 58, "keys", "tight", (0, 2, 4, 7, 11)),
}
BRIGHT, DARK = ((0, "maj"), (7, "maj"), (9, "min"), (5, "maj")), ((9, "min"), (5, "maj"), (2, "min"), (4, "min"))
CHORD = {"maj": (0, 4, 7, 11), "min": (0, 3, 7, 10)}
HARMONICS = {"keys": ((1, 1), (2, .42), (3, .16), (4, .10), (6, .03)), "bell": ((1, 1), (2.76, .30), (5.4, .12)), "synth": ((1, 1), (2, .5), (3, .33), (4, .22), (5, .14), (6, .09)),
             "zither": ((1, 1), (2, .75), (3, .52), (4, .34), (5, .22), (6, .15), (7, .10), (8, .07))}
FADE = {"keys": 3.2, "bell": 3.6, "synth": 6.5, "zither": 4.6}


def pitch(note):
    return 440 * 2 ** ((note - 69) / 12)


def noise(n, key=0):
    return np.random.default_rng(1000 + key).normal(size=n).astype(np.float32)


def band(a, low, high):
    """Keep only the frequencies between low and high, with soft edges."""
    f = np.fft.rfftfreq(len(a), 1 / SR)
    keep = 1 / (1 + (low / np.maximum(f, 1)) ** 4) / (1 + (f / high) ** 4)
    return np.fft.irfft(np.fft.rfft(a) * keep, len(a)).astype(np.float32)


@lru_cache(maxsize=256)
def pluck(note, kind, seconds=1.6):
    t, f = np.arange(int(seconds * SR)) / SR, pitch(note)
    bend = 1 + (.004 * np.exp(-t * 18) if kind == "zither" else 0)
    a = sum(g * np.sin(2 * np.pi * np.cumsum(f * k * bend * np.ones(len(t))) / SR) * np.exp(-t * FADE[kind] * (1 + .45 * (k - 1))) for k, g in HARMONICS[kind] if f * k < 16000)
    return (a * np.minimum(t / .004, 1) * np.minimum((seconds - t) / .05, 1) * .3).astype(np.float32)


@lru_cache(maxsize=128)
def pad(note, seconds):
    t, f = np.arange(int((seconds + .8) * SR)) / SR, pitch(note)
    a = sum(np.sin(2 * np.pi * f * d * k * t + p) / k ** 1.7 for k in (1, 2, 3) for d, p in ((.997, 0), (1.003, 2)))
    return (a * np.clip(t / .5, 0, 1) * np.clip((seconds + .8 - t) / .8, 0, 1) * .10).astype(np.float32)


@lru_cache(maxsize=64)
def bass(note, seconds):
    t = np.arange(int(seconds * SR)) / SR
    a = np.sin(2 * np.pi * pitch(note) * t) + .35 * np.sin(4 * np.pi * pitch(note) * t) + .12 * np.sin(6 * np.pi * pitch(note) * t)
    return (a * np.minimum(t / .008, 1) * np.exp(-t * 1.9) * np.minimum((seconds - t) / .04, 1) * .34).astype(np.float32)


@lru_cache(maxsize=16)
def hit(kind):
    t = np.arange(int(.5 * SR)) / SR
    if kind == "kick":
        return (np.sin(2 * np.pi * np.cumsum(46 + 95 * np.exp(-t * 38)) / SR) * np.exp(-t * 11) * .62).astype(np.float32)
    if kind == "drum":                                          # a deep festival drum
        return (np.sin(2 * np.pi * np.cumsum(68 + 50 * np.exp(-t * 25)) / SR) * np.exp(-t * 7) * .55 + band(noise(len(t), 5), 200, 1200) * np.exp(-t * 60) * .3).astype(np.float32)
    if kind == "snap":
        return band(noise(len(t), 1), 1300, 6500) * (np.exp(-t * 34) * .30).astype(np.float32)
    if kind == "brush":
        return band(noise(len(t), 2), 2500, 9000) * (np.minimum(t / .03, 1) * np.exp(-t * 18) * .16).astype(np.float32)
    return band(noise(len(t), 3), 7500, 15000) * (np.exp(-t * 75) * .16).astype(np.float32)       # hat


def add(track, at, a, gain=1.0, side=0.0):
    """Mix one sound into a stereo track. side: -1 left to 1 right."""
    i = int(at * SR)
    if i < 0:
        a, i = a[-i:], 0
    n = min(len(a), len(track) - i)
    if n > 0:
        track[i:i + n, 0] += a[:n] * gain * (1 - max(side, 0) * .7)
        track[i:i + n, 1] += a[:n] * gain * (1 + min(side, 0) * .7)


def room(track, seconds=1.3, wet=.20):
    """A soft echo, as in a small hall."""
    n = int(seconds * SR)
    out = track.copy()
    size = len(track) + n
    for c in (0, 1):
        tail = band(noise(n, 20 + c), 250, 6000) * np.exp(-np.arange(n) / SR * 5.2)
        tail /= np.sqrt((tail ** 2).sum())
        out[:, c] += wet * np.fft.irfft(np.fft.rfft(track[:, c], size) * np.fft.rfft(tail, size), size)[:len(track)].astype(np.float32)
    return out


# ------------------------------------------------------------------ music

def music(seconds, moods, style="fox"):
    """moods: [(start, energy)] with energy 0 trouble, 1 calm, 2 bright."""
    tempo, key, kind, drums, scale = STYLES.get(style, STYLES["fox"])
    beat = 60 / tempo
    wetter, dry = np.zeros((int((seconds + 2.5) * SR), 2), np.float32), np.zeros((int((seconds + 2.5) * SR), 2), np.float32)
    g = np.random.default_rng(sum(map(ord, style)))
    mood = lambda t: ([e for a, e in moods if a <= t + beat / 2] or [moods[0][1] if moods else 1])[-1]
    tune = [int(g.integers(0, 5)) for _ in range(16)]
    n = 0
    while n * beat < seconds:
        t, e = n * beat, mood(n * beat)
        root, shape = (DARK if e == 0 else BRIGHT)[(n // 4) % 4]
        chord = [key + root + q - (12 if root > 6 else 0) for q in CHORD[shape]]
        if n % 4 == 0:
            for i, q in enumerate(chord[: 4 if e else 3]):
                add(wetter, t, pad(q, 4 * beat), .62 if e else .9, (-.6, .5, -.2, .7)[i])
        if e:
            if n % 4 in (0, 2) or (e == 2 and n % 4 == 3):
                add(dry, t if n % 4 != 3 else t + beat / 2, bass(chord[0] - 24 if chord[0] > 52 else chord[0] - 12, beat * 1.5), .8)
            deep = "drum" if drums == "drum" else "kick"
            if n % 4 in (0, 2) if e == 1 or drums != "tight" else True:
                add(dry, t, hit(deep), .55 if e == 1 else .8)
            if n % 4 in (1, 3) and drums != "drum":
                add(wetter, t, hit("brush" if drums == "brush" else "snap"), .7 if e == 1 else 1, .15)
            for h in ((.5,) if e == 1 or drums in ("brush", "drum") else (0, .5, .75)):
                add(dry, t + h * beat, hit("hat"), .5 if e == 1 else .8, .35)
        elif n % 4 == 0:
            add(dry, t, bass(chord[0] - 24 if chord[0] > 52 else chord[0] - 12, beat * 3), .55)
        steps = (0, .5) if e == 2 else (0,) if e == 1 or n % 2 == 0 else ()
        for i, h in enumerate(steps):                           # the melody: chord notes on the beat, scale notes between
            q = chord[tune[(n + i * 5) % 16] % len(chord)] + 12 if h == 0 else key + 12 + scale[tune[(n * 3 + 1) % 16]]
            add(wetter, t + h * beat, pluck(q, kind), (.50, .62, .72)[e] * (1 if h == 0 else .6), (-.4, .4)[(n + i) % 2])
        n += 1
    if n:                                                       # the last chord rings out
        for i, q in enumerate(CHORD["maj"]):
            add(wetter, min(n * beat, seconds - .9), pluck(key + 12 + q, kind), .7, (-.5, .5, -.2, .3)[i])
    out = room(wetter) + dry
    end = np.clip((seconds - np.arange(len(out)) / SR) / .7, 0, 1)[:, None]
    return (out * end)[: int(seconds * SR)].astype(np.float32)


# ------------------------------------------------------------------ effects

@lru_cache(maxsize=32)
def cue(kind):
    t = np.arange(int(1.2 * SR)) / SR
    sweep = lambda a, b, s: np.sin(2 * np.pi * np.cumsum(a + (b - a) * np.clip(t / s, 0, 1)) / SR)
    chime = lambda notes, gap, k="bell": sum(np.pad(pluck(q, k, 1.0), (int(i * gap * SR), len(t)))[: len(t)] for i, q in enumerate(notes))
    if kind == "open":                                          # a deep hit with a bright edge: "look here"
        return (sweep(120, 42, .25) * np.exp(-t * 5) * .8 + band(noise(len(t), 7), 2500, 9000) * np.exp(-t * 14) * .22 + chime((69, 76), .0, "keys") * .8).astype(np.float32)
    if kind == "cut":
        return (band(noise(len(t), 8), 500, 5200) * np.exp(-((t - .13) / .065) ** 2) * .34).astype(np.float32)
    if kind == "pop":
        return (sweep(380, 940, .055) * np.exp(-t * 42) * .42).astype(np.float32)
    if kind == "big":
        return (band(noise(len(t), 9), 300, 7000) * np.exp(-((t - .11) / .06) ** 2) * .30 + chime((81, 88), .05) * .55).astype(np.float32)
    if kind == "joy":
        return (chime((76, 79, 83, 88), .07) * .75).astype(np.float32)
    if kind == "sad":
        return (chime((64, 60, 57), .17, "keys") * .85).astype(np.float32)
    if kind == "shock":
        return (sweep(210, 60, .35) * np.exp(-t * 6) * .55 + chime((63, 69), 0, "keys") * .6).astype(np.float32)
    if kind == "tap":
        return (sum(np.pad(band(noise(700, 30 + i), 1800, 6000) * np.exp(-np.arange(700) / 90), (int((.03 + i * .11 + .03 * (i % 2)) * SR), len(t)))[: len(t)] for i in range(7)) * .20).astype(np.float32)
    if kind == "step":
        return (sum(np.pad(band(noise(2600, 40 + i), 90, 900) * np.exp(-np.arange(2600) / 420), (int(i * .5 * SR), len(t)))[: len(t)] for i in range(2)) * .55).astype(np.float32)
    if kind == "coin":
        return (chime((95, 100), .06) * .55).astype(np.float32)
    if kind == "tick":                                          # a pocket watch
        return sum(np.pad(band(noise(900, 60 + i), (2600, 1900)[i], 7500) * np.exp(-np.arange(900) / 110), (int(i * .5 * SR), len(t)))[: len(t)] * (.42, .32)[i] for i in range(2)).astype(np.float32)
    if kind == "freeze":                                        # everything runs down and stops
        return (sweep(620, 48, .42) * np.exp(-t * 4.5) * .45 + band(noise(len(t), 10), 300, 3000) * np.exp(-t * 9) * .18 + chime((93,), 0) * .35).astype(np.float32)
    if kind == "go":                                            # and starts again
        return (sweep(70, 760, .30) * np.sin(np.pi * np.clip(t / .32, 0, 1)) * .34 + chime((81, 86), .06) * .4).astype(np.float32)
    if kind == "ring":                                          # an old telephone, one ring
        bell = (np.sin(2 * np.pi * 1180 * t) + .7 * np.sin(2 * np.pi * 1475 * t) + .25 * np.sin(2 * np.pi * 3230 * t)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 21 * t)))
        return (bell * np.clip(t / .01, 0, 1) * np.clip((.85 - t) / .12, 0, 1) * .20).astype(np.float32)
    if kind == "beep":                                          # somebody has hung up
        return (np.sin(2 * np.pi * 470 * t) * ((t % .30) < .17) * (t < .86) * np.clip((t % .30) / .008, 0, 1) * .30).astype(np.float32)
    if kind == "glitch":                                        # a machine switches voices
        steps = np.repeat(np.random.default_rng(5).uniform(220, 1900, 40), len(t) // 40 + 1)[: len(t)]
        return (np.sign(np.sin(2 * np.pi * np.cumsum(steps) / SR)) * np.exp(-t * 11) * .12 + band(noise(len(t), 11), 1500, 8000) * np.exp(-t * 26) * .25).astype(np.float32)
    if kind == "purr":                                          # a sleeping cat: 26 soft beats a second, breathing in and out
        return (band(noise(len(t), 12), 45, 420) * (.5 + .5 * np.sin(2 * np.pi * 26 * t)) ** 2 * np.sin(np.pi * np.clip(t / 1.15, 0, 1)) ** .7 * 1.5).astype(np.float32)
    if kind == "pulse":                                         # a heart monitor: one beat
        return (np.sin(2 * np.pi * 980 * t) * (t < .11) * np.clip(t / .006, 0, 1) * np.clip((.11 - t) / .02, 0, 1) * .30).astype(np.float32)
    if kind == "flat":                                          # and no more beats
        return (np.sin(2 * np.pi * 980 * t) * np.clip(t / .006, 0, 1) * np.clip((1.18 - t) / .25, 0, 1) * .24).astype(np.float32)
    if kind == "buzz":                                          # a telephone that shakes on a table
        return (np.sign(np.sin(2 * np.pi * 148 * t)) * band(noise(len(t), 13), 80, 900) * ((t % .42) < .26) * (t < .72) * 1.1 + np.sin(2 * np.pi * 148 * t) * ((t % .42) < .26) * (t < .72) * .16).astype(np.float32)
    if kind == "lock":                                          # a padlock snaps shut
        return (sum(np.pad(band(noise(1500, 70 + i), (900, 2200)[i], 9000) * np.exp(-np.arange(1500) / (160, 90)[i]), (int(i * .055 * SR), len(t)))[: len(t)] * (.55, .8)[i] for i in range(2)) + np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 26) * .10).astype(np.float32)
    if kind == "boing":                                         # something springs out
        return (np.sin(2 * np.pi * np.cumsum(260 + 190 * np.exp(-t * 3) * np.sin(2 * np.pi * 13 * t) + 200 * t) / SR) * np.exp(-t * 6.5) * .36).astype(np.float32)
    if kind == "squeak":                                        # a rubber duck
        return (sum(np.pad(np.sin(2 * np.pi * np.cumsum(np.interp(np.arange(6000) / SR, (0, .05, .13), q)) / SR) * np.hanning(6000), (int(i * .17 * SR), len(t)))[: len(t)] for i, q in enumerate(((900, 1750, 1200), (1100, 1500, 800)))) * .30).astype(np.float32)
    if kind == "whine":                                         # a puppy in a box
        return (sweep(620, 1050, .30) * np.sin(np.pi * np.clip(t / .75, 0, 1)) * (1 + .3 * np.sin(2 * np.pi * 7 * t)) * .16).astype(np.float32)
    if kind == "news":                                          # three urgent notes
        return (chime((69, 69, 76), .15, "synth") * .85).astype(np.float32)
    if kind == "chomp":                                         # a big bite
        return (sum(np.pad(band(noise(3600, 80 + i), 250, 3800) * np.exp(-np.arange(3600) / 620), (int(i * .24 * SR), len(t)))[: len(t)] for i in range(3)) * .50).astype(np.float32)
    if kind == "print":                                         # a small machine spits out a ticket: whirr, then a clack
        whirr = band(noise(len(t), 14), 700, 4200) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 58 * t))) * np.clip(t / .02, 0, 1) * np.clip((.24 - t) / .03, 0, 1)
        return (whirr * .30 + np.pad(band(noise(1300, 84), 1100, 7000) * np.exp(-np.arange(1300) / 150), (int(.25 * SR), len(t)))[: len(t)] * .60).astype(np.float32)
    if kind == "creak":                                         # an old metal joint bends
        return (np.sign(np.sin(2 * np.pi * np.cumsum(38 + 46 * np.sin(np.pi * np.clip(t / .42, 0, 1))) / SR)) * band(noise(len(t), 15), 500, 2600) * np.sin(np.pi * np.clip(t / .42, 0, 1)) * .55 + sweep(540, 760, .4) * np.sin(np.pi * np.clip(t / .42, 0, 1)) * .05).astype(np.float32)
    if kind == "beam":                                          # a big lamp comes on and hums
        return ((np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t) + .25 * np.sin(2 * np.pi * 400 * t)) * np.clip(t / .05, 0, 1) * np.clip((1.15 - t) / .6, 0, 1) * .14 + band(noise(len(t), 16), 900, 6000) * np.exp(-t * 60) * .45).astype(np.float32)
    if kind == "knock":                                         # a knuckle on cardboard: not gold at all
        return (sum(np.pad((np.sin(2 * np.pi * 165 * np.arange(3000) / SR) * .6 + band(noise(3000, 87 + i), 120, 1100)) * np.exp(-np.arange(3000) / 380), (int(i * .15 * SR), len(t)))[: len(t)] for i in range(2)) * .50).astype(np.float32)
    if kind == "wub":                                           # the name as a sound: a fat bass that opens and closes its mouth twice
        u = t / .25
        body = sum(np.sin(2 * np.pi * np.cumsum(k * (58 + 30 * np.exp(-t * 26))) / SR + k) / k ** (1.9 - 1.5 * np.sin(np.pi * np.clip(u % 1, 0, 1)) ** 2 * (u < 2)) for k in range(1, 15))
        return (np.tanh(body * .9) * np.clip((.50 - t) / .10, 0, 1) * (.55 + .45 * np.sin(np.pi * np.clip(u % 1, 0, 1))) * .52 + sweep(150, 46, .12) * np.exp(-t * 11) * .7).astype(np.float32)
    if kind == "ting":                                          # a wink: one clear high bell with a shimmer
        return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((2637, 5, .5), (5274, 8, .22), (7902, 12, .12), (3951, 7, .22))) * np.clip(t / .002, 0, 1) * (1 + .25 * np.sin(2 * np.pi * 11 * t)) * .42).astype(np.float32)
    if kind == "rush":                                          # something big flies past
        a = noise(len(t), 21)
        return ((band(a, 250, 1400) * np.exp(-((t - .17) / .09) ** 2) + band(a, 1400, 6000) * np.exp(-((t - .20) / .06) ** 2) * .6) * .62).astype(np.float32)
    if kind == "splat":                                         # a soft body meets a window
        return (band(noise(len(t), 22), 180, 2600) * np.exp(-t * 34) * .85 + sweep(300, 90, .07) * np.exp(-t * 24) * .6).astype(np.float32)
    if kind == "slide":                                         # and slips down the glass
        return (np.sin(2 * np.pi * np.cumsum(1250 - 1500 * t + 90 * np.sin(2 * np.pi * 27 * t)) / SR) * np.sin(np.pi * np.clip(t / .34, 0, 1)) ** 1.5 * .13).astype(np.float32)
    if kind == "tada":                                          # a button that was worth pressing
        return (chime((69, 73, 76, 81, 85), .045, "keys") * .75 + chime((57, 64), .0, "bell") * .3 + band(noise(len(t), 23), 3000, 9000) * np.exp(-t * 6) * .07).astype(np.float32)
    if kind == "end":
        return (chime((69, 73, 76, 81), .06, "keys") * .8).astype(np.float32)
    return np.zeros(1, np.float32)


def air(place, night, seconds):
    """The quiet sound of a place: waves, birds, crickets, or a room full of people far away."""
    n = int(seconds * SR)
    t, g = np.arange(n) / SR, np.random.default_rng(len(place))
    if place == "beach":
        a = band(noise(n, 50), 150, 2600) * (.25 + .75 * np.sin(np.pi * t / 5.5) ** 4) * .10
    elif place in ("park", "village", "citadel") and not night:
        a = band(noise(n, 51), 200, 1500) * .012
        for _ in range(int(seconds * 1.1) + 1):
            s, f, i = g.uniform(.05, .12), g.uniform(2700, 4600), int(g.uniform(0, max(seconds - 1, .1)) * SR)
            for r in range(int(g.integers(2, 5))):
                u = np.arange(int(s * SR)) / SR; j = i + int(r * s * 1.5 * SR)
                w = np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(np.pi * u / s)) / SR) * np.sin(np.pi * u / s) * .022
                a[j:j + len(w)] += w[: max(0, len(a) - j)]
    elif night and place in ("park", "village", "citadel", "beach"):
        a = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 21 * t) > .2) * (np.sin(2 * np.pi * .9 * t) > 0) * .008
    elif place in ("cafe", "market", "street", "shop"):
        a = band(noise(n, 52), 220, 1100) * (.7 + .3 * np.sin(2 * np.pi * .31 * t) * np.sin(2 * np.pi * .83 * t)) * .020
    else:
        a = band(noise(n, 53), 90, 420) * .008
    return (a * np.clip(t / .4, 0, 1) * np.clip((seconds - t) / .4, 0, 1)).astype(np.float32)


# ------------------------------------------------------------------ the mix

def finer(a, rate):
    """A recording at this file's rate."""
    n = int(len(a) * SR / rate)
    return (np.fft.irfft(np.fft.rfft(a), n) * n / len(a)).astype(np.float32)


def mix(voice, rate, cues, moods, places, style, folder: Path, out: Path, silent=()):
    """Voice in front, music and effects behind it, at the loudness phones expect.

    cues: [(time, kind)] or [(time, kind, how loud, 1 is normal)]; moods: see music; places: [(start, end, place, night)]; silent: [(start, end)] where the music stops.
    """
    import wave
    seconds = len(voice) / rate
    n = int(seconds * SR)
    raw, clean = folder / "voice.wav", folder / "voice_clean.wav"

    def save(f, a):
        with wave.open(str(f), "wb") as w:
            w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())

    v = np.zeros(n, np.float32)
    if np.abs(voice).max() > 0:
        a = finer(voice, rate)[:n]
        save(raw, (a / np.abs(a).max() * .8)[:, None])
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", "highpass=f=75,acompressor=threshold=-22dB:ratio=3:attack=6:release=140:makeup=2.5,equalizer=f=3600:t=q:w=1.1:g=2.5",
                        "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(clean)], check=True, stdin=subprocess.DEVNULL)
        with wave.open(str(clean)) as w:
            c = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        v[: min(n, len(c))] = c[:n]
    # How much somebody is speaking, for making room
    step = SR // 100
    level = np.sqrt(np.add.reduceat(v ** 2, np.arange(0, n, step)) / step)
    hold = np.convolve(level > .02, np.ones(45), "same") > 0
    k = np.exp(-np.linspace(-3, 3, 41) ** 2)
    speaking = np.interp(np.arange(n) / step, np.arange(len(hold)), np.convolve(np.pad(hold.astype(float), 20, "edge"), k / k.sum(), "valid"))[:, None]
    bed = music(seconds, moods, style)[:n]
    bed *= .16 / max(float(np.sqrt((bed ** 2).mean())), 1e-6)
    said = float(np.sqrt((v[np.abs(v) > .01] ** 2).mean())) if v.any() else 0
    under = .16 if not said else said * 10 ** (-17 / 20) / .16 * .16 / .16          # while speaking, music sits 17 dB below the voice
    gain = (1.0 if not said else under * 2.2) * (1 - speaking) + (under if said else 1.0) * speaking
    for a, b in silent:
        s = np.arange(n) / SR
        gain = gain * (1 - np.clip((s - a) / .05, 0, 1) * np.clip((b - s) / .05, 0, 1))[:, None]
    fx = np.zeros((n, 2), np.float32)
    for a, b, place, night in places:
        add(fx, a, air(place, night, b - a), 1.6)
    for at, kind, *loud in cues:
        add(fx, at, cue(kind), (.85 if kind in ("open", "end") else .55) * (loud[0] if loud else 1))
    total = v[:, None] + bed * gain + fx * (1 - .35 * speaking) * (max(said, .08) / .16)
    total /= max(np.abs(total).max() / .97, 1)
    rough = folder / "rough.wav"
    save(rough, total)
    # Measure, then bring to the wanted loudness in one even step
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(rough), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr
    now = float(m.rsplit("I:", 1)[1].split("LUFS")[0])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(rough), "-af", f"volume={LOUD - now:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=disabled", "-ar", str(SR), "-sample_fmt", "s16", str(out)],
                   check=True, stdin=subprocess.DEVNULL)
