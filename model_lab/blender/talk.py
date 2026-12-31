"""Make the Fox talk: a continuous mouth, blinking eyelids, and automatic lip-sync for any Vietnamese text.

  python talk.py sheet --blend out/fox.blend --out out           the 8 mouth shapes, to compare with the concept
  python talk.py clip  --blend out/fox.blend --out out --audio line.wav --text "Bạn đang muốn kinh doanh?"
                                                                 frames of the Fox saying the text

The mouth is the "open" head warped every frame: the lips, chin, and fur all move together,
so any shape between fully closed and wide open is possible.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import fox_model as fm  # noqa: E402
import render_fox  # noqa: E402
from modellab.lipsync import (  # noqa: E402, F401
    KEYS, SHAPES, align, blink_times, hissing, loudness, mouth_keys, mouth_track, phrases, to_units, vec)

LINE = "Bạn đang muốn kinh doanh? Hãy bắt đầu từ một vấn đề có thật."

class Face:
    """Drives the mouth, expression, and eyelids of a loaded Fox."""

    def mouth(self, m):
        fm.set_mouth(m)

    def expression(self, name, k=1.0, blink=0.0):
        fm.set_expression(name, k, blink)

    def blink(self, b):
        """b: 0 eyes open, 1 closed."""
        fm.set_expression("neutral", 1.0, b)


# ------------------------------------------------------------------ performance

def mix(a, b, k):
    return tuple(np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k)


def gesture(t, parts):
    """0 hand down, 1 hand up. Every second phrase gets an open-palm gesture."""
    return max([float(fm.smoothstep(a - 0.30, a + 0.15, t) * (1 - fm.smoothstep(b + 0.10, b + 0.60, t))) for a, b in parts[1::2]] or [0.0])


def body(arm, t, g):
    """Small head moves, with the hand raised by g (0..1)."""
    rest = {s: fm.POSES["idle"][s] for s in "LR"}
    up = {s: fm.POSES["explain"][s] for s in "LR"}
    arms = {}
    for side in "LR":
        arms[side] = {k: mix(rest[side][k], up[side][k], g) for k in ("wrist", "pole", "fingers", "palm")}
        arms[side]["paw"] = (up if g > 0.45 else rest)[side]["paw"]
    arms["L"]["wrist"] = tuple(np.array(arms["L"]["wrist"]) + np.array((0, 0, 0.03 * math.sin(t * 5) * g)))
    fm.POSES["_talk"] = dict(
        **arms, mouth="open", expr="curious" if g > 0.5 else "neutral",
        head=(2.0 * math.sin(t * 3.1) - 6 * g * (1 - g), 2.5 * math.sin(t * 1.7 + 0.5), 3.0 * math.sin(t * 1.3) + 2 * g))
    fm.apply_pose(arm, "_talk")


def setup(blend, size, samples):
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    fm.opened()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.cycles.samples = samples
    sc.render.use_persistent_data = True
    sc.cycles.denoising_quality = "FAST"
    sc.cycles.denoising_prefilter = "FAST"
    return sc, bpy.data.objects["Fox_rig"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["sheet", "clip"])
    p.add_argument("--blend", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--audio", help="16-bit WAV of the text being spoken")
    p.add_argument("--text", default=LINE)
    p.add_argument("--dialect", choices=["north", "south"], default="north", help="how the voice reads numbers")
    p.add_argument("--size", nargs=2, type=int, default=[540, 960])
    p.add_argument("--samples", type=int, default=12)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--only", nargs="+", type=int, help="render just these frames")
    p.add_argument("--part", nargs=2, type=int, default=[0, 1], help="render every Nth frame: index N")
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "sheet":
        sc, arm = setup(a.blend, (300, 300), a.samples)
        fm.apply_pose(arm, "idle")
        face = Face()
        render_fox.aim(sc.camera, 0, (0, 0, 6.15 + fm.LEG), 9.0)
        for i, name in enumerate(["rest", "slight", "A", "O", "U", "E", "FV", "MBP", "blink_half", "blink"]):
            face.mouth(vec(name if name in SHAPES else "rest"))
            face.blink({"blink_half": 0.5, "blink": 1.0}.get(name, 0.0))
            f = out / f"mouth_{i}_{name}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            render_fox.flatten(f, render_fox.BLUE)
        return
    e = loudness(a.audio)
    units = to_units(a.text, a.dialect)
    spans = align(e, units, hissing(a.audio))
    keys, parts = mouth_keys(units, spans), phrases(spans)
    n = math.ceil((parts[-1][1] + 0.6) * a.fps)
    times = np.arange(n) / a.fps
    track = mouth_track(keys, e, times)
    blinks = blink_times(parts, times[-1] - 0.2)
    sc, arm = setup(a.blend, a.size, a.samples)
    fm.apply_pose(arm, "idle")
    face = Face()
    frames = out / "frames"
    frames.mkdir(exist_ok=True)
    for i in a.only or range(a.part[0], n, a.part[1]):
        t = float(times[i])
        body(arm, t, gesture(t, parts))
        face.mouth(track[i])
        face.blink(max(float(np.interp(t, [b - .08, b, b + .03, b + .14], [0, 1, 1, 0])) for b in blinks))
        render_fox.aim(sc.camera, -4, (0.05, 0, 5.05 + fm.LEG), 18.5)
        f = frames / f"{i:04d}.png"
        sc.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        render_fox.flatten(f, render_fox.BLUE)
        print(f"frame {i + 1}/{n}", flush=True)


if __name__ == "__main__":
    main()
