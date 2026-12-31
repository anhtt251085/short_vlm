"""The first seconds and the pace of a video: what makes people stop, and what keeps them.

- The opening line fills the screen, word by word, while the camera pulls back from close up.
- A thin line at the top shows how much is left.
- Sounds follow the picture: every cut, thing, action, and feeling has its cue.
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import world

W, H = 1080, 1920
HOLD = 2.5                      # how long the big opening line stays at most
FEEL = {"worried": 0, "sad": 0, "tired": 0, "angry": 0, "happy": 2, "joy": 2}
CUE = {"cheer": "joy", "worry": "sad", "tired": "sad", "type": "tap", "write": "tap", "walk": "step", "jog": "step", "give": "pop"}


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def title(text, accent, font, wrap):
    """The opening line in big letters. Returns a function: number of words shown -> picture. The strongest words are in colour."""
    size = 128
    while size > 64:
        f = font(size)
        lines = wrap(text, f, W - 150)
        if len(lines) * size * 1.2 <= 390 and max(f.getlength(x) for x in lines) <= W - 130:
            break
        size -= 6
    f, step = font(size), int(size * 1.20)
    words = [(i, w) for i, x in enumerate(lines) for w in x.split()]
    loud = strongest([w for _, w in words])

    @lru_cache(maxsize=24)
    def shown(n):
        im = Image.new("RGBA", (W, step * len(lines) + 90), (0, 0, 0, 0))
        letters, d0 = Image.new("RGBA", im.size, (0, 0, 0, 0)), ImageDraw.Draw(im)
        d, k = ImageDraw.Draw(letters), 0
        for i, line in enumerate(lines):
            x, y = (W - f.getlength(line)) / 2, 45 + step // 2 + i * step
            for w in line.split():
                if k < n:
                    d0.text((x + 3, y + 10), w, font=f, fill=(10, 14, 34, 190), anchor="lm", stroke_width=16, stroke_fill=(10, 14, 34, 190))
                    d.text((x, y), w, font=f, fill=accent if k in loud else (255, 255, 255), anchor="lm", stroke_width=11, stroke_fill=(16, 20, 44))
                x += f.getlength(w + " "); k += 1
        im = im.filter(ImageFilter.GaussianBlur(9))
        im.alpha_composite(letters)
        return im
    shown.words = len(words)
    return shown


def strongest(words):
    """Numbers, turning words, and named things carry the line."""
    hit = {i for i, w in enumerate(words) if any(c.isdigit() for c in w)}
    if not hit:
        hit = {j for i, n, _ in world.scan(words, "object")[:1] for j in range(i, i + n)}
    return hit or {max(range(len(words)), key=lambda i: len(words[i]))} if words else set()


def lay_title(frame, picture, t, end):
    """Words land one after another in the first moments; the whole line then flies off upwards."""
    n = min(int(t / .085) + 2, picture.words)
    im = picture(n)
    out = ease_out((t - end + .28) / .28)
    land = 1 + .10 * (1 - ease_out(t / .22))
    if land > 1.002:
        im = im.resize((round(im.width * land), round(im.height * land)), Image.BILINEAR)
    frame.paste(im, ((W - im.width) // 2, round(300 - im.height / 2 - 620 * out)), im)


def punch(t):
    """How near the camera is at the very start: it opens close and settles."""
    return 1 + .16 * (1 - ease_out(t / .75))


def progress(frame, share, accent):
    d = ImageDraw.Draw(frame)
    d.rectangle([0, 0, W, 9], fill=(20, 24, 48))
    d.rectangle([0, 0, round(W * share), 9], fill=accent)


# ------------------------------------------------------------------ what is heard

def listen(scenes, acting, things, closer, shots, total):
    """Cues, the mood of the music, and places, all from what is seen. See sound.mix."""
    cues, moods = [(0.0, "open")], []
    energy = 1
    for k, s in enumerate(scenes):
        if k:
            cues.append((s["start"] - .10, "cut"))
        for a, people in acting[k]:
            lead = people[0]
            energy = FEEL.get(lead.feeling, energy)
            moods.append((a, energy))
            if (c := CUE.get(lead.action)) or lead.feeling == "surprised":
                cues.append((a + .12, c or "shock"))
        if not acting[k]:
            energy = {"worried": 0, "happy": 2, "celebrate": 2}.get(s["beat"].visual.pose, max(energy, 1))
            moods.append((s["start"], energy))
        for m in things[k]:
            if not any(m is c for _, _, c in closer):
                cues.append((m.start, "coin" if m.name in ("coins", "banknotes", "piggy", "wallet") else "pop"))
    cues += [(a - .08, "big") for a, _, _ in closer]
    last = scenes[-1]["start"] if len(scenes) > 1 else max(total - 1.2, 0)
    cues.append((last + .05, "end"))
    moods[-1] = (moods[-1][0], 2)
    # No two sounds on top of each other: the rarer one wins
    order = ["open", "end", "shock", "joy", "sad", "big", "coin", "tap", "step", "pop", "cut"]
    kept = []
    for at, c in sorted(cues, key=lambda q: order.index(q[1])):
        if all(abs(at - b) > .28 for b, _ in kept):
            kept.append((max(at, 0.0), c))
    places = [(s.start, (shots[i + 1].start if i + 1 < len(shots) else total), s.place, s.night) for i, s in enumerate(shots)]
    return sorted(kept), moods, places
