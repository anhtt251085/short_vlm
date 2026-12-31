"""Paints everything around the character: the place with a moving camera, light, drifting particles, and things."""

from __future__ import annotations

import math
import zlib
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import world
from .actors import COLOURS

W, H, FPS = 1080, 1920, 30
ANCHOR = (540, 520)            # the camera closes in on this point, just above the ears, so they never reach the headline
CLOSE = (1.0, 1.11, 1.04, 1.13)                    # how near the camera is, shot after shot
LOOK = (0.50, 0.18, 0.82, 0.36, 0.66)              # which part of the place it looks at, from left (0) to right (1)
DRIFT = {"park": ("leaf", (126, 176, 70)), "village": ("leaf", (170, 190, 80)), "citadel": ("leaf", (246, 170, 190)), "street": ("leaf", (250, 205, 120)),
         "studio": ("dot", (120, 220, 255)), "bedroom": ("dot", (255, 236, 190))}
NIGHT_TONE = (0.90, 0.90, 1.0)


@lru_cache(maxsize=8)
def place_picture(name: str, night: bool):
    f = world.place_file(name, night)
    if f is None:
        return None
    a = np.asarray(Image.open(f).convert("RGB"))
    return cv2.GaussianBlur(a, (0, 0), a.shape[1] / 750)          # a little out of focus, so the character stands out


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Scenery:
    """The camera's path through the places of one video."""

    def __init__(self, shots, times, smooth, plain):
        n = len(times)
        self.plain, self.times = plain, times
        starts = [s.start for s in shots]
        at = np.clip(np.searchsorted(starts, times, "right") - 1, 0, None)
        ends = starts[1:] + [times[-1] + 0.1]
        close, look = np.zeros(n), np.zeros(n)
        for k, i in enumerate(at):
            p = (times[k] - starts[i]) / max(ends[i] - starts[i], 0.1)
            close[k] = CLOSE[i % len(CLOSE)] + 0.025 * p
            look[k] = LOOK[i % len(LOOK)] + (0.10 if i % 2 else -0.10) * (p - 0.5)
        self.close = smooth(close, 0.55)
        # The view glides while the place stays the same, and starts afresh in a new place
        self.runs = []                                            # (first frame, picture, night, name)
        for k, i in enumerate(at):
            key = (shots[i].place, shots[i].night)
            if not self.runs or self.runs[-1][1:] != key:
                self.runs.append((k, *key))
        self.look = look.copy()
        for (a, *_), b in zip(self.runs, [r[0] for r in self.runs[1:]] + [n]):
            self.look[a:b] = smooth(look[a:b], 0.7)[: b - a]
        self.run_at = np.clip(np.searchsorted([r[0] for r in self.runs], np.arange(n), "right") - 1, 0, None)
        self.bits = {}

    def view(self, name, night, look, close, blur=0.0, rise=0.35):
        """rise: which part of the height is seen when the picture is larger than the frame, from top (0) to bottom (1)."""
        im = place_picture(name, night)
        if im is None:
            return self.plain
        h, w = im.shape[:2]
        s = max(H / h, W / w) * 1.09 * close
        x = np.clip(look, 0, 1) * (w * s - W)
        out = cv2.warpAffine(im, np.array([[s, 0, -x], [0, s, -rise * (h * s - H)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if blur:
            small = cv2.GaussianBlur(cv2.resize(out, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), blur / 4)
            out = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
        return out

    def behind(self, k):
        """The place behind the character, before the camera closes in. Far things grow less than near ones."""
        i = self.run_at[k]
        first, name, night = self.runs[i]
        z = self.close[k] ** -0.55 * 1.02
        out = self.view(name, night, self.look[k], z)
        since = k - first
        if i and since < 9:                                       # one place melts into the next
            before = self.view(*self.runs[i - 1][1:], self.look[first - 1], z)
            out = cv2.addWeighted(before, 1 - ease((since + 1) / 9), out, ease((since + 1) / 9), 0)
        return out

    def around(self, k, close, rise):
        """The place around people who act: seen whole, down to the floor."""
        i = self.run_at[k]
        return self.view(*self.runs[i][1:], self.look[k], close, rise=rise)

    def night(self, k):
        return self.runs[self.run_at[k]][2]

    def zoom(self, frame, k):
        z = float(self.close[k])
        if z < 1.002:
            return frame
        m = np.array([[z, 0, ANCHOR[0] * (1 - z)], [0, z, ANCHOR[1] * (1 - z)]])
        return cv2.warpAffine(frame, m, (W, H), flags=cv2.INTER_LINEAR)

    def grade(self, frame, k):
        """Cooler, dimmer light in the evening, on the character too."""
        i = self.run_at[k]
        now, before = float(self.runs[i][2]), float(self.runs[max(i - 1, 0)][2])
        a = before + (now - before) * ease((k - self.runs[i][0] + 1) / 9)
        if a == 0:
            return frame
        ramp = np.arange(256)[:, None] * (1 - a * (1 - np.array(NIGHT_TONE)))
        return cv2.LUT(frame, ramp.round().astype(np.uint8).reshape(256, 1, 3))

    def drift(self, im, k):
        """A few leaves, petals, or specks of light floating past."""
        name, night = self.runs[self.run_at[k]][1:]
        kind, colour = DRIFT.get(name, ("dot", (255, 248, 225)))
        if night:
            kind, colour = "dot", (255, 220, 130)
        t = self.times[k]
        for q in range(11 if kind == "leaf" else 16):
            g = np.random.default_rng(zlib.crc32(f"{name}{q}".encode()))
            x0, y0, speed, size, phase = g.uniform(0, W), g.uniform(0, H), g.uniform(35, 90), g.uniform(0.6, 1.25), g.uniform(0, 6.3)
            if kind == "leaf":
                y, x = (y0 + speed * 1.6 * t) % (H + 80) - 40, (x0 + speed * t + 36 * math.sin(t * 1.3 + phase)) % (W + 80) - 40
                s = speck(kind, colour, round(size * 4), int((t * 60 + phase * 57) % 360 // 15))
            else:
                y, x = (y0 - speed * 0.45 * t) % (H + 40) - 20, x0 + 24 * math.sin(t * 0.7 + phase)
                s = speck(kind, colour, round(size * 4), 0)
            im.paste(s, (round(x), round(y)), s)
        return im

    # -------------------------------------------------------------- close-ups

    def close_up(self, k, moment, accent, colour=""):
        """The thing being talked about fills the picture, in the same place."""
        first, name, night = self.runs[self.run_at[k]]
        t = self.times[k] - moment.start
        frame = self.grade(self.view(name, night, 0.5 + 0.06 * t, 1.35 + 0.05 * t, blur=17), k)
        im = Image.fromarray(frame)
        g = glow(accent)
        im.paste(g, (W // 2 - g.width // 2, 930 - g.height // 2), g)
        size = 800 * (1 + 0.035 * t) * (1 - 0.16 * (1 - ease(t / 0.22)))
        self.place_thing(im, moment.name, W / 2, 930 + 9 * math.sin(t * 2.2), size, 4.5 * math.sin(t * 1.5 - 0.5), colour)
        return im

    @staticmethod
    def place_thing(im, name, cx, cy, size, degrees, colour=""):
        a = thing(name, colour)
        s = size / a.shape[1]
        c, q = s * math.cos(math.radians(degrees)), s * math.sin(math.radians(degrees))
        n = int(size * 1.12)
        half = a.shape[1] / 2
        x0, y0 = math.floor(cx - n / 2), math.floor(cy - n / 2)
        m = np.array([[c, -q, cx - x0 - c * half + q * half], [q, c, cy - y0 - q * half - c * half]])
        im_a = cv2.warpAffine(a, m, (n, n), flags=cv2.INTER_AREA if s < 0.6 else cv2.INTER_LINEAR)
        alpha = im_a[..., 3]
        shade = Image.fromarray(cv2.GaussianBlur((alpha * 0.36).astype(np.uint8), (0, 0), n / 45))
        im.paste((18, 22, 48), (x0 + round(n * .02), y0 + round(n * .045)), shade)
        box = (max(x0, 0), max(y0, 0), min(x0 + n, im.width), min(y0 + n, im.height))
        part = im_a[box[1] - y0:box[3] - y0, box[0] - x0:box[2] - x0].astype(np.uint16)
        under = np.asarray(im.crop(box), np.uint16)
        im.paste(Image.fromarray(np.minimum(part[..., :3] + (under * (255 - part[..., 3:]) + 127) // 255, 255).astype(np.uint8)), box[:2])


@lru_cache(maxsize=64)
def thing(name, colour=""):
    """A thing's picture with colours multiplied by opacity, or nothing if there is no picture. A colour dyes its main colour."""
    f = world.object_file(name)
    if not f.exists():
        return None
    a = np.asarray(Image.open(f).convert("RGBA").resize((720, 720)), np.float32)
    if colour:
        a[..., :3] = dye(a, COLOURS[colour])
    return np.concatenate([a[..., :3] * (a[..., 3:] / 255), a[..., 3:]], -1).round().astype(np.uint8)


def dye(a, colour):
    """Gives the main colour of a picture another colour; flowers, trims, light, and folds stay."""
    hsv = cv2.cvtColor(a[..., :3] / 255, cv2.COLOR_RGB2HSV)
    strong = (a[..., 3] > 200) & (hsv[..., 1] > .35)
    count = np.bincount((hsv[..., 0][strong] / 5).astype(int), minlength=72)
    main = (np.argmax(count + np.roll(count, 1) + np.roll(count, -1)) + .5) * 5
    away = np.abs((hsv[..., 0] - main + 180) % 360 - 180)
    share = (np.clip((32 - away) / 10, 0, 1) * np.clip((hsv[..., 1] - .12) / .08, 0, 1))[..., None]
    grey = hsv[..., 2:] / np.median(hsv[..., 2][strong & (away < 20)])
    new = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], np.float32) * grey
    new = np.minimum(new, 255) + np.maximum(new - 255, 0).mean(-1, keepdims=True)
    return a[..., :3] * (1 - share) + np.minimum(new, 255) * share


@lru_cache(maxsize=400)
def speck(kind, colour, size, turn):
    n = 12 * size
    im = Image.new("RGBA", (n, n), (*colour, 0))
    d = ImageDraw.Draw(im)
    if kind == "leaf":
        d.ellipse([n * .28, n * .40, n * .72, n * .60], fill=(*colour, 215))
        return im.rotate(turn * 15, Image.BICUBIC)
    d.ellipse([n * .36, n * .36, n * .64, n * .64], fill=(*colour, 150))
    return im.filter(ImageFilter.GaussianBlur(n / 11))


@lru_cache(maxsize=16)
def glow(accent, size=1040):
    y, x = np.mgrid[0:size // 4, 0:size // 4] / (size / 8) - 1
    a = np.clip(1 - np.hypot(x, y), 0, 1) ** 1.2 * 215
    im = np.dstack([np.full(a.shape, c) for c in (255, 250, 236)] + [a]).astype(np.uint8)
    return Image.fromarray(im, "RGBA").resize((size, size), Image.BILINEAR)


@lru_cache(maxsize=16)
def bubble(accent, size=416):
    """A bright round window for a thing beside the character."""
    k = 2
    im = Image.new("RGBA", ((size + 48) * k,) * 2, (18, 22, 48, 0))
    ImageDraw.Draw(im).ellipse([24 * k, 34 * k, (size + 24) * k, (size + 34) * k], fill=(18, 22, 48, 105))
    im = im.filter(ImageFilter.GaussianBlur(11 * k))
    d = ImageDraw.Draw(im)
    d.ellipse([24 * k, 24 * k, (size + 24) * k, (size + 24) * k], fill=(*accent, 255))
    d.ellipse([33 * k, 33 * k, (size + 15) * k, (size + 15) * k], fill=(255, 253, 247, 255))
    return im.resize((size + 48,) * 2, Image.LANCZOS)
