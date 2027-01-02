"""Join a story's pictures, voices, sound and captions into a 1080 x 1920 video.

  python cut.py story_boss --voices DIR --frames out/frames --fps 12 --out boss.mp4
"""

import argparse
import importlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT)]
from app import sound  # noqa: E402
from stage import Speech  # noqa: E402

FONT = str(ROOT / "assets/fonts/BeVietnamPro_800ExtraBold.ttf")
INK, LIT = (18, 20, 34), (255, 214, 64)
WIDE = 940                                                                 # longer lines get smaller letters, so they stay off the edges


def fit(d, text, font, wide):
    """The same font, smaller if the text would be wider than `wide`."""
    w = d.textlength(text, font)
    return font if w <= wide else font.font_variant(size=int(font.size * wide / w))


def captions(speech, cuts=()):
    """[(start, end, [(word, start)])] - one short line at a time, shown until just before the next one, or until the picture changes."""
    out = []
    order = sorted(speech.at, key=speech.at.get)
    for k, nxt in zip(order, [*order[1:], None]):
        t, l = speech.at[k], speech.lines[k]
        words = []
        for a, _, _, w in l["words"]:
            if words and not any(c.isalnum() for c in w):
                words[-1][0] += w                                          # punctuation belongs to the word before it
            else:
                words.append([w, t + a])
        end = min([t + l["dur"] + .30, *[c for c in cuts if c > t + l["dur"] - .05]])
        out.append((t, min(end, speech.at[nxt] - .03) if nxt else end, words))
    return out


def row_cost(rows, width):
    """How bad a tip looks in these two rows: best after a sentence, then after a pause, never with a small word left hanging."""
    last = rows[0].split()[-1]
    return width + 5000 * (width > WIDE) + (0 if last[-1] in ".?!" else 250 if last[-1] in ",:;=" else 700 if last.lower() in ("a", "an", "the", "to", "of", "and", "or", "you", "is") else 400)


def draw(im, t, lines, tips, font, small, y=1510):
    d = ImageDraw.Draw(im)
    for a, b, words in lines:
        if a <= t < b:
            font = fit(d, " ".join(w for w, _ in words), font, WIDE)
            gap = d.textlength(" ", font)
            x = 540 - (sum(d.textlength(w, font) for w, _ in words) + gap * (len(words) - 1)) / 2
            now = max([i for i, (_, s) in enumerate(words) if s <= t + .04], default=0)
            for i, (w, _) in enumerate(words):
                d.text((x, y), w, font=font, anchor="lm", fill=LIT if i == now else "white", stroke_width=9, stroke_fill=INK)
                x += d.textlength(w, font) + gap
    for start, stop, text in tips:
        if not start <= t < stop:
            continue
        k = min(1, (t - start) / .25, (stop - t) / .15); k = 1 - (1 - k) ** 3
        rows = [text]
        if d.textlength(text, small) > WIDE:                               # two rows
            words = text.split()
            rows = min(([" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))), key=lambda q: row_cost(q, max(d.textlength(x, small) for x in q)))
        w = max(d.textlength(x, small) for x in rows) / 2 + 44
        y = 330 - 40 * (1 - k)
        layer = Image.new("RGBA", im.size); e = ImageDraw.Draw(layer)
        h = 56 + 32 * (len(rows) - 1)
        e.rounded_rectangle((540 - w, y - h, 540 + w, y + h), 56, fill=(255, 255, 255, int(245 * k)))
        for i, x in enumerate(rows):
            e.text((540, y - 2 + 64 * (i - (len(rows) - 1) / 2)), x, font=small, anchor="mm", fill=(*INK, int(255 * k)))
        im.paste(layer, (0, 0), layer)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("story"); a.add_argument("--voices", type=Path, required=True); a.add_argument("--frames", type=Path, required=True)
    a.add_argument("--fps", type=int, default=12); a.add_argument("--out", type=Path, required=True)
    a = a.parse_args()
    s = importlib.import_module(a.story)
    if hasattr(s, "script"):                                               # a short episode, see show.py
        import show
        s = show.timetable(a.story.removeprefix("story_"), a.voices)
    speech = getattr(s, "speech", None) or Speech(a.voices, s.LINES)
    shots = getattr(s, "SHOTS", [])
    lines, end = captions(speech, [speech.real(x[0]) for x in shots]) if getattr(s, "CAPTIONS", True) else [], speech.real(s.END)
    font, small = ImageFont.truetype(FONT, 74), ImageFont.truetype(FONT, 50)
    frames, fresh = sorted(a.frames.glob("*.png")), getattr(s, "FRESH", None)
    if len(frames) < int(end * a.fps):
        sys.exit(f"Only {len(frames)} of {int(end * a.fps)} pictures are ready.")
    r = speech.real                                                        # the story's own times are planned times
    cues, moods, silent = [(r(t), *k) for t, *k in s.CUES], [(r(t), e) for t, e in s.MOODS], [(r(x), r(y)) for x, y in s.SILENT]
    if getattr(s, "WATCH", False):
        cues += [(t, "tick") for x, y in silent for t in np.arange(x + 1, y - .9, 1.0)]                       # the watch, while time stands still
    places, tips = [(r(x), r(y), *z) for x, y, *z in s.PLACES], [(r(x), r(y) + (9 if y >= s.END else 0), text) for x, y, text in s.TIPS]
    # in a split screen the words stand on the lowest seam, off the faces
    split = [(r(x[0]), r(y), 1920 * (len(x) - 2) // (len(x) - 1)) for x, y in zip(shots, [*[q[0] for q in shots[1:]], s.END]) if len(x) > 2]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        sound.mix(*speech.voice(seconds=end), cues, moods, places, "fox", tmp, tmp / "mix.wav", silent=silent)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(a.fps), "-i", "-", "-i", str(tmp / "mix.wav"), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                              "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(end), str(a.out)], stdin=subprocess.PIPE)
        for i in range(int(end * a.fps)):
            im = Image.open(frames[i]).convert("RGB").resize((1080, 1920), Image.LANCZOS)
            if fresh:                                                      # stronger colour and light, for the opening and the ending
                im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(fresh[0])).enhance(fresh[1])
            draw(im, i / a.fps, lines, tips, font, small, next((z for x, y, z in split if x <= i / a.fps + 1e-6 < y), 1510))
            p.stdin.write(im.tobytes())
        p.stdin.close()
        if p.wait():
            sys.exit("ffmpeg could not write the video.")
    print(json.dumps({"video": str(a.out), "seconds": round(end, 2), "pictures": len(frames)}))


if __name__ == "__main__":
    main()
