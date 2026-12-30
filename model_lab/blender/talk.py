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

# The modelled open mouth that every other shape is warped from
W0, U0, LIFT0, GAP0 = 0.355, 5.725, 0.12, 0.235
gap = lambda t: np.sqrt(np.clip(1 - t * t, 0, 1)) ** 0.9


def warp(p, m):
    """Move points of the open head to mouth shape m."""
    op, w, lift, purse = m[:4]
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ss = fm.smoothstep
    front = ss(-0.40, -0.72, y) * ss(0.85, 0.42, np.abs(x))
    t = np.clip(x / W0, -1, 1)
    up0 = U0 + LIFT0 * t * t
    lo0 = up0 - GAP0 * gap(t)
    up = U0 + lift * t * t
    lo = up - op * GAP0 * gap(t)
    above, below = np.maximum(z - up0, 0), np.maximum(lo0 - z, 0)
    k = np.clip((up0 - z) / np.maximum(up0 - lo0, 1e-4), 0, 1)
    dz = (1 - k) * (up - up0) * ss(0.25, 0.0, above) + k * (lo - lo0) * ss(0.62, 0.0, below)
    near = ss(0.42, 0.10, np.abs(z - (up0 + lo0) / 2))
    out = p.copy()
    # Slide the lips sideways: full effect at the opening, fading out before the muzzle pads,
    # so a rounded mouth does not pinch the whole muzzle.
    ax, end = np.abs(x), 0.80
    slid = np.where(ax < W0, ax * w / W0, w + (ax - W0) * (end - w) / (end - W0))
    slid = np.where(ax > end, ax, slid)
    side = ss(0.17, 0.0, above) * ss(0.40, 0.05, below)
    out[:, 0] += np.sign(x) * (slid - ax) * front * side
    out[:, 1] -= 0.075 * purse * front * near * ss(0.40, 0.10, np.abs(x))
    out[:, 2] += dz * front
    return out


def get(o, attr="co"):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get(attr, a)
    return a.reshape(-1, 3)


class Face:
    """Drives the mouth and eyelids of a loaded Fox."""

    def __init__(self):
        D = bpy.data.objects
        self.head, self.fur, self.teeth, self.tongue = D["head_open"], D["fur_head_open"], D["teeth_open"], D["tongue_open"]
        self.line = D["mouth_closed"]
        self.p = {o.name: get(o) for o in (self.head, self.teeth, self.tongue)}
        pos = self.fur.data.attributes["position"].data
        a = np.empty(len(pos) * 3, np.float32)
        pos.foreach_get("vector", a)
        self.f = a.reshape(-1, 3)
        self.split = D["lip_split"]
        self.split0 = [tuple(q.co)[:3] for q in self.split.data.splines[0].points]
        for k in ("closed", "worried"):
            for n in ("head", "fur_head", "teeth", "tongue"):
                if f"{n}_{k}" in D:
                    fm.show(f"{n}_{k}", False)
        for o in (self.head, self.fur, self.teeth):
            fm.show(o.name, True)
        self.n = len(self.line.data.splines[0].points)
        # Where the lip surface is, for placing the closed-mouth line
        gx = np.linspace(-0.5, 0.5, 41)
        gz = np.linspace(5.5, 6.0, 26)
        closed = lambda q: fm.head_sdf(q, 0)
        self.gx, self.gz = gx, gz
        self.gy = np.array([[fm.sdf.front(closed, a, b) for b in gz] for a in gx])

    def surface(self, x, z):
        i = np.clip((x - self.gx[0]) / (self.gx[1] - self.gx[0]), 0, 39.999)
        j = np.clip((z - self.gz[0]) / (self.gz[1] - self.gz[0]), 0, 24.999)
        a, b = i.astype(int), j.astype(int)
        u, v = i - a, j - b
        g = self.gy
        return (1 - u) * (1 - v) * g[a, b] + u * (1 - v) * g[a + 1, b] + (1 - u) * v * g[a, b + 1] + u * v * g[a + 1, b + 1]

    @staticmethod
    def put(o, v):
        o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        o.data.update()

    def mouth(self, m):
        op, w, lift, purse, tongue, bite = m
        self.put(self.head, warp(self.p["head_open"], m))
        self.fur.data.attributes["position"].data.foreach_set("vector", warp(self.f, m).astype(np.float32).ravel())
        self.fur.data.update_tag()
        t = self.p["teeth_open"].copy()
        t[:, 0] *= min(1.0, w / W0 * 0.96)
        t[:, 1] += 0.05 * (1 - bite) * (op < 0.2)
        t[:, 2] += (lift - LIFT0) * (t[:, 0] / W0) ** 2 - 0.02 * bite
        self.put(self.teeth, t)
        fm.show("teeth_open", op > 0.03 and w > 0.26)
        g = self.p["tongue_open"].copy()
        g[:, 0] *= min(1.0, w / W0)
        g[:, 2] += GAP0 * (1 - op) * 0.95 + 0.05 * tongue
        self.put(self.tongue, g)
        fm.show("tongue_open", op > 0.40 and w > 0.20)
        for q, (x0, y0, z0) in zip(self.split.data.splines[0].points, self.split0):
            q.co = (x0, y0 - 0.08 * purse, z0, 1)
        # The drawn mouth line fades out as the lips part
        fade = float(np.clip(1 - op / 0.10, 0, 1))
        fm.show("mouth_closed", fade > 0.02)
        x = np.linspace(-w, w, self.n)
        z = U0 - 0.008 + lift * np.abs(x / w) ** 1.9
        y = self.surface(x, z) - 0.008 - 0.075 * purse * fm.smoothstep(0.40, 0.10, np.abs(x))
        end = np.clip(np.minimum(np.arange(self.n), self.n - 1 - np.arange(self.n)) / 5, 0.25, 1)
        for q, a, b, c, r in zip(self.line.data.splines[0].points, x, y, z, end):
            q.co, q.radius = (a, b, c, 1), 0.012 * float(r) * (0.4 + 0.6 * fade)

    def blink(self, b):
        """b: 0 eyes open, 1 closed."""
        u = np.linspace(-1.75, 1.75, 40)
        for tag, s in (("L", 1), ("R", -1)):
            c = fm.EYE * fm.V(s, 1, 1)
            lo = 0.84 + (-1.0 - 0.84) * b
            curve = -0.95 + 1.15 * b
            edge = np.minimum(lo + curve * (u / 1.75) ** 2, 1.55)
            v = []
            for k in np.linspace(0, 1, 16):
                el = edge + (1.6 - edge) * k
                v.append(c + (fm.EYE_R + 0.016) * np.c_[np.sin(u) * np.cos(el), -np.cos(u) * np.cos(el), np.sin(el)])
            self.put(bpy.data.objects[f"lid_open.{tag}"], np.concatenate(v))
            j = u[4:36]
            el = np.maximum(edge[4:36], -0.42 + 0.10 * j ** 2)
            r = fm.EYE_R + 0.026
            lash = c + r * np.c_[np.sin(j) * np.cos(el), -np.cos(j) * np.cos(el), np.sin(el)]
            for q, a in zip(bpy.data.objects[f"lash_open.{tag}"].data.splines[0].points, lash):
                q.co = (*map(float, a), 1)


# ------------------------------------------------------------------ performance

def mix(a, b, k):
    return tuple(np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k)


def gesture(t, parts):
    """0 hand down, 1 hand up. Every second phrase gets an open-palm gesture."""
    return max([float(fm.smoothstep(a - 0.30, a + 0.15, t) * (1 - fm.smoothstep(b + 0.10, b + 0.60, t))) for a, b in parts[1::2]] or [0.0])


def body(arm, t, g):
    """Small head moves, with the hand raised by g (0..1)."""
    rest = {s: fm.POSES["idle"][s] for s in "LR"}
    up = dict(wrist=(1.14, -1.30, 4.05), pole=(2.0, 0.4, 3.2), fingers=(0.34, -0.45, 0.65), palm=(-0.35, -0.85, 0.45))
    left = {k: mix(rest["L"][k], up[k], g) for k in ("wrist", "pole", "fingers", "palm")}
    left["wrist"] = tuple(np.array(left["wrist"]) + np.array((0, 0, 0.03 * math.sin(t * 5) * g)))
    left["paw"] = "open" if g > 0.45 else "relaxed"
    fm.POSES["_talk"] = dict(
        L=left, R=rest["R"], mouth="open",
        head=(2.0 * math.sin(t * 3.1) - 6 * g * (1 - g), 2.5 * math.sin(t * 1.7 + 0.5), 3.0 * math.sin(t * 1.3) + 2 * g))
    fm.apply_pose(arm, "_talk")


def setup(blend, size, samples):
    bpy.ops.wm.open_mainfile(filepath=str(blend))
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
        render_fox.aim(sc.camera, 0, (0, 0, 6.3), 9.0)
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
        render_fox.aim(sc.camera, -4, (0.05, 0, 5.05), 18.5)
        f = frames / f"{i:04d}.png"
        sc.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        render_fox.flatten(f, render_fox.BLUE)
        print(f"frame {i + 1}/{n}", flush=True)


if __name__ == "__main__":
    main()
