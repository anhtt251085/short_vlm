"""The Fox presents: builds a talking video from the picture library, without Blender or a GPU.

The library (assets/character/fox_sprites) holds one picture per pose plus small mouth and eye
patches. For every frame this module picks the mouth that fits the sound being spoken, adds blinks,
gentle movement, the scene's prop, a headline, and word-by-word captions.
"""

from __future__ import annotations

import colorsys
import json
import math
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "model_lab"))  # lip-sync lives with the model tools
from modellab import lipsync  # noqa: E402

from .schemas import Brief  # noqa: E402

SPRITES = ROOT / "assets" / "character" / "fox_sprites"
W, H, FPS, RATE = 1080, 1920, 24, 24000
TOP = 210                       # where the top of a pose picture sits on the frame
LEAD, GAP, TAIL = 0.25, 0.40, 0.80   # silence before, between, and after the scenes (seconds)
NAVY, WHITE = (28, 34, 71), (255, 255, 255)
# Where the Fox stands (x of its centre) and where the prop goes (centre x, y), with a prop on screen
PLACE = {"pointing": (330, (890, 800)), "celebrate": (400, (905, 1120))}
DEFAULT_PLACE = (395, (895, 720))
PROP_SIZE = 330
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]


def available() -> bool:
    return (SPRITES / "idle.json").exists()


@lru_cache(maxsize=None)
def font(size: int):
    for p in FONTS:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


# ------------------------------------------------------------------ picture library

class Pose:
    def __init__(self, name: str):
        m = json.loads((SPRITES / f"{name}.json").read_text())
        self.base = Image.open(SPRITES / f"{name}.webp").convert("RGBA")
        self.center = m["center_x"]
        self.names = list(m["mouths"])
        self.vectors = np.array([m["mouths"][k] for k in self.names])
        self.mouth_box, self.eye_box = m["mouth"], m["eyes"]
        self.mouths = {k: self._patch(f"{name}_mouth_{k}", self.mouth_box) for k in self.names}
        self.eyes = {k: self._patch(f"{name}_eyes_{k}", self.eye_box) for k in ("half", "shut")} if self.eye_box else {}

    @staticmethod
    def _patch(name, box, soft=12):
        im = Image.open(SPRITES / f"{name}.webp").convert("RGBA")
        # Fade the patch out at its edges so no seam shows
        x = np.minimum(np.arange(im.width), np.arange(im.width)[::-1])
        y = np.minimum(np.arange(im.height), np.arange(im.height)[::-1])
        edge = np.clip(np.minimum(x[None], y[:, None]) / soft, 0, 1)
        a = np.asarray(im.getchannel("A")) * edge
        return im.convert("RGB"), Image.fromarray(a.astype(np.uint8)), tuple(box[:2])

    def nearest_mouth(self, v) -> str:
        d = (self.vectors - v) * np.array([1.0, 2.5, 1.2, 0.3, 0.05, 0.5])
        return self.names[int(np.argmin((d ** 2).sum(1)))]

    def draw(self, frame, cx, y, mouth, eyes=None):
        x = cx - self.center
        frame.paste(self.base, (x, y), self.base)
        for im, mask, (px, py) in [self.mouths[mouth]] + ([self.eyes[eyes]] if eyes and self.eyes else []):
            frame.paste(im, (x + px, y + py), mask)


@lru_cache(maxsize=None)
def pose(name: str) -> Pose:
    return Pose(name)


@lru_cache(maxsize=None)
def prop_picture(name: str):
    f = SPRITES / f"prop_{name}.webp"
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
    """White card with the scene's headline; text shrinks until it fits three lines."""
    size = 82
    while True:
        f = font(size)
        lines = wrap(text, f, W - 220)
        if (len(lines) <= 3 and max(f.getlength(x) for x in lines) <= W - 200) or size <= 40:
            break
        size -= 4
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
    i, cards, lines, current = 0, {}, {}, None
    try:
        for k, t in enumerate(times):
            while i + 1 < len(scenes) and t >= scenes[i]["end"]:
                i += 1
                lines = {}
            s = scenes[i]
            since = t - s["start"]
            name, posed = pose_at(s, i, t)
            p = pose(name)
            prop = s["beat"].visual.sanitized().prop
            show_photo = photo is not None and (0 < i < len(scenes) - 1 or len(scenes) < 3)
            item = photo if show_photo else prop_picture(prop)
            cx, spot = PLACE.get(s["beat"].visual.pose, DEFAULT_PLACE) if item else (540 if name != "pointing" else 400, None)
            frame = back.copy()
            # The Fox breathes, nods with the voice, and settles in when the pose changes
            dy = 7 * math.sin(t * 2.1) - 9 * level[k] + 34 * max(0.0, 1 - (t - posed) / 0.20) ** 2 * (t > 0.2)
            if name == "celebrate":
                dy -= 78 * abs(math.sin(math.pi * since / 0.52)) * math.exp(-since / 1.5)
            near = min((abs(t - b - 0.03) for b in blinks), default=9)
            eyes = "shut" if near < 0.045 else "half" if near < 0.095 else None
            p.draw(frame, cx, TOP + round(dy), p.nearest_mouth(track[k]), eyes)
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
                frame.paste(lines[key], (0, 1470), lines[key])
            ff.stdin.write(frame.tobytes())
    except BrokenPipeError:
        pass
    finally:
        ff.stdin.close()
        err = ff.stderr.read().decode()
        if ff.wait() != 0:
            raise RuntimeError(f"ffmpeg failed: {err[-500:]}")
    return has_voice
