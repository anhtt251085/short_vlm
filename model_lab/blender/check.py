"""Look at a finished or half-finished episode with numbers and contact sheets.

  python check.py sheet out/frames sheet.png --cols 8 --every 6 [--first 120 --last 200]     # many pictures on one, to look for faults
  python check.py jumps ep16 --voices DIR --frames out/frames --fps 12                       # sudden changes that are not cuts, and stand-stills
  python check.py sound video.mp4                                                            # loudness, and what a listener hears (the voices' Python)
"""

import argparse
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def sheet(a):
    files = sorted(a.frames.glob("*.png"))[a.first:a.last][::a.every]
    h = a.width * 16 // 9
    im = Image.new("RGB", (a.cols * (a.width + 3), -(-len(files) // a.cols) * (h + 3)))
    d = ImageDraw.Draw(im)
    for i, f in enumerate(files):
        x, y = i % a.cols * (a.width + 3), i // a.cols * (h + 3)
        im.paste(Image.open(f).convert("RGB").resize((a.width, h), Image.LANCZOS), (x, y)); d.text((x + 4, y + 3), f.stem, fill="white", stroke_width=2, stroke_fill="black")
    im.save(a.out); print(len(files), "pictures on", a.out)


def jumps(a):
    import show
    cuts = show.Show(a.episode, a.voices, draw=False).cuts
    small = [np.asarray(Image.open(f).convert("L").resize((90, 160)), float) for f in sorted(a.frames.glob("*.png"))]
    d = np.array([0.0, *[np.abs(y - x).mean() for x, y in zip(small, small[1:])]])
    t = np.arange(len(d)) / a.fps
    inside = np.array([all(abs(x - c) > 1.5 / a.fps for c in cuts) for x in t])
    print(f"{len(d)} pictures, usual change {np.median(d):.2f}")
    print("largest changes outside the cuts (time, change):", [(float(round(t[i], 2)), float(round(d[i], 1))) for i in np.argsort(-d * inside)[:10]])
    still = [float(round(t[i], 2)) for i in range(1, len(d)) if d[i] < .05]
    print("pictures that do not move:", still or "none")


def sound(a):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(a.video), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    end = log[log.rindex("Summary:"):]
    print("loudness", re.search(r"I:\s+(\S+ LUFS)", end)[1], "(wanted: about -14), peak", re.search(r"Peak:\s+(\S+ dBFS)", end)[1], "(wanted: under -0.5)")
    print(re.search(r"Duration: (\S+),", log)[1], *re.findall(r"Video: (\w+).*?(\d{3,4}x\d{3,4})", log)[:1])
    import voices
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(a.video), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    print("heard:", voices.heard(np.frombuffer(raw, np.float32).copy(), 16000))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    q = s.add_parser("sheet"); q.set_defaults(go=sheet); q.add_argument("frames", type=Path); q.add_argument("out", type=Path)
    for n, v in dict(cols=8, width=180, every=1, first=0, last=None).items():
        q.add_argument(f"--{n}", type=int, default=v)
    q = s.add_parser("jumps"); q.set_defaults(go=jumps); q.add_argument("episode"); q.add_argument("--voices", type=Path, required=True); q.add_argument("--frames", type=Path, required=True); q.add_argument("--fps", type=int, default=12)
    q = s.add_parser("sound"); q.set_defaults(go=sound); q.add_argument("video", type=Path)
    a = p.parse_args(); a.go(a)


if __name__ == "__main__":
    main()
