"""Make the Fox talk: a continuous mouth, blinking eyelids, and lip-sync for a Vietnamese line.

  python talk.py sheet --blend out/fox.blend --out out           the 8 mouth shapes, to compare with the concept
  python talk.py clip  --blend out/fox.blend --out out --audio line.wav   frames of the test line

The mouth is the "open" head warped every frame: the lips, chin, and fur all move together,
so any shape between fully closed and wide open is possible.
"""

import argparse
import math
import subprocess
import sys
import wave
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fox_model as fm  # noqa: E402
import render_fox  # noqa: E402

LINE = "Bạn đang muốn kinh doanh? Hãy bắt đầu từ một vấn đề có thật."

# Mouth shapes: open (0..1.2), w (half width), lift (how far the corners rise), purse (lips forward), tongue, bite
SHAPES = {
    "rest":   dict(open=0.0, w=0.46, lift=0.20, purse=0.0, tongue=0.0, bite=0.0),
    "MBP":    dict(open=0.0, w=0.40, lift=0.11, purse=0.2, tongue=0.0, bite=0.0),
    "slight": dict(open=0.34, w=0.36, lift=0.12, purse=0.0, tongue=0.0, bite=0.0),
    "A":      dict(open=1.15, w=0.35, lift=0.11, purse=0.0, tongue=0.2, bite=0.0),
    "O":      dict(open=0.95, w=0.235, lift=-0.045, purse=0.8, tongue=0.0, bite=0.0),
    "U":      dict(open=0.58, w=0.165, lift=-0.035, purse=1.0, tongue=0.0, bite=0.0),
    "E":      dict(open=0.55, w=0.44, lift=0.19, purse=0.0, tongue=-0.6, bite=0.0),
    "FV":     dict(open=0.26, w=0.33, lift=0.08, purse=0.0, tongue=0.0, bite=1.0),
}
KEYS = ("open", "w", "lift", "purse", "tongue", "bite")
vec = lambda name: np.array([SHAPES[name][k] for k in KEYS])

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


# ------------------------------------------------------------------ speech timing

# Each syllable as mouth shapes with relative lengths (first sound, vowel, ending)
SYLLABLES = [
    [("bạn", "MBP 1 A 3 slight 1.2"), ("đang", "slight 1 A 3 slight 1.2"), ("muốn", "MBP 1 U 2.5 slight 1.4"),
     ("kinh", "slight 1 E 3 slight 1"), ("doanh", "slight .8 O 1.6 A 2 slight 1")],
    [("hãy", "slight .8 A 2.2 E 1.8"), ("bắt", "MBP 1 A 2.6 slight 1"), ("đầu", "slight 1 A 1.6 U 2"), ("từ", "slight 1 E 2.4"),
     ("một", "MBP 1 O 2.6 slight 1"), ("vấn", "FV 1.2 A 2.2 slight 1.2"), ("đề", "slight 1 E 2.8"), ("có", "slight .8 O 3"),
     ("thật", "slight 1 A 2.6 slight 1")],
]


def loudness(path, hop=0.01):
    with wave.open(str(path)) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    n = int(sr * hop)
    e = np.sqrt((a[: len(a) // n * n].reshape(-1, n) ** 2).mean(1))
    return np.convolve(e, np.ones(3) / 3, "same") / np.percentile(e, 97)


def place_cuts(e, a, b, size, stops):
    """Best syllable edges between a and b: near their expected lengths, with an edge on a quiet
    spot whenever the next syllable starts with a stop (t, k, c, đ, b), which begins in silence."""
    want = size / size.sum() * (b - a)
    n, k = b - a + 1, len(size)
    best, back = np.full((k + 1, n), np.inf), np.zeros((k + 1, n), int)
    best[0, 0] = 0
    for i in range(1, k + 1):
        for j in range(1, n):
            d = np.arange(max(0, j - 60), max(0, j - 6))
            if not len(d):
                continue
            c = best[i - 1, d] + 1.2 * np.log((j - d) / want[i - 1]) ** 2
            m = int(np.argmin(c))
            quiet = 2.0 * e[a + j] if i < k and stops[i] else 0.0
            best[i, j], back[i, j] = c[m] + quiet, d[m]
    cuts, j = [n - 1], n - 1
    for i in range(k, 0, -1):
        j = back[i, j]
        cuts.append(j)
    return a + np.array(cuts[::-1], float)


def align(e, hop=0.01):
    """Split the speech into two sentences at the longest pause, then place syllable edges on quiet spots."""
    on = np.where(e > 0.08)[0]
    gaps = np.diff(on)
    i = int(np.argmax(gaps))
    spans = [(on[0], on[i] + 1), (on[i + 1], on[-1] + 1)]
    keys, words = [(0.0, "rest")], []
    for (a, b), syl in zip(spans, SYLLABLES):
        keys.append((max(0.01, a * hop - 0.10), "rest"))
        size = np.array([sum(float(q) for q in s.split()[1::2]) for _, s in syl])
        cuts = place_cuts(e, a, b, size, [w[0] in "tkcđb" for w, _ in syl])
        for (word, s), c0, c1 in zip(syl, cuts, cuts[1:]):
            words.append((word, c0 * hop, c1 * hop))
            part = s.split()
            shapes, w = part[::2], np.array(part[1::2], float)
            mid = (np.cumsum(w) - w / 2) / w.sum()
            keys += [((c0 + (c1 - c0) * m) * hop, sh) for sh, m in zip(shapes, mid)]
        keys += [(b * hop + 0.10, "rest"), (b * hop + 0.16, "rest")]
    return keys, words, spans


def mouth_track(keys, e, times, hop=0.01):
    """Smooth mouth values for each time. Lips lead the sound slightly, and quiet speech opens less."""
    kt = np.array([k[0] for k in keys]) - 0.03
    kv = np.array([vec(k[1]) for k in keys])
    fine = np.arange(0, times[-1] + 0.3, 0.005)
    m = np.stack([np.interp(fine, kt, kv[:, i]) for i in range(len(KEYS))], 1)
    ker = np.hanning(13); ker /= ker.sum()
    m = np.stack([np.convolve(np.pad(c, 6, "edge"), ker, "valid") for c in m.T], 1)
    loud = np.interp(fine + 0.02, np.arange(len(e)) * hop, e)
    m[:, 0] *= 0.62 + 0.45 * np.clip(loud, 0, 1)
    for t, s in keys:            # lips must really meet on M, B, P
        if s == "MBP":
            m[:, 0] *= 1 - np.exp(-((fine - t + 0.03) / 0.028) ** 2)
    return np.stack([np.interp(times, fine, c) for c in m.T], 1)


# ------------------------------------------------------------------ performance

def mix(a, b, k):
    return tuple(np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k)


def body(arm, t, second):
    """Small head moves, and an open-palm gesture on the second sentence."""
    g = float(fm.smoothstep(second - 0.30, second + 0.15, t))
    rest = {s: fm.POSES["idle"][s] for s in "LR"}
    up = dict(wrist=(1.22, -1.30, 4.05), pole=(2.0, 0.4, 3.2), fingers=(0.40, -0.45, 0.65), palm=(-0.35, -0.85, 0.45))
    sway = 0.03 * math.sin(t * 5)
    left = {k: mix(rest["L"][k], up[k], g) for k in ("wrist", "pole", "fingers", "palm")}
    left["wrist"] = tuple(np.array(left["wrist"]) + np.array((0, 0, sway * g)))
    left["paw"] = "open" if g > 0.45 else "relaxed"
    fm.POSES["_talk"] = dict(
        L=left, R=rest["R"], mouth="open",
        head=(2.0 * math.sin(t * 3.1) - 3 * g * math.exp(-((t - second - 0.3) / 0.25) ** 2), 2.5 * math.sin(t * 1.7 + 0.5), 3.0 * math.sin(t * 1.3) + 2 * g))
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
    p.add_argument("--audio", help="16-bit WAV of the line")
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
    keys, words, spans = align(e)
    n = math.ceil((len(e) * 0.01 + 0.25) * a.fps)
    times = np.arange(n) / a.fps
    track = mouth_track(keys, e, times)
    second = spans[1][0] * 0.01
    blinks = [0.12, second - 0.22, times[-1] - 0.42]
    sc, arm = setup(a.blend, a.size, a.samples)
    fm.apply_pose(arm, "idle")
    face = Face()
    frames = out / "frames"
    frames.mkdir(exist_ok=True)
    for i in a.only or range(a.part[0], n, a.part[1]):
        t = float(times[i])
        body(arm, t, second)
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
