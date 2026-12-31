"""A character presents: builds a talking video from its picture library, without Blender or a GPU.

Each library (assets/character/<id>_sprites) holds one character in layers: tail, body with in-between frames
for every arm gesture, head, and patches for the mouth, eyes, and brows. For every frame this module
blends the mouth pictures nearest to the sound being spoken, moves face, head, and arms gradually from
one emotion to the next, and adds the scene's prop, a headline, and word-by-word captions.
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
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "model_lab"))  # lip-sync lives with the model tools
from modellab import lipsync  # noqa: E402

from .cast import CAST  # noqa: E402
from .schemas import Brief  # noqa: E402

cv2.setNumThreads(1)          # frames are drawn side by side instead

LIBRARY = ROOT / "assets" / "character"
W, H, FPS, RATE = 1080, 1920, 30, 24000
TOP = 398                       # where the top of a pose picture sits on the frame
LEAD, GAP, TAIL = 0.25, 0.40, 0.80   # silence before, between, and after the scenes (seconds)
NAVY, WHITE = (28, 34, 71), (255, 255, 255)
# Where the character stands (x of its centre) and where the prop goes (centre x, y), with a prop on screen
PLACE = {"pointing": (330, (905, 1000)), "celebrate": (425, (915, 640))}
DEFAULT_PLACE = (395, (895, 720))
PROP_SIZE = 330
PAD = 70                        # empty border around moving parts, so turning them never cuts them off
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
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
        """A body picture, with a soft shadow under the chin."""
        im, box = self._load(f"a_{name}"), self.boxes[name]
        if not name.endswith("_hand"):
            a = np.asarray(im, np.float32).copy()
            y, x = np.mgrid[box[1]:box[1] + im.height, box[0]:box[0] + im.width]
            d = ((x - self.neck[0]) / 170) ** 2 + ((y - self.neck[1] - 50) / 62) ** 2
            a[..., :3] *= (1 - 0.42 * np.exp(-d))[..., None]
            im = Image.fromarray(a.astype(np.uint8), "RGBA")
        return im, (box[0], box[1])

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
    def _turn(im, pivot, degrees, move=(0.0, 0.0), how=cv2.INTER_CUBIC):
        """Rotate about a point and shift, by fractions of a pixel, so slow movement stays smooth."""
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        qx, qy = pivot[0] + move[0], pivot[1] + move[1]
        m = np.array([[c, -s, qx - c * pivot[0] + s * pivot[1]], [s, c, qy - s * pivot[0] - c * pivot[1]]])
        out = cv2.warpAffine(im, m, (im.shape[1], im.shape[0]), flags=how)
        return np.minimum(out, out[..., 3:])                    # sharpening must not make a colour stronger than its opacity

    @staticmethod
    def _lay(frame, im, x, y):
        """Lay a turned picture over the frame."""
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + im.shape[1], frame.width), min(y + im.shape[0], frame.height)
        im = im[y0 - y:y1 - y, x0 - x:x1 - x]
        under = np.asarray(frame.crop((x0, y0, x1, y1)), np.uint16)
        out = im[..., :3] + (under * (255 - im[..., 3:].astype(np.uint16)) + 127) // 255
        frame.paste(Image.fromarray(np.minimum(out, 255).astype(np.uint8)), (x0, y0))

    def draw(self, frame, cx, y, p):
        """p: one moment of a performance (see perform)."""
        x = cx - self.center
        tx, ty = self.tail_box
        tail = self._turn(self.tail, (self.tail_at[0] - tx, self.tail_at[1] - ty), p["wag"], how=cv2.INTER_LINEAR)
        self._lay(frame, tail, x + tx, y + ty)
        step = round(p["reach"] * self.steps)
        name = "hub" if step == 0 else f"{p['gesture']}_{step}"
        body, (bx, by) = self.arms(name)
        frame.paste(body, (x + bx, y + by), body)
        head = self.head.copy()
        for (area, mask), new in ((self.eyes, self.eye_picture(p["face"], p["amount"], p["blink"])), (self.mouth, self.mouth_picture(p["mouth"], p["mood"]))):
            head[area] = (head[area] * (1 - mask) + new * mask).round()
        hx, hy = self.head_box[0] - PAD, self.head_box[1] - PAD
        head = self._turn(self._pad(head), (self.neck[0] - hx, self.neck[1] - hy), p["tilt"], p["nod"])
        self._lay(frame, head, x + hx, y + hy)
        if step and p["gesture"] in self.front:
            hand, (bx, by) = self.arms(name + "_hand")
            frame.paste(hand, (x + bx, y + by), hand)


@lru_cache(maxsize=3)
def character(name: str = "fox", outfit: str = "") -> Presenter:
    return Presenter(name, outfit)


@lru_cache(maxsize=None)
def prop_picture(name: str):
    f = LIBRARY / "props" / f"prop_{name}.webp"
    return Image.open(f).convert("RGBA") if f.exists() else None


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
        scenes.append(dict(beat=beat, start=0.0 if i == 0 else a - GAP / 2, talk=talk, captions=chunks(words)))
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


def render(brief: Brief, lang: str, work: Path, out: Path, target_seconds: int, image, use_voice: bool, make_voice) -> bool:
    """Write the MP4. Returns whether it has a voice."""
    scenes, times, track, sound, parts, has_voice = plan(brief, lang, work, target_seconds, use_voice, make_voice)
    accent = tuple(int(brief.accent[i:i + 2], 16) for i in (1, 3, 5))
    back = backdrop(brief)
    blinks = lipsync.blink_times(parts or [(0.0, times[-1])], times[-1])
    photo = photo_card(image) if image else None
    write_wav(work / "sound.wav", sound)
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", str(work / "sound.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out)],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    level = np.convolve(np.interp(times, np.arange(len(sound) // 800) / 30, np.abs(sound[: len(sound) // 800 * 800].reshape(-1, 800)).mean(1)),
                        np.ones(5) / 5, "same")
    level = level / max(level.max(), 1e-6)
    # What happens when: the scene, the pose, and where the character stands
    ends = [s["end"] for s in scenes]
    at = [min(int(np.searchsorted(ends, t, "right")), len(scenes) - 1) for t in times]
    poses = [pose_at(scenes[k], k, t)[0] for k, t in zip(at, times)]
    items = []
    for k, s in enumerate(scenes):
        show_photo = photo is not None and (0 < k < len(scenes) - 1 or len(scenes) < 3)
        items.append((photo if show_photo else prop_picture(s["beat"].visual.sanitized().prop), show_photo))
    stand = [PLACE.get(scenes[k]["beat"].visual.pose, DEFAULT_PLACE)[0] if items[k][0] else 400 if poses[n] == "pointing" else 540 for n, k in enumerate(at)]
    stand = smooth(stand, 0.45)
    acts = perform(times, poses, level, parts if has_voice else [], track, blinks)
    who = character(brief.presenter, brief.outfit)
    began = [scenes[q]["start"] for q in at]

    def stage(k):
        """The background with the character on it."""
        t, frame = times[k], back.copy()
        dy = 4 * math.sin(t * 2.1)                         # breathing
        if poses[k] == "celebrate":
            since = t - began[k]
            dy -= 42 * abs(math.sin(math.pi * since / 0.52)) * math.exp(-since / 1.5)
        who.draw(frame, round(stand[k]), TOP + round(dy), acts[k])
        return frame
    pool, ahead, drawn = ThreadPoolExecutor(4), deque(), 0
    i, cards, lines = 0, {}, {}
    try:
        for k, t in enumerate(times):
            while i + 1 < len(scenes) and t >= scenes[i]["end"]:
                i += 1
                lines = {}
            s = scenes[i]
            since = t - s["start"]
            item, show_photo = items[i]
            spot = PLACE.get(s["beat"].visual.pose, DEFAULT_PLACE)[1]
            while drawn < min(k + 12, len(times)):         # keep a few frames ahead, drawn side by side
                ahead.append(pool.submit(stage, drawn))
                drawn += 1
            frame = ahead.popleft().result()
            grow = pop(since - 0.18)
            if item and grow > 0.05:
                base = 414 if show_photo else PROP_SIZE
                im = item if show_photo and grow == 1 else item.resize([max(1, round(q * grow * base / max(item.size))) for q in item.size], Image.BILINEAR)
                frame.paste(im, (spot[0] - im.width // 2 - (20 if show_photo else 0), round(spot[1] - im.height / 2 + 9 * math.sin(t * 2.6))), im)
            if i not in cards:
                cards[i] = headline(s["beat"].on_screen, accent)
            c = cards[i]
            slide = 1 - pop(since - 0.02, 0.30)
            frame.paste(c, ((W - c.width) // 2, 135 + max(0, (300 - c.height) // 2) - round(420 * max(slide, 0))), c)
            # Captions: the group being spoken, kept until the next one starts
            started = [q for q, g in enumerate(s["captions"]) if t >= g[0][1] - 0.08]
            if started and t < s["captions"][started[-1]][-1][2] + 0.5:
                g = s["captions"][started[-1]]
                word = max([q for q, w in enumerate(g) if t >= w[1] - 0.04] or [0])
                key = (started[-1], word)
                if key not in lines:
                    lines[key] = caption(g, word, accent)
                frame.paste(lines[key], (0, 1530), lines[key])
            ff.stdin.write(frame.tobytes())
    except BrokenPipeError:
        pass
    finally:
        pool.shutdown(cancel_futures=True)
        ff.stdin.close()
        err = ff.stderr.read().decode()
        if ff.wait() != 0:
            raise RuntimeError(f"ffmpeg failed: {err[-500:]}")
    return has_voice
