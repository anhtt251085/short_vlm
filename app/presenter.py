"""A character presents: builds a talking video from its picture library, without Blender or a GPU.

Each library (assets/character/<id>_sprites) holds one character in layers: tail, body with in-between frames
for every arm gesture, head, and patches for the mouth, eyes, and brows. For every frame this module
blends the mouth pictures nearest to the sound being spoken, moves face, head, and arms gradually from
one emotion to the next, sets the scene in a place that fits the words (world.py, scenery.py), shows things
when they are named, and adds a headline and word-by-word captions.
"""

from __future__ import annotations

import colorsys
import json
import math
import subprocess
import sys
import wave
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from functools import cached_property, lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "model_lab"))  # lip-sync lives with the model tools
from modellab import lipsync  # noqa: E402

from . import actors, hook, world  # noqa: E402
from .cast import CAST  # noqa: E402
from .scenery import Scenery, bubble, ease, thing  # noqa: E402
from .schemas import Brief  # noqa: E402
from .sound import mix  # noqa: E402

cv2.setNumThreads(1)          # frames are drawn side by side instead

LIBRARY = ROOT / "assets" / "character"
W, H, FPS, RATE = 1080, 1920, 30, 24000
SIZE = 0.88                     # how large the character is drawn; smaller shows more of the place
TOP = 562                       # where the top of a pose picture sits on the frame; its lower end stays below the frame
LEAD, GAP, TAIL = 0.25, 0.40, 0.80   # silence before, between, and after the scenes (seconds)
NAVY, WHITE = (28, 34, 71), (255, 255, 255)
# Where the character stands (x of its centre) and where the prop goes (centre x, y), with a prop on screen
PLACE = {"pointing": (330, (846, 1105)), "celebrate": (400, (846, 760))}
DEFAULT_PLACE = (365, (846, 770))
THING = 346                     # size of a thing in its round window
PAD = 70                        # empty border around moving parts, so turning them never cuts them off
FONTS = [str(ROOT / "assets" / "fonts" / "BeVietnamPro_800ExtraBold.ttf"), "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]


def available(name: str = "fox", outfit: str = "") -> bool:
    return name in CAST and CAST[name].ready(outfit)


@lru_cache(maxsize=None)
def font(size: int):
    for p in FONTS:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


# ------------------------------------------------------------------ picture library

class Presenter:
    """One layered character: tail, body with moving arms, head, and patches for mouth, eyes, and brows."""

    def __init__(self, name="fox", outfit=""):
        self.folder = LIBRARY / f"{name}_sprites"
        self.wardrobe = LIBRARY / f"{name}_{outfit}_sprites" if outfit else self.folder      # another outfit is another set of bodies
        m = json.loads((self.folder / "character.json").read_text())
        self.center, self.neck, self.tail_at = m["center_x"], m["neck"], m["tail"]
        self.steps, self.face_steps, self.front = m["steps"], m["face_steps"], set(m["front_hand"])
        self.expressions, self.moods = m["expressions"], m["moods"]
        self.boxes = {k: v for f in self.wardrobe.glob("arms_*.json") for k, v in json.loads(f.read_text()).items()}
        tail = self._load("tail")
        box = tail.getbbox() or (0, 0, 1, 1)                        # some have no tail to show
        self.tail, self.tail_box = self._pad(self._multiply(tail.crop(box))), (box[0] - PAD, box[1] - PAD)
        self.head = self._pre("head")
        self.head_box = m["head"]
        self.opens, self.lips = np.array(m["opens"]), np.array(m["lips"])
        self.mouth, self.eyes = self._area(m["mouth"]), self._area(m["eyes"])
        # mouths[mood][lip shape][jaw opening], from sad to smiling
        self.moods = sorted(self.moods, key=["sad", "calm", "smile"].index)
        self.mouths = np.stack([[[self._pre(f"m_{q}_{i}{j}") for j in range(len(self.opens))] for i in range(len(self.lips))] for q in self.moods])
        self.bites = np.stack([self._pre(f"m_{q}_fv") for q in self.moods])
        neutral = self.head[self.eyes[0]]
        self.faces = {e: [neutral] + [self._pre(f"x_{e}_{k}") for k in range(1, self.face_steps + 1)] for e in self.expressions}
        self.faces["neutral"] = [neutral] * (self.face_steps + 1)
        self.lids = {e: [(b / 100, self._pre(f"b_{e}_{b}")) for b in m["blinks"]] for e in self.faces}

    def _load(self, name):
        return Image.open((self.wardrobe if name.startswith("a_") else self.folder) / f"{name}.webp").convert("RGBA")

    @staticmethod
    def _multiply(im):
        """Colours multiplied by opacity, so pictures can be mixed and turned without dark edges."""
        a = np.asarray(im, np.float32)
        return np.concatenate([a[..., :3] * (a[..., 3:] / 255), a[..., 3:]], -1).round().astype(np.uint8)

    def _pre(self, name):
        return self._multiply(self._load(name))

    @staticmethod
    def _pad(a):
        return np.pad(a, ((PAD, PAD), (PAD, PAD), (0, 0)))

    def _area(self, box, soft=14):
        """Where a patch goes inside the head picture, and a mask that fades it out at the edges."""
        x0, y0 = box[0] - self.head_box[0], box[1] - self.head_box[1]
        w, h = box[2] - box[0], box[3] - box[1]
        x, y = np.minimum(np.arange(w), np.arange(w)[::-1]), np.minimum(np.arange(h), np.arange(h)[::-1])
        mask = np.clip(np.minimum(x[None], y[:, None]) / soft, 0, 1)[..., None].astype(np.float32)
        return (slice(y0, y0 + h), slice(x0, x0 + w)), mask

    @lru_cache(maxsize=48)
    def arms(self, name):
        """A body picture at drawing size, with a soft shadow under the chin."""
        im, box = self._load(f"a_{name}"), self.boxes[name]
        if not name.endswith("_hand"):
            a = np.asarray(im, np.float32).copy()
            y, x = np.mgrid[box[1]:box[1] + im.height, box[0]:box[0] + im.width]
            d = ((x - self.neck[0]) / 170) ** 2 + ((y - self.neck[1] - 50) / 62) ** 2
            a[..., :3] *= (1 - 0.42 * np.exp(-d))[..., None]
            im = Image.fromarray(a.astype(np.uint8), "RGBA")
        x, y = math.floor(box[0] * SIZE), math.floor(box[1] * SIZE)
        m = np.array([[SIZE, 0, box[0] * SIZE - x], [0, SIZE, box[1] * SIZE - y]])
        size = (math.ceil(im.width * SIZE) + 1, math.ceil(im.height * SIZE) + 1)
        return cv2.warpAffine(self._multiply(im), m, size, flags=cv2.INTER_LINEAR), (x, y)

    def mouth_picture(self, v, mood=1.0):
        """Blend of the pictures around this mouth: jaw opening, lip shape, and mood (-1 sad to 1 smiling)."""
        op, w = float(np.clip(v[0], 0, self.opens[-1])), float(np.clip(v[1], self.lips[-1], self.lips[0]))
        j = min(int(np.searchsorted(self.opens, op, "right")) - 1, len(self.opens) - 2)
        i = min(int((self.lips >= w).sum()) - 1, len(self.lips) - 2)
        q = min(int(np.clip(mood, -1, 1) + 1), 1)
        fj = (op - self.opens[j]) / (self.opens[j + 1] - self.opens[j])
        fi = (self.lips[i] - w) / (self.lips[i] - self.lips[i + 1])
        fq = float(np.clip(mood, -1, 1)) + 1 - q
        weights = np.array([a * b * c for a in (1 - fq, fq) for b in (1 - fi, fi) for c in (1 - fj, fj)], np.float32)
        out = np.tensordot(weights, self.mouths[q:q + 2, i:i + 2, j:j + 2].reshape(8, *self.mouths.shape[3:]).astype(np.float32), 1)
        b = float(np.clip(v[5] * 1.3 - 0.2, 0, 1))
        return out if b == 0 else (1 - b) * out + b * ((1 - fq) * self.bites[q] + fq * self.bites[q + 1])

    def eye_picture(self, expression="neutral", amount=1.0, blink=0.0):
        """Brows, lids, and gaze part of the way into an expression, with a blink on top."""
        f = float(np.clip(amount, 0, 1)) * self.face_steps
        k = min(int(f), self.face_steps - 1)
        a, b = self.faces[expression][k:k + 2]
        out = a + (f - k) * (b.astype(np.float32) - a)
        if blink <= 0:
            return out
        amount = f / self.face_steps
        lids = [(0.0, out)] + [(s, (1 - amount) * n + amount * e.astype(np.float32)) for (s, n), (_, e) in zip(self.lids["neutral"], self.lids[expression])]
        k = next(n for n in range(1, len(lids)) if blink <= lids[n][0] + 1e-6)
        (s0, p0), (s1, p1) = lids[k - 1], lids[k]
        return p0 + (blink - s0) / (s1 - s0) * (p1 - p0)

    @staticmethod
    def _turn(im, corner, pivot, degrees, move=(0.0, 0.0), how=cv2.INTER_CUBIC):
        """Turn a layer about a point, shift it, and bring it to drawing size, by fractions of a pixel, so slow movement stays smooth.

        corner: where the layer sits in the character's picture; pivot: the point it turns about, in the same picture.
        Returns the layer and where it goes.
        """
        c, s = SIZE * math.cos(math.radians(degrees)), SIZE * math.sin(math.radians(degrees))
        x, y = math.floor(corner[0] * SIZE), math.floor(corner[1] * SIZE)
        px, py = pivot[0] - corner[0], pivot[1] - corner[1]
        qx, qy = (pivot[0] + move[0]) * SIZE - x, (pivot[1] + move[1]) * SIZE - y
        m = np.array([[c, -s, qx - c * px + s * py], [s, c, qy - s * px - c * py]])
        out = cv2.warpAffine(im, m, (math.ceil(im.shape[1] * SIZE) + 1, math.ceil(im.shape[0] * SIZE) + 1), flags=how)
        return np.minimum(out, out[..., 3:]), (x, y)            # sharpening must not make a colour stronger than its opacity

    @staticmethod
    def _lay(frame, im, x, y):
        """Lay a turned picture over the frame."""
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + im.shape[1], frame.width), min(y + im.shape[0], frame.height)
        if x1 <= x0 or y1 <= y0:
            return                                              # completely outside the picture
        im = im[y0 - y:y1 - y, x0 - x:x1 - x]
        under = np.asarray(frame.crop((x0, y0, x1, y1)), np.uint16)
        out = im[..., :3] + (under * (255 - im[..., 3:].astype(np.uint16)) + 127) // 255
        frame.paste(Image.fromarray(np.minimum(out, 255).astype(np.uint8)), (x0, y0))

    @cached_property
    def shade(self):
        """A soft shadow the size of the whole character, to set it off from the place behind."""
        body, (bx, by) = self.arms("hub")
        n = 1500
        a = np.zeros((n, n), np.uint8)
        hx, hy = round(self.head_box[0] * SIZE), round(self.head_box[1] * SIZE)
        head = cv2.resize(self.head[..., 3], None, fx=SIZE, fy=SIZE, interpolation=cv2.INTER_AREA)
        for alpha, x, y in ((body[..., 3], bx, by), (head, hx, hy)):
            part = a[y:y + alpha.shape[0], x:x + alpha.shape[1]]
            np.maximum(part, alpha[:part.shape[0], :part.shape[1]], out=part)
        small = cv2.GaussianBlur(cv2.copyMakeBorder(cv2.resize(a, (n // 4, n // 4), interpolation=cv2.INTER_AREA), 40, 0, 40, 40, cv2.BORDER_CONSTANT), (0, 0), 10)
        return Image.fromarray((cv2.resize(small, None, fx=4, fy=4) * 0.40).astype(np.uint8))

    def draw(self, frame, cx, y, p):
        """p: one moment of a performance (see perform)."""
        x = round(cx - self.center * SIZE)
        tail, (tx, ty) = self._turn(self.tail, self.tail_box, self.tail_at, p["wag"], how=cv2.INTER_LINEAR)
        self._lay(frame, tail, x + tx, y + ty)
        step = round(p["reach"] * self.steps)
        name = "hub" if step == 0 else f"{p['gesture']}_{step}"
        body, (bx, by) = self.arms(name)
        self._lay(frame, body, x + bx, y + by)
        head = self.head.copy()
        for (area, mask), new in ((self.eyes, self.eye_picture(p["face"], p["amount"], p["blink"])), (self.mouth, self.mouth_picture(p["mouth"], p["mood"]))):
            head[area] = (head[area] * (1 - mask) + new * mask).round()
        head, (hx, hy) = self._turn(self._pad(head), (self.head_box[0] - PAD, self.head_box[1] - PAD), self.neck, p["tilt"], p["nod"])
        self._lay(frame, head, x + hx, y + hy)
        if step and p["gesture"] in self.front:
            hand, (bx, by) = self.arms(name + "_hand")
            self._lay(frame, hand, x + bx, y + by)


@lru_cache(maxsize=3)
def character(name: str = "fox", outfit: str = "") -> Presenter:
    return Presenter(name, outfit)


# ------------------------------------------------------------------ voice and timing

def read_wav(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768


def write_wav(path, a):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())


def speak(brief: Brief, lang: str, work: Path, make_voice):
    """One trimmed recording per scene, or None if any of them could not be made."""
    def one(job):
        i, text = job
        if not text.strip():
            return np.zeros(int(1.5 * RATE), np.float32)
        raw = make_voice(text, lang, work / f"voice_{i}.mp3")
        if raw is None:
            return None
        f = work / f"voice_{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-ac", "1", "-ar", str(RATE), "-sample_fmt", "s16", str(f)],
                       check=True, capture_output=True)
        a = read_wav(f)
        on = np.where(np.abs(a) > 0.02 * max(np.abs(a).max(), 1e-6))[0]
        return a[max(0, on[0] - 600): on[-1] + 1200] if len(on) else a
    with ThreadPoolExecutor(3) as ex:
        out = list(ex.map(one, enumerate(b.voiceover for b in brief.beats)))
    return None if any(a is None for a in out) else out


def spread(units, seconds):
    """Evenly timed spans, for videos without a voice."""
    size = np.array([u.size if u.text else 3.0 * u.pause for u in units])
    c = np.r_[0, np.cumsum(size)] / max(size.sum(), 1e-6) * seconds
    return [(u.text, float(a), float(b)) for u, a, b in zip(units, c, c[1:])]


def word_times(text, spans, lang):
    """[(written word, start, end)]: the words as written, timed by the syllables they are spoken with."""
    said = [s for s in spans if s[0]]
    words = text.split()
    if not said or not words:
        return []
    n = [sum(1 for u in lipsync.to_units(w, language=lang) if u.text) for w in words]
    if sum(n) != len(said):                      # read differently in context: share the syllables out by length
        c = np.cumsum([max(1, len(w)) for w in words])
        n = np.diff(np.r_[0, np.round(c / c[-1] * len(said))]).astype(int)
    out, i = [], 0
    for w, k in zip(words, n):
        if k:
            out.append([w, said[i][1], said[min(i + k, len(said)) - 1][2]])
            i += k
        elif out:
            out[-1][0] += " " + w                # a lone dash or symbol stays with the word before it
    return [tuple(x) for x in out]


def chunks(words, most=4):
    """Caption lines: up to four words, broken at punctuation, without leaving one word alone."""
    out, part = [], []
    for w in words:
        part.append(w)
        if w[0][-1] in ".,!?;:…" or w is words[-1]:
            n = math.ceil(len(part) / most)
            edges = [round(i * len(part) / n) for i in range(n + 1)]
            out += [part[a:b] for a, b in zip(edges, edges[1:])]
            part = []
    return out


# ------------------------------------------------------------------ graphics

def light(hex_colour):
    """The brief's colour as a bright pastel, so the navy suit and dark text stand out."""
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if s > 0.08:                                # keep greys grey, make real colours clear
        s = max(s, 0.75)
    return np.array(colorsys.hls_to_rgb(h, max(l, 0.78), s)) * 255


def backdrop(brief: Brief):
    c = light(brief.background)
    y = np.linspace(0, 1, H)[:, None]
    grad = (c + (255 - c) * 0.35) * (1 - y) + (c * 0.93) * y
    im = Image.fromarray(np.repeat(grad[:, None], W, 1).astype(np.uint8))
    glow = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(glow).ellipse([-20, 95, 230, 345], fill=95)
    im.paste(Image.new("RGB", im.size, WHITE), mask=glow.filter(ImageFilter.GaussianBlur(26)).resize(im.size))
    return im


def wrap(text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}".strip()
        if cur and f.getlength(t) > width:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]


def headline(text, accent):
    """White card with the scene's headline; text shrinks until the card stays clear of the ears."""
    size = 82
    while True:
        f = font(size)
        lines = wrap(text, f, W - 220)
        if (len(lines) * int(size * 1.22) <= 204 and max(f.getlength(x) for x in lines) <= W - 200) or size <= 40:
            break
        size -= 4
    for narrow in range(W - 220, 300, -20):                 # lines of similar length, no single word left over
        even = wrap(text, f, narrow)
        if len(even) > len(lines) or max(f.getlength(x) for x in even) > narrow:
            break
        lines = even
    step = int(size * 1.22)
    w = int(max(f.getlength(x) for x in lines)) + 100
    h = step * len(lines) + 62
    im = Image.new("RGBA", (w + 40, h + 50), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([20, 26, w + 20, h + 26], 38, fill=(20, 30, 70, 70))
    im = im.filter(ImageFilter.GaussianBlur(9))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 14, w + 20, h + 14], 38, fill=(255, 255, 255, 255))
    d.rounded_rectangle([w // 2 - 50, h - 8, w // 2 + 90, h + 2], 5, fill=accent)
    for i, x in enumerate(lines):
        d.text(((w + 40) // 2, 14 + 26 + step // 2 + i * step), x, font=f, fill=NAVY, anchor="mm")
    return im


def caption(chunk, active, accent):
    """One caption line, with the word being spoken highlighted."""
    size = 74
    while font(size).getlength(" ".join(w[0] for w in chunk)) > W - 130 and size > 36:
        size -= 4
    f = font(size)
    im = Image.new("RGBA", (W, size + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = (W - f.getlength(" ".join(w[0] for w in chunk))) / 2
    for i, w in enumerate(chunk):
        d.text((x, 30 + size // 2), w[0], font=f, fill=accent if i == active else WHITE, anchor="lm", stroke_width=9, stroke_fill=(16, 20, 44))
        x += f.getlength(w[0] + " ")
    return im


def photo_card(path, size=400):
    im = Image.open(path).convert("RGB")
    im.thumbnail((size, size))
    out = Image.new("RGBA", (im.width + 28, im.height + 28), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 30, fill=WHITE)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 20, fill=255)
    out.paste(im, (14, 14), mask)
    return out


def pop(t, length=0.38):
    """0 to 1 with a small overshoot."""
    if t <= 0:
        return 0.0
    if t >= length:
        return 1.0
    x = t / length - 1
    return 1 + 2.7 * x ** 3 + 1.7 * x ** 2


# ------------------------------------------------------------------ acting

# For each pose: facial expression, mouth mood (-1 sad to 1 smiling), head angle, head height, tail speed
ACTING = {
    "idle": ("neutral", 0.55, 1.0, 0, 1.0), "explain": ("curious", 0.50, -2.0, 0, 1.0), "pointing": ("curious", 0.55, 2.5, 0, 1.0),
    "thinking": ("think", 0.05, 4.5, 2, 0.7), "happy": ("joy", 1.0, -3.0, -3, 1.7), "worried": ("worry", -0.85, -3.5, 7, 0.4),
    "celebrate": ("joy", 1.0, 3.0, -5, 2.4),
}


def smooth(x, seconds):
    """Moving average with soft ends, so a sudden change becomes a gradual one."""
    k = np.hanning(2 * int(seconds * FPS) + 3)
    return np.convolve(np.pad(np.asarray(x, float), len(k) // 2, "edge"), k / k.sum(), "valid")


def travel(targets, leave, reach, rest=None):
    """Move from one named state to the next by way of rest. Returns the state and 0..1 progress per frame.

    A change first lets go of the old state, then goes into the new one, so nothing ever jumps.
    """
    names, amounts = [], []
    now, k = targets[0], 0.0 if targets[0] == rest else 1.0
    for want in targets:
        if now != want:
            k -= 1 / (leave * FPS)
            if k <= 0:
                now, k = want, 0.0
        elif now != rest:
            k = min(1.0, k + 1 / (reach * FPS))
        names.append(now); amounts.append(max(k, 0.0))
    k = np.array(amounts)
    return names, k * k * k * (k * (6 * k - 15) + 10)          # slow start and slow finish


def perform(times, poses, level, parts, track, blinks):
    """Everything the character does, frame by frame: face, mouth, head, arms, and tail."""
    t = np.asarray(times)
    lead = lambda s: [poses[min(k + int(s * FPS), len(poses) - 1)] for k in range(len(poses))]
    early = lead(0.18)                                          # the face changes first, then the arms
    faces = [ACTING[p][0] for p in early]
    for n, (a, b) in enumerate(parts):
        if n % 2 == 0:                                          # brows lift as every other phrase starts
            for k in np.where((t >= a - 0.12) & (t < min(b, a + 0.75)))[0]:
                if faces[k] == "neutral":
                    faces[k] = "raised"
    face, amount = travel(faces, 0.26, 0.34, "neutral")
    gesture, reach = travel(lead(0.10), 0.34, 0.44)
    beat = smooth(level, 0.07)
    stress = beat - smooth(level, 0.45)                         # louder than the speech around it
    amount = np.clip(amount * (0.86 + 0.05 * np.sin(t * 1.3) + 0.35 * stress), 0, 1)
    mood = smooth([ACTING[p][1] for p in early], 0.32)
    lean, dip = np.zeros(len(t)), np.zeros(len(t))
    for n, (a, b) in enumerate(parts):
        lean[(t >= a - 0.1) & (t < b + 0.1)] = (1.4, -1.2, 0.8, -1.6)[n % 4]
        dip += 6 * np.exp(-((t - a - 0.10) / 0.12) ** 2)        # a small nod into each phrase
    tilt = smooth([ACTING[p][2] for p in early], 0.58) + smooth(lean, 0.32) + 0.6 * np.sin(t * 1.15) + 0.35 * np.sin(t * 2.3 + 1)
    nod_y = smooth([ACTING[p][3] for p in early], 0.50) + dip - 8 * stress + 1.8 * np.sin(t * 1.7)
    nod_x = 3.5 * np.sin(t * 0.9) + 1.2 * smooth(lean, 0.4)
    speed = smooth([ACTING[p][4] for p in poses], 0.5)
    wag = np.sin(np.cumsum(speed) / FPS * 1.9) * (1.6 + 0.8 * speed)
    # People blink when their expression changes, so the characters do too
    changes = [t[k] for k in range(1, len(t)) if ACTING[early[k]][0] != ACTING[early[k - 1]][0]]
    blinks = [b for b in blinks if all(abs(b - c) > 0.6 for c in changes)] + [c + 0.14 for c in changes]
    shut = np.max([np.interp(t - b, [-0.08, 0.0, 0.04, 0.19], [0, 1, 1, 0]) for b in blinks] or [np.zeros(len(t))], 0)
    return [dict(face=face[k], amount=float(amount[k]), blink=float(shut[k]), mouth=track[k], mood=float(mood[k]), tilt=float(tilt[k]),
                 nod=(float(nod_x[k]), float(nod_y[k])), gesture=gesture[k], reach=float(reach[k]), wag=float(wag[k])) for k in range(len(t))]


# ------------------------------------------------------------------ the video

def plan(brief, lang, work, target_seconds, use_voice, make_voice):
    """Timing for every scene, the soundtrack, and mouth values per frame."""
    voices = speak(brief, lang, work, make_voice) if use_voice else None
    units = [lipsync.to_units(b.voiceover or b.on_screen, language=lang) for b in brief.beats]
    if voices is None:
        size = np.array([max(sum(u.size for u in us), 12) for us in units])
        lengths = size / size.sum() * max(target_seconds - LEAD - TAIL - GAP * (len(units) - 1), 1.5 * len(units))
    else:
        lengths = [len(a) / RATE for a in voices]
    starts = LEAD + np.r_[0, np.cumsum(np.array(lengths) + GAP)[:-1]]
    total = float(starts[-1] + lengths[-1] + TAIL)
    n = math.ceil(total * FPS)
    times = np.arange(n) / FPS
    track = np.tile(lipsync.vec("rest"), (n, 1))
    scenes, parts = [], []
    sound = np.zeros(int(total * RATE) + 1, np.float32)
    for i, (beat, us, a, length) in enumerate(zip(brief.beats, units, starts, lengths)):
        spans = spread(us, length)
        if voices is not None and beat.voiceover.strip():
            f = work / f"scene_{i}.wav"
            write_wav(f, voices[i])
            k = int(a * RATE)
            sound[k:k + len(voices[i])] = voices[i]
            e = lipsync.loudness(f)
            try:
                spans = lipsync.align(e, us, lipsync.hissing(f))
            except ValueError:
                pass                              # audio too short for the text: keep even timing
            on = np.where((times >= a - 0.1) & (times < a + length + 0.15))[0]
            local = np.maximum(times[on] - a, 0)
            track[on] = lipsync.mouth_track(lipsync.mouth_keys(us, spans) + [(length + 0.08, "rest")], e, local)
        talk = [(a + p, a + q) for p, q in lipsync.phrases(spans)]
        parts += talk
        words = [(w, a + p, a + q) for w, p, q in word_times(beat.voiceover or beat.on_screen, spans, lang)]
        v = beat.visual.sanitized()
        scenes.append(dict(beat=beat, start=0.0 if i == 0 else a - GAP / 2, talk=talk, words=words, captions=chunks(words), place=v.place, time=v.time))
    for s, nxt in zip(scenes, scenes[1:]):
        s["end"] = nxt["start"]
    scenes[-1]["end"] = total
    return scenes, times, track, sound, parts, voices is not None


def pose_at(scene, index, t):
    """The scene's pose; long scenes switch to an open-hand gesture at a phrase break."""
    name = scene["beat"].visual.sanitized().pose
    if name == "idle" and index % 2:
        name = "explain"
    later = [a for a, _ in scene["talk"][1:] if a - scene["start"] > 1.8]
    if name in ("idle", "thinking", "pointing", "explain") and later and t > later[0] - 0.1:
        return ("idle" if name == "explain" else "explain"), later[0] - 0.1
    return name, scene["start"]


def close_ups(things, photos, first=2.4, apart=6.0, longest=2.1):
    """Which things fill the whole picture for a moment, as (start, end, moment). Never at the very start, not too often, and each thing once."""
    out = []
    for moments, photo in zip(things, photos):
        done = False
        for m in moments:
            length = min(m.end - m.start, longest)
            if m.strong and m.label and not photo and not done and m.name not in [c[2].name for c in out] and length >= 1.4 and m.start >= (out[-1][1] + apart if out else first) and thing(m.name) is not None:
                out.append((m.start, m.start + length, m))
                done = True
    return out


@lru_cache(maxsize=16)
def round_frame(accent, size):
    """A round frame, and the round shape of the picture in it."""
    q = 4
    out = Image.new("RGBA", ((size + 60) * q,) * 2, (18, 22, 48, 0))
    d = ImageDraw.Draw(out)
    c = (size + 60) * q // 2
    d.ellipse([c - size * q // 2 - 8 * q, c - size * q // 2 + 2 * q, c + size * q // 2 + 8 * q, c + size * q // 2 + 18 * q], fill=(18, 22, 48, 100))
    out = out.filter(ImageFilter.GaussianBlur(7 * q))
    ImageDraw.Draw(out).ellipse([c - size * q // 2 - 8 * q, c - size * q // 2 - 8 * q, c + size * q // 2 + 8 * q, c + size * q // 2 + 8 * q], fill=(*accent, 255))
    mask = Image.new("L", (size * q,) * 2, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * q - 1, size * q - 1], fill=255)
    return out.resize((size + 60,) * 2, Image.LANCZOS), mask.resize((size, size), Image.LANCZOS)


@lru_cache(maxsize=64)
def tag(text, size=38):
    """The name of a thing, as it was said."""
    f, h = font(size), round(size * 1.7)
    text = text[:1].upper() + text[1:]
    w = int(f.getlength(text)) + round(size * 1.4)
    im = Image.new("RGBA", (w * 2, h * 2), (*NAVY, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], h, fill=(*NAVY, 255))
    im = im.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((w // 2, h // 2 - 1), text, font=f, fill=WHITE, anchor="mm")
    return im


# ------------------------------------------------------------------ people in the story

INSET = (150, 590, 214)                 # the round window with the presenter: middle and width
MARKS = {1: ((430, 1),), 2: ((285, 1), (850, -1)), 3: ((215, 1), (570, 1), (885, -1))}     # where people stand, and which way they look


WIDE = {"walk": 430, "cheer": 430, "exercise": 430, "squat": 400, "stretch": 430, "jog": 430, "jump": 430, "breathe": 430, "plank": 430}      # actions that need room, and where


def marks(acts):
    """(pixels per metre, floor, where each stands). One person is seen from closer than three."""
    first, n = acts[0].action, len(acts)
    if first == "sleep":
        return 545, 1660, ((560, 1),)
    if n == 1:
        wide = first in ("type", "write", "sit", "work")
        return (680, 1840, ((345, 1),)) if wide else (730, 1890, ((370 if first != "tired" else 320, 1),)) if first not in WIDE else (630, 1790, ((WIDE[first], 1),))
    px, floor, spots = (590, 1800, MARKS[2]) if n == 2 else (520, 1760, MARKS[3])
    if all(a.action == "walk" for a in acts):                           # side by side, all going the same way
        spots = tuple((x, 1) for x, _ in spots)
    return px, floor, spots


def film(brief: Brief, scenes, times, track, sound, parts, has_voice, image=None):
    """Everything that happens in the video. Returns a function that draws any one frame, so frames can be made side by side."""
    accent = tuple(int(brief.accent[i:i + 2], 16) for i in (1, 3, 5))
    blinks = lipsync.blink_times(parts or [(0.0, times[-1])], times[-1])
    photo = photo_card(image) if image else None
    level = np.convolve(np.interp(times, np.arange(len(sound) // 800) / 30, np.abs(sound[: len(sound) // 800 * 800].reshape(-1, 800)).mean(1)),
                        np.ones(5) / 5, "same")
    level = level / max(level.max(), 1e-6)
    # What happens when: the scene, the pose, and where the character stands
    ends = [s["end"] for s in scenes]
    at = [min(int(np.searchsorted(ends, t, "right")), len(scenes) - 1) for t in times]
    poses = [pose_at(scenes[k], k, t)[0] for k, t in zip(at, times)]
    photos = [photo is not None and (0 < k < len(scenes) - 1 or len(scenes) < 3) for k in range(len(scenes))]
    things = []
    for k, s in enumerate(scenes):
        seen = frozenset(m.name for before in things for m in before)
        found = [] if photos[k] else world.moments(s["words"], s["end"], s["beat"].visual.sanitized().prop, s["start"], seen=seen)
        things.append([m for m in found if thing(m.name) is not None])
    # Scenes that people act out. Everybody keeps their looks from scene to scene.
    roles = {r.name.lower(): (n, r) for n, r in enumerate(brief.cast)} if actors.ready() else {}

    told = world.dyes(" . ".join(b.voiceover for b in brief.beats))
    here_told = [world.dyes(s["beat"].voiceover) for s in scenes]
    scarved = [world.scarf_worn(s["beat"].voiceover) for s in scenes]
    dyed = lambda i, name: here_told[i].get(name) or told.get(name, "")            # the colour of a thing, as this scene or the story says

    @lru_cache(maxsize=64)
    def dressed(name, wears, colour):
        n, r = roles[name]
        return actors.Actor(r.look, wears or r.outfit, colour or r.colour, n)
    known = lambda acts_: [a for a in acts_ if a.who.lower() in roles]
    acting = []                                                     # for each scene: [(from this time on, who does what)]
    for k, s in enumerate(scenes):
        v = s["beat"].visual
        turns = [(s["start"], known(v.actors))] if not photos[k] and known(v.actors) else []
        if turns and known(v.then) and (cut := world.turning_point([w[0] for w in s["words"]])):
            turns.append((s["words"][cut][1] - 0.12, known(v.then)))
        acting.append(turns)
        held = [a.holds for _, q in turns for a in q]               # what is in somebody's hands needs no second picture
        things[k] = [m for m in things[k] if m.name not in held]
    closer = close_ups(things, [p or bool(a) for p, a in zip(photos, acting)])
    # Room is made from the first thing in a scene to the last, so the character does not go back and forth
    aside = [photos[k] or bool(things[k]) and things[k][0].start - 0.25 <= t < things[k][-1].end for k, t in zip(at, times)]
    stand = smooth([PLACE.get(scenes[k]["beat"].visual.pose, DEFAULT_PLACE)[0] if a else 540 for a, k in zip(aside, at)], 0.45)
    shots = world.shots(scenes, brief.presenter)
    scenery = Scenery(shots, times, smooth, np.asarray(backdrop(brief)))
    big = hook.title(scenes[0]["beat"].on_screen, accent, font, wrap)
    big_end = min(hook.HOLD, scenes[0]["end"] - 0.1)
    acts = perform(times, poses, level, parts if has_voice else [], track, blinks)
    who = character(brief.presenter, brief.outfit)
    cards = [headline(s["beat"].on_screen, accent) for s in scenes]
    window = bubble(accent)

    @lru_cache(maxsize=64)
    def line(scene, group, word):
        return caption(scenes[scene]["captions"][group], word, accent)

    def story(i, turn, k):
        """The people of scene i, acting in the place where it happens, with the presenter in a small round window."""
        began, here = acting[i][turn]
        t, since = times[k], times[k] - began
        px, floor, spots = marks(here)
        near = 1 + 0.05 * ease((t - scenes[i]["start"]) / max(scenes[i]["end"] - scenes[i]["start"], 1))      # the camera moves in slowly
        close = px / 590 * near
        frame = np.ascontiguousarray(scenery.around(k, max(close, 1.0), min(max(0.35 + (close - 1) * 0.9, 0.35), 0.75)))
        turned = {}
        for a, (x, way) in zip(here, spots):
            base = np.array([[way * px * near, 0, 540 + (x - 540) * near], [0, -px * near, 900 + (floor - 900) * near], [0, 0, 1.0]])
            turned[a.who] = base
            if a.action not in ("sleep", "type", "work"):
                shift = actors.pose(a.action, t, since).x
                actors.shadow(frame, base[0, 2] + shift * base[0, 0], base[1, 2] + 6, px * 0.62)
        loud = level[k] > 0.06 or not has_voice
        for a in sorted(here, key=lambda a: -here.index(a)):                       # the first person is in front
            coat = (a.wears or roles[a.who.lower()][1].outfit) == "coat"
            scarf = (dyed(i, "scarf") or "red") if a is here[0] and scarved[i] and not coat else ""
            held = "" if scarf and a.holds == "scarf" else a.holds
            dressed(a.who.lower(), a.wears, coat and told.get("scarf") or a.colour).draw(
                frame, turned[a.who], a.action, a.feeling, t, since, a.action in ("talk", "greet") and loud, thing(held, dyed(i, held)) if held else None, scarf)
        im = scenery.drift(Image.fromarray(scenery.grade(frame, k)), k)
        teller(im, k)
        return im

    ring = round_frame(accent, INSET[2])

    def teller(im, k):
        """The presenter tells the story from a small round window."""
        n = 640
        small = Image.new("RGB", (n, n), tuple(int(c) for c in light(brief.background)))
        who.draw(small, n // 2, 18, {**acts[k], "gesture": "hub", "reach": 0.0})
        small = small.resize((INSET[2], INSET[2]), Image.BILINEAR, reducing_gap=2.0)
        im.paste(ring[0], (INSET[0] - ring[0].width // 2, INSET[1] - ring[0].height // 2), ring[0])
        im.paste(small, (INSET[0] - INSET[2] // 2, INSET[1] - INSET[2] // 2), ring[1])

    def base(k):
        """The moving picture under the words. One shot melts into the next."""
        i = at[k]
        turn = max([n for n, (a, _) in enumerate(acting[i]) if times[k] >= a] or [0])
        shown = lambda j, n: story(j, n, k) if acting[j] else stage(k)
        frame, since = shown(i, turn), times[k] - (acting[i][turn][0] if turn else scenes[i]["start"])
        if since < 0.24 and (turn or i and (acting[i] or acting[i - 1])):
            return Image.blend(shown(i, turn - 1) if turn else shown(i - 1, len(acting[i - 1]) - 1), frame, ease((since + 0.03) / 0.27))
        return frame

    def stage(k):
        """The place with the character in it."""
        t = times[k]
        dy = 4 * math.sin(t * 2.1)                         # breathing
        if poses[k] == "celebrate":
            since = t - scenes[at[k]]["start"]
            dy -= 42 * abs(math.sin(math.pi * since / 0.52)) * math.exp(-since / 1.5)
        x, y = round(stand[k]), TOP + round(dy)
        frame = Image.fromarray(scenery.behind(k))
        frame.paste((14, 18, 44), (round(x - who.center * SIZE) - 160 + 26, y - 160 + 24), who.shade)
        who.draw(frame, x, y, acts[k])
        return scenery.drift(Image.fromarray(scenery.grade(scenery.zoom(np.asarray(frame), k), k)), k)

    def beside(frame, k, m, spot):
        """A thing in its round window next to the character."""
        t = times[k]
        shown = max([m.start] + [b for _, b, c in closer if c is m and b <= t])                # again after its close-up
        grow = pop(t - shown) * (1 - ease((t - m.end + 0.16) / 0.16))
        if grow <= 0.05:
            return
        y = spot[1] + 7 * math.sin(t * 2.3)
        b = window if grow == 1 else window.resize([max(1, round(q * grow)) for q in window.size], Image.BILINEAR)
        if acting[at[k]]:
            grow, b = grow * 0.8, b.resize((max(1, round(b.width * 0.8)),) * 2, Image.BILINEAR)
        frame.paste(b, (round(spot[0] - b.width / 2), round(y - b.height / 2)), b)
        scenery.place_thing(frame, m.name, spot[0], y, THING * grow, 3 * math.sin(t * 1.7), dyed(at[k], m.name))
        if m.label and grow > (0.76 if acting[at[k]] else 0.95):
            q = tag(m.label)
            frame.paste(q, (min(spot[0], W - 24 - q.width // 2) - q.width // 2, spot[1] + (148 if acting[at[k]] else 186)), q)

    def picture(k):
        t, i = times[k], at[k]
        s, since = scenes[i], t - scenes[i]["start"]
        spot = PLACE.get(s["beat"].visual.pose, DEFAULT_PLACE)[1]
        full = next((m for a, b, m in closer if a <= t < b), None)
        if full:
            frame = scenery.close_up(k, full, accent, dyed(i, full.name))
            q = tag(full.label, 62)
            frame.paste(q, ((W - q.width) // 2, 1350), q)
        else:
            frame = base(k)
            if acting[i]:
                spot = (560, 620) if len(acting[i][0][1]) > 1 else (880, 640)
            m, grow = next((m for m in things[i] if m.start <= t < m.end), None), pop(since - 0.18)
            if m:
                beside(frame, k, m, spot)
            elif photos[i] and grow > 0.05:
                im = photo if grow == 1 else photo.resize([max(1, round(q * grow)) for q in photo.size], Image.BILINEAR)
                frame.paste(im, (spot[0] - im.width // 2, round(spot[1] - im.height / 2 + 9 * math.sin(t * 2.6))), im)
        if t < 0.8:                                                # the video opens close up
            z = hook.punch(t)
            m = np.array([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]])
            frame = Image.fromarray(cv2.warpAffine(np.asarray(frame), m, (W, H), flags=cv2.INTER_LINEAR))
        if t < big_end:
            hook.lay_title(frame, big, t, big_end)
        else:
            c, slide = cards[i], 1 - pop((since if i else t - big_end) - 0.02, 0.30)
            frame.paste(c, ((W - c.width) // 2, 135 + max(0, (300 - c.height) // 2) - round(420 * max(slide, 0))), c)
        # Captions: the group being spoken, kept until the next one starts
        started = [q for q, g in enumerate(s["captions"]) if t >= g[0][1] - 0.08]
        if started and t < s["captions"][started[-1]][-1][2] + 0.5:
            words = s["captions"][started[-1]]
            c = line(i, started[-1], max([q for q, w in enumerate(words) if t >= w[1] - 0.04] or [0]))
            frame.paste(c, (0, 1530), c)
        hook.progress(frame, (t + 1 / FPS) / times[-1] if times[-1] else 1, accent)
        return frame
    picture.heard = hook.listen(scenes, acting, things, closer, shots, float(times[-1]) + 1 / FPS)
    return picture


def render(brief: Brief, lang: str, work: Path, out: Path, target_seconds: int, image, use_voice: bool, make_voice) -> bool:
    """Write the MP4. Returns whether it has a voice."""
    scenes, times, track, sound, parts, has_voice = plan(brief, lang, work, target_seconds, use_voice, make_voice)
    picture = film(brief, scenes, times, track, sound, parts, has_voice, image)
    mix(sound, RATE, *picture.heard, brief.presenter, work, work / "sound.wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", str(work / "sound.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
         "-metadata", "comment=scenes " + " ".join(f"{s['end']:.2f}" for s in scenes), str(out)],       # review.moments reads it
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    pool, ahead, drawn = ThreadPoolExecutor(4), deque(), 0
    try:
        for k in range(len(times)):
            while drawn < min(k + 12, len(times)):         # keep a few frames ahead, drawn side by side
                ahead.append(pool.submit(lambda n: picture(n).tobytes(), drawn))
                drawn += 1
            ff.stdin.write(ahead.popleft().result())
    except BrokenPipeError:
        pass
    finally:
        pool.shutdown(cancel_futures=True)
        ff.stdin.close()
        err = ff.stderr.read().decode()
        if ff.wait() != 0:
            raise RuntimeError(f"ffmpeg failed: {err[-500:]}")
    return has_voice
