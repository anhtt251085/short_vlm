"""The engine of the short episodes. An episode (story_epNN.py) is mostly lists: who feels what and when, and where the camera stands.

  python show.py ep16 fake  --out out/ep16/fake                                  # placeholder voices, to see the pictures before recording
  python show.py ep16 still --voices DIR --out out --at 1.0 5.5 16
  python show.py ep16 clip  --voices DIR --out out --fps 12

An episode has `PAUSES` (silence before each line) and `script(S, E)`, where S("b1") is when line b1 starts and E("b1") when it ends, in
real seconds of the recorded voices. `script` returns a dict, see `EMPTY` below. Two optional functions add what is special:
`things()` builds props per set, and `act(t, c, show)` moves them (c is t, except that it stands still while Miso stops time).

Beats: {"pip": [(time, dict(mood="happy", to="miso", L="talk", hop=True)), ...], ...}. A beat changes only what it names; the actor moves
there with a small overshoot and stays. A beat at the very moment of a cut is there at once. Talking, blinking, breathing, small eye
movements, and steps come by themselves.

A view is (set, camera from, to, look at from, to, lens, f-stop, {options}). Options: wear (a costume for this view), act (beats from
`more` instead of Otto's own), says (the lines he speaks in this view). So three views can show Otto as three different people.
"""

import argparse
import importlib
import json
import math
import sys
import wave
from pathlib import Path
from types import SimpleNamespace

import bpy
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import rig  # noqa: E402
import stage  # noqa: E402
import wardrobe  # noqa: E402
from stage import Speech, blink, group, hold, pop  # noqa: E402

HERE = Path(__file__).resolve().parent
EMPTY = dict(end=0.0, shots=[], pip=[], otto=[], miso=[], tips=[], cues=[], moods=[(0, 1)], silent=[], places=[], freeze=[], wear=None, light="day",
             cast={"home": ("pip", "miso"), "den": ("otto",)}, watch=False, more={}, captions=True, fresh=None)

# ------------------------------------------------------------------ feelings: lids (up is wide open), worry, brow, smile, shut
MOOD = {
    "pip": dict(calm=(3, 0, .35, 0, 0), happy=(10, -5, .9, 0, 0), joy=(16, -8, 1, 0, 0), worried=(8, 18, .9, 0, 0), scared=(24, 24, 1, 0, 0), shock=(30, 8, 1, 0, 0), unsure=(2, 12, .5, 0, 0),
                doubt=(-9, -8, .1, 0, 0), brave=(-13, -20, 0, 0, 0), sly=(-10, -10, .6, 0, 0), sad=(-5, 24, .7, 0, 0)),
    "otto": dict(calm=(6, 0, 0, .4, 0), smug=(0, -6, 0, .9, 0), sweet=(16, 8, 0, .9, 0), bossy=(4, -12, 0, .1, 0), sneaky=(-5, -14, 0, 1, 0), proud=(2, -8, 0, .9, 0), greedy=(20, -10, 0, 1, 0), think=(20, 12, 0, .1, 0),
                 shock=(34, 10, 0, -.4, 0), panic=(34, 22, 0, -.7, 0), angry=(4, -16, 0, -.6, 0), sad=(12, 26, 0, -.85, 0), sulk=(-6, 14, 0, -.7, 0), plead=(32, 24, 0, .35, 0)),
    "miso": dict(calm=(2, 0, 0, .5, 0), dry=(-4, 0, 0, .4, 0), wide=(13, 0, 0, .4, 0), kind=(7, 0, 0, .7, 0), bored=(-15, 0, 0, .3, 0), cross=(-6, -6, 0, .1, 0), asleep=(0, 0, 0, .6, 1)),
}
# Where a head and its eyes turn: yaw (to our right), then eyes across and up
TO = {
    "pip": dict(us=(0, 0, 0), miso=(30, 18, 4), phone=(-8, -14, -2), screen=(-12, -10, -13), left=(-22, -16, 0), right=(24, 18, 0), up=(0, 0, 12), down=(0, 0, -14)),
    "otto": dict(us=(0, 0, 0), left=(-20, -20, 0), right=(18, 18, 0), up=(0, 0, 10), down=(0, 0, -16), phone=(-8, -16, 2)),
    "miso": dict(us=(0, 0, 0), pip=(-38, -12, 0), paw=(-6, 6, -12), down=(0, 0, -14), right=(20, 12, 0)),
}


# ------------------------------------------------------------------ ways to hold an arm, in the character's own space
def lay(p):
    return rig.spline([np.array(q, float) for q in p], 24)


def flip(p):
    return [(-x, y, z) for x, y, z in p]


_low = [(.12, -.05, .44), (.30, -.16, .24), (.46, -.26, .11), (.58, -.32, .09), (.66, -.30, .15), (.64, -.28, .22), (.58, -.28, .21), (.585, -.28, .165)]
_up = [(.13, .00, .44), (.40, -.02, .36), (.60, -.04, .58), (.56, -.08, .86), (.64, -.08, 1.08)]
_point = [(.12, -.05, .44), (.34, -.20, .40), (.46, -.38, .56), (.40, -.56, .74), (.34, -.66, .82)]
_chin = [(.12, -.05, .44), (.38, -.20, .32), (.44, -.40, .40), (.28, -.44, .50), (.15, -.36, .535)]
_mic = [(.12, -.05, .44), (.38, -.20, .30), (.46, -.42, .36), (.30, -.50, .43), (.17, -.46, .46)]
_phone = [(.12, -.05, .44), (.40, -.20, .36), (.58, -.30, .56), (.52, -.32, .80), (.44, -.27, .90)]
_box = [(.12, -.05, .44), (.36, -.14, .30), (.44, -.34, .26), (.34, -.50, .30), (.20, -.54, .32)]
_give = [(.12, -.05, .44), (.36, -.16, .34), (.52, -.34, .44), (.56, -.48, .58), (.52, -.54, .70)]
_hug = [(.12, -.05, .44), (.34, -.16, .34), (.34, -.36, .42), (.16, -.42, .46), (.02, -.40, .44)]
ARM = dict(floor=_low, up=_up, wave=rig.WAVE, point=_point, chin=_chin, mic=_mic, phone=_phone, box=_box, give=_give, hug=_hug)
SH = {1: np.array((.262, -.015, .625)), -1: np.array((-.262, -.015, .625))}
_wing = dict(down=((.075, -.01, -.15), (.13, -.05, -.30)), talk=((.13, -.10, -.06), (.22, -.24, .05)), chest=((.07, -.17, -.06), (-.08, -.28, -.02)), hug=((.10, -.20, -.13), (-.07, -.36, -.17)), shoo=((.19, -.03, .04), (.33, -.06, .20)),
             hip=((.17, -.02, -.10), (.03, -.17, -.22)), up=((.17, -.06, .08), (.22, -.10, .34)), ear=((.15, -.14, -.05), (.155, -.215, .20)), look=((.08, -.18, -.06), (-.03, -.33, .05)), low=((.10, -.12, -.14), (.06, -.28, -.16)),
             high=((.16, -.08, .08), (.16, -.16, .34)), out=((.15, -.12, -.02), (.28, -.26, .10)), beak=((.10, -.20, .00), (-.06, -.36, .12)), cover=((.06, -.20, .06), (-.14, -.33, .16)), aside=((.13, -.14, -.10), (.19, -.30, -.06)))
POSE = {
    "L": {k: np.array([SH[1], *[SH[1] + q for q in map(np.array, v)]]) for k, v in _wing.items()},
    "R": {k: np.array([SH[-1], *[SH[-1] + np.array(q) * (-1, 1, 1) for q in v]]) for k, v in _wing.items()},
    "front": {k: lay(v) for k, v in ARM.items()}, "side": {k: lay(flip(v)) for k, v in ARM.items()},
    "paw": {k: np.array(v) for k, v in dict(rest=[(.090, -.115, .42), (.086, -.150, .27), (.082, -.185, .12), (.082, -.235, .035)], out=[(.090, -.115, .42), (.20, -.24, .42), (.25, -.34, .52), (.24, -.40, .62)],
                                            tap=[(.090, -.115, .42), (.17, -.25, .38), (.12, -.345, .46), (.035, -.335, .535)]).items()},
}
BACK_UP = [(.13, .03, .44), (.44, .10, .34), (.70, .10, .52), (.78, .04, .84), (.70, .0, 1.05)]
START = {
    "pip": dict(mood="calm", to="us", nod=0, tilt=0, L="down", R="ear", at=(-.06, -.05, 0), lean=0, screen=0, phone=1),
    "otto": dict(mood="calm", to="us", nod=0, tilt=0, front="floor", side="phone", back=0, at=(0, 0, 0), lean=0, small=0, phone=1),
    "miso": dict(mood="calm", to="pip", nod=0, tilt=0, paw="rest", at=(.72, .42, .285, -6), lean=0),
}
SLOW = {"mood": 7.0, "at": 5.0, "small": 5.0, "lean": 6.0}


def spring(dt, w):
    """From 0 to 1 with a soft start, 4 percent too far, and back. w is how fast: 8 takes about .3 seconds."""
    return 0.0 if dt <= 0 else 1 - math.exp(-w * dt) * (math.cos(w * dt) + math.sin(w * dt))


class Acting:
    """The beats of one character as tracks, one per thing that changes."""

    def __init__(self, who, beats, cuts, seed):
        self.who, self.cuts, self.rows, self.hops, self.shakes = who, cuts, {}, [], []
        for t, b in [(-1e-6, START[who]), *sorted(beats, key=lambda b: b[0])]:
            snap = any(abs(t - c) < .02 for c in cuts) or b.get("snap")
            if "to" in b:
                to = b["to"]; yaw, gx, gy = TO[who][to] if isinstance(to, str) else to
                b = {**b, "yaw": yaw, "gaze": (gx, gy)}
            for k, v in b.items():
                if k == "hop":
                    self.hops.append(t); continue
                if k == "shake":
                    self.shakes.append((t, t + v)); continue
                if k in ("to", "snap", "speed"):
                    continue
                w = b.get("speed", 1) * SLOW.get(k, 9.0)
                if k == "mood":
                    v = MOOD[who][v]
                if k in POSE:
                    self.rows.setdefault(k + "?", []).append((t, v, w, snap))
                    v = POSE[k][v]
                self.rows.setdefault(k, []).append((t, np.asarray(v, float), w, snap))
        r, t, self.blinks = np.random.default_rng(seed), 1.1, []
        loud = [x for x, _, _, _ in self.rows["mood"][1:]] + self.hops
        while t < 400:                                                     # nobody blinks at the moment of a surprise
            if all(not -.25 < t - x < .55 for x in loud):
                self.blinks.append(t)
            t += r.uniform(2.0, 3.9)
        self.darts = r.uniform(-1, 1, (900, 2))

    def get(self, k, t):
        rows = self.rows[k]
        v = rows[0][1]
        for t0, to, w, snap in rows[1:]:
            if t < t0 - 1e-6:
                break
            s = 1.0 if snap else spring(t - t0, w)
            v = v * (1 - s) + to * s
        return v

    def share(self, k, pose, t):
        """How much of a named pose is in the limb now, 0 to 1."""
        v = 0.0
        for t0, name, w, snap in self.rows[k + "?"]:
            if t < t0 - 1e-6:
                break
            s = 1.0 if snap or t0 < 0 else spring(t - t0, w)
            v = v * (1 - s) + (name == pose) * s
        return v

    def near(self, t, d):
        """The moment t + d, but never across a cut: what was before a cut has nothing to do with what is after it."""
        lo = max([c for c in self.cuts if c <= t + 1e-6], default=0.0)
        hi = min([c for c in self.cuts if c > t + 1e-6], default=1e9)
        return min(max(t + d, lo), hi - 1e-4)

    def dart(self, t):
        i = int(t / .85)
        return self.darts[i % 900] * (2.6, 1.4) * ((i * 7) % 3 > 0)


# ------------------------------------------------------------------ one show

class Show:
    def __init__(self, name, voices, actors=None, size=(540, 960), samples=16, threads=0, draw=True):
        self.ep = importlib.import_module(f"story_{name}")
        lines = json.loads((Path(voices) / "lines.json").read_text())
        t, plan = 0.0, {}
        for k, pause in self.ep.PAUSES.items():
            plan[k] = (t + pause, lines[k]["dur"]); t += pause + lines[k]["dur"]
        self.sp = Speech(voices, plan)
        self.S, self.E = (lambda k, d=0.0: self.sp.at[k] + d), (lambda k, d=0.0: self.sp.at[k] + lines[k]["dur"] + d)
        self.s = SimpleNamespace(**{**EMPTY, **self.ep.script(self.S, self.E)})
        self.cuts = [x[0] for x in self.s.shots]
        assert self.cuts == sorted(self.cuts) and self.cuts[0] == 0, f"the shots are not in order: {self.cuts}"
        self.size = size
        if draw:
            self._build(Path(actors or HERE.parents[1] / "assets/actors"), size, samples, threads)

    # -------------------------------------------- building
    def _build(self, actors, size, samples, threads):
        from locations import LIGHT, SETS
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.s
        self.cam = stage.camera(size, samples, threads)
        who = [w for w in ("pip", "otto", "miso") if any(w in c for p, c in s.cast.items() if any(p == v[0] for x in s.shots for v in x[1:]))]
        self.x = {w: rig.Actor.load(actors / f"{w}.blend") for w in who}
        self.a = {w: Acting(w, getattr(s, w), self.cuts, i + 1) for i, w in enumerate(who)}
        cols = {w: next(c for c in bpy.context.scene.collection.children if x.arm.name in c.objects) for w, x in self.x.items()}
        if "otto" in who:
            worn = [s.wear, *[v[7]["wear"] for x in s.shots for v in x[1:] if len(v) > 7 and "wear" in v[7]]]
            self.a |= {k: Acting("otto", b, self.cuts, 9) for k, b in s.more.items()}
            for w in {q for w in worn for q in (w if isinstance(w, dict) else [w])} - {None, *rig.COSTUMES}:
                wardrobe.dress(self.x["otto"], w, cols["otto"])
        self.th, self.lights, self.show, self.off = {}, {}, {}, {}
        build = self.ep.things() if hasattr(self.ep, "things") else {}
        for place in {v[0] for x in s.shots for v in x[1:]}:
            self.off[place], make = SETS[place]
            col, self.lights[place] = group(place, make)
            for o, (power, colour) in zip((self.lights[place] or {}).get("normal", []), LIGHT[s.light].get(place, [])):
                o.data.energy, o.data.color = power, stage.lin(colour)

            def extra(place=place):
                th = build[place]() if place in build else {}
                cast = s.cast.get(place, ())
                if "pip" in cast:
                    th["pip_phone"], th["shine"] = stage.phone("#E8483F", "#8FD9FF", 1.2), stage.light((0, -.4, .9), 0, "#9FD8FF", .10)
                if "otto" in cast:
                    th["otto_phone"] = stage.phone("#23252E", "#8FD9FF", 1.3)
                if s.freeze and "miso" in cast:
                    th["ripple"] = stage.tube([(a, 0, b) for a, b in stage.circle(.5, 72)], .010, "#59E6FF", "glow", closed=True)
                return th
            c2, th = group(f"in {place}", extra)
            self.th |= th
            self.show[place] = [col, c2, *[cols[w] for w in s.cast.get(place, ())]]
        bpy.context.view_layer.update()

    # -------------------------------------------- acting
    def talk(self, who, t):
        """1 while the character speaks, with soft ends."""
        v = 0.0
        for k, a in self.sp.at.items():
            if self.sp.lines[k]["who"] == who:
                v = max(v, min(1, max(0, (t - a + .10) / .15), max(0, (a + self.sp.lines[k]["dur"] + .12 - t) / .2)))
        return v

    def _common(self, who, t, r):
        """Face and head. t is the time in the story, r keeps running for small movements."""
        x, a = self.x[who], self.a[self.opt.get("act", who) if who == "otto" else who]
        says = self.opt.get("says") if who == "otto" else None
        silent = says is not None and not any(self.S(k, -.1) < t < self.E(k, .1) for k in says)
        o, ro, wi, loud = self.sp.mouth(who, t) if who in self.sp.track and not silent else (0, 0, 0, 0)
        lids, worry, brow, smile, shut = a.get("mood", t)
        gx, gy = a.get("gaze", t) + a.dart(r)
        f = min(1, loud * 3)
        x.face(open=o * (.55 + .6 * loud), round=ro * f, wide=wi * f * (1 - ro), blink=max(shut, blink(r, a.blinks)), lids=lids + 4 * loud, worry=worry, gaze_x=gx, gaze_y=gy, smile=smile * (1 - .6 * min(1, o * 2)), brow=brow)
        k, ph = 0 if silent else self.talk(who, t), {"pip": 0, "otto": 2, "miso": 4}[who]
        big = {"pip": 1.0, "otto": 1.15, "miso": .55}[who]
        nod = a.get("nod", t) + (2.6 * math.sin(r * 5.3 + ph) * k - 4 * loud) * big + .8 * math.sin(r * 1.1 + ph)
        tilt = a.get("tilt", t) + 4.6 * math.sin(r * 4.1 + ph) * k * big + 1.2 * math.sin(r * .9 + ph)
        yaw = a.get("yaw", t) + 2.4 * math.sin(r * 3.2 + ph) * k * big
        jump = sum(pop(t, h, .17) * (1 - pop(t, h + .22, .18)) for h in a.hops if h <= t < h + .6)
        shake = math.sin(r * 46) * .008 * any(p <= t < q for p, q in a.shakes)
        return x, a, loud, nod, tilt, yaw, jump, shake, k

    def _otto(self, t, r, off):
        x, a, loud, nod, tilt, yaw, jump, shake, k = self._common("otto", t, r)
        small, px, back = float(a.get("small", t)), a.get("at", t), float(a.get("back", t))
        x.place((off + px[0], px[1], .07 * jump), px[2])
        x.squash(1 - .10 * small + .012 * math.sin(r * 2.6) + .06 * jump)
        x.turn("body", float(a.get("lean", t)), 1.5 * math.sin(r * 2.1), 0, shift=(shake, 0, .010 * math.sin(r * 2.6)))
        x.turn("head", nod, tilt, yaw)
        late = [a.get(n, a.near(t, -.09)) - a.get(n, t) for n in ("nod", "tilt")]                # the soft top follows a little later
        x.turn("bulb", 1.3 * float(late[0]) + 2 * math.sin(r * 9) * loud, 1.3 * float(late[1]) + 2 * math.sin(r * 2.1 - .8) + 3 * math.sin(r * 4.1 + .9) * k, 0)
        tip = np.linspace(0, 1, 24)[:, None] ** 2
        for i in range(8):
            s = .010 * math.sin(r * 2.2 + i * 1.7)
            x.reach(f"arm{i}", [np.array(p) + (0, 0, s * n / 6) for n, p in enumerate(rig.curl(i, far=.47 - .05 * small, tight=.098 + .010 * math.sin(r * 1.6 + i)))])
        x.tip = {}
        for arm, ch, sgn in (("arm1", "front", 1), ("arm6", "side", -1)):
            wave_ = a.share(ch, "wave", t) * .06 * math.sin(r * 7)
            still = a.share(ch, "phone", t) + a.share(ch, "mic", t) + a.share(ch, "box", t)
            far = tip * np.array((.03 * math.sin(r * 5) * (1 - still) + wave_, 0, (.02 * math.sin(r * 6.5) + .06 * loud) * (1 - .8 * still) + .012 * loud))
            x.tip[arm] = x.reach(arm, a.get(ch, t) + far, under=((0, 0, -1), (0, -1, 0)) if ch == "front" else ((0, 0, -1), (-.6, -.6, 0)))
        for arm, sgn in (("arm2", 1), ("arm5", -1)):
            if back > .01:
                q = lay(BACK_UP if sgn > 0 else flip(BACK_UP)) + tip * np.array((.03 * math.sin(r * 3 + sgn), 0, .04 * math.sin(r * 4 + sgn)))
                x.tip[arm] = x.reach(arm, rig.resample(rig.curl(int(arm[3])), 23) * (1 - back) + q * back, under=((0, 0, -1), (0, -1, 0)))
        ph = self.th["otto_phone"]
        if a.get("phone", t) > .5:
            hold(ph, x, x.tip["arm6"][-3] + np.array((.030, -.045, .03)), (0, 14, 52))
        elif "otto_phone" not in getattr(self.ep, "MOVES", ()):
            ph.location = (0, 0, -3)

    def _pip(self, t, r, off):
        x, a, loud, nod, tilt, yaw, jump, shake, k = self._common("pip", t, r)
        px = a.get("at", t)
        go = min(1.0, float(np.linalg.norm((a.get("at", a.near(t, .05)) - a.get("at", a.near(t, -.05)))[:2])) * 14)                 # walking, if the place changes
        step = r * 15
        x.place((off + px[0] + shake, px[1], .09 * jump + .04 * abs(math.sin(step)) * go), px[2])
        x.squash(1 + .012 * math.sin(r * 2.4) + .06 * jump)
        x.turn("body", float(a.get("lean", t)) + 2 * math.sin(r * 1.3), 1.5 * math.sin(r * 1.7) + 9 * math.sin(step) * go, 0)
        x.turn("chest", 0, 0, yaw * .18)
        x.turn("head", nod, tilt - 5 * math.sin(step) * go, yaw * .82)
        x.turn("tuft", 6 * math.sin(r * 3) - 14 * loud + 16 * jump, 4 * math.sin(r * 2.3), 0)
        x.turn("bag", 4 * math.sin(r * 2), 10 * jump + 12 * math.sin(step) * go, 0)
        for s, side in ((0, "L"), (math.pi, "R")):
            x.turn(f"foot.{side}", 0, 0, 0, shift=(0, 0, .02 * jump + .07 * max(0, math.sin(step + s)) * go))
        wob = np.array([[0], [.4], [1]])
        flap = .05 * math.sin(r * 15) * min(1, jump * 2)
        left = a.get("L", t) + wob * np.array((0, 0, .012 * math.sin(r * 2.4) + .05 * loud * (1 - jump) * (1 - a.share("L", "hug", t)) + flap))
        right = a.get("R", t) + wob * np.array((0, 0, .008 * math.sin(r * 2.6) + flap))
        x.tip = {"L": x.reach("wing.L", left, under=(-1, .2, 0)), "R": x.reach("wing.R", right, under=(1, 0, 0))}
        ph, p = self.th["pip_phone"], x.tip["R"]
        if a.get("phone", t) > .5:
            ear, scr = a.share("R", "ear", t), float(a.get("screen", t))
            hold(ph, x, p[-1] * .6 + p[-2] * .4 + np.array((.022, -.105, .045 + .02 * ear)), (-12 * (1 - ear), 10 * ear, 125 * ear + 20 + 150 * (1 - ear) * (1 - scr)))
            g = ph.location
            self.th["shine"].location = (g[0] + .05, g[1] - .10, g[2] + .02)
        elif "pip_phone" not in getattr(self.ep, "MOVES", ()):
            ph.location = (0, 0, -3)

    def _miso(self, t, r, off):
        x, a, loud, nod, tilt, yaw, jump, shake, k = self._common("miso", t, r)
        q = a.get("at", t)
        x.place((off + q[0] + shake, q[1], q[2] + .06 * jump), q[3], .86)
        sleepy = float(a.get("mood", t)[4])
        x.turn("body", float(a.get("lean", t)), 0, 0, scale=(1, 1, 1 + (.008 + .016 * sleepy) * math.sin(r * 2)))
        x.turn("chest", 2 * math.sin(r * 2), 0, yaw * .15)
        x.turn("head", nod, tilt, yaw * .85)
        ears = [h for h, *_ in a.rows["mood"][1:]]
        x.turn("ear.L", 0, 16 * blink(t, ears), 0); x.turn("ear.R", 0, -12 * blink(t, [e + .15 for e in ears]), 0)
        u = np.linspace(0, 1, 7)
        tail = [(.10, .24, .10), (.26, .24, .06), (.40, .10, .0), (.44, -.02, -.10), (.43, -.06, -.20), (.38, -.10, -.24), (.33, -.12, -.20)]
        if q[2] < .1:                                                      # sitting on the floor the tail lies round the feet
            tail = [(x_, y_, max(z_, .05)) for x_, y_, z_ in tail]
        x.reach("tail", [np.array(p) + (.10 * n * n * math.sin(r * 1.9 * (1 - .6 * sleepy) - n * 1.5), 0, .02 * n * math.sin(r * 2.3)) for n, p in zip(u, tail)])
        press = max([0.0] + [pop(t, f - .22, .2) * (1 - pop(t, f + .22, .3)) for ab in self.s.freeze for f in ab if f - .3 < t < f + .7])
        up = a.share("paw", "out", t)
        x.tip = {"paw": x.reach("leg.L", (a.get("paw", t) + np.array([[0], [.2], [.6], [1]]) * np.array((.02 * math.sin(r * 9), 0, .02 * math.sin(r * 7))) * up) * (1 - press) + POSE["paw"]["tap"] * press,
                                under=((0, 1, 0), (0, 1 - up - .5 * press, .9 * up + press + .01)))}
        x.turn("watch", 3 * math.sin(r * 2.2) - 4 * press, 0, 0, shift=(0, .012 * press, 0))

    def _light(self, t, place):
        """While time stands still the room turns blue and only Miso keeps the warm light."""
        from locations import LIGHT
        L = self.lights.get(place) or {}
        k = max([0.0] + [min(1, max(0, (t - a) / .14)) * min(1, max(0, (b + .16 - t) / .16)) for a, b in self.s.freeze])
        for o, (power, colour), (p2, c2) in zip(L.get("normal", []), LIGHT[self.s.light].get(place, []), [(24, "#6FA3FF"), (18, "#7FB0FF"), (34, "#5E8CFF"), (40, "#86A8FF")]):
            o.data.energy, o.data.color = power + (p2 - power) * k, stage.lin(colour) * (1 - k) + stage.lin(c2) * k
        if "spot" in L:
            L["spot"].data.energy = 46 * k
        colour, power = LIGHT[self.s.light]["sky"].get(place, ("#8FA6C8", .28))
        stage.sky(colour if k < .5 else "#3E64C8", power)
        if "ripple" in self.th:
            o = self.th["ripple"]; f = next((t - a for a, _ in self.s.freeze if 0 <= t - a < .55), None)
            m = self.x["miso"]
            o.location = (m.arm.matrix_basis @ m.b["watch"].matrix).to_translation() + stage.Vector((0, -.05, 0)) if f is not None else (0, 0, -9)
            o.scale = (.12 + 5.5 * (f or 0),) * 3

    def view(self, t, v, k):
        def go():
            place = stage.aim(self.cam, (*v[:1], *v[1:7]), k, self.off[v[0]])
            for name, cols in self.show.items():
                for c in cols:
                    c.hide_render = True
            for c in self.show[place]:
                c.hide_render = False
            c = next((a for a, b in self.s.freeze if a <= t < b), t)       # everyone but Miso is caught in the stopped time
            self.place, cast, self.opt = place, self.s.cast.get(place, ()), v[7] if len(v) > 7 else {}
            if "otto" in cast:
                wardrobe.wear(self.x["otto"], self.opt.get("wear", self.s.wear))
                self._otto(c, c, self.off[place])
            if "pip" in cast:
                self._pip(c, c, self.off[place])
            if "miso" in cast:
                self._miso(t, t, self.off[place])
            bpy.context.view_layer.update()
            if hasattr(self.ep, "act"):
                self.ep.act(t, c, self)
            self._light(t, place)
            bpy.context.view_layer.update()
        return go

    def at(self, t):
        shots = self.s.shots
        i = max(j for j, s in enumerate(shots) if s[0] <= t + 1e-6)
        k = (t - shots[i][0]) / ((shots[i + 1][0] if i + 1 < len(shots) else self.s.end) - shots[i][0])
        return [self.view(t, v, k) for v in shots[i][1:]]


def timetable(name, voices):
    """What cut.py needs to know: all times are real times, so LINES and the voices agree."""
    s = Show(name, voices, draw=False)
    return SimpleNamespace(speech=s.sp, END=s.s.end, CUES=s.s.cues, MOODS=s.s.moods, SILENT=s.s.silent, PLACES=s.s.places, TIPS=s.s.tips, WATCH=s.s.watch, SHOTS=s.s.shots, CAPTIONS=s.s.captions, FRESH=s.s.fresh)


def fake(name, out):
    """Placeholder voices of about the right length, so an episode can be staged before it is recorded."""
    out.mkdir(parents=True, exist_ok=True)
    lines, pace = {}, {"pip": 2.9, "otto": 2.5, "miso": 2.3}
    for turn in json.loads((HERE / f"stories/{name}.json").read_text())["turns"]:
        for k, text in turn["lines"]:
            w = text.split(); n = .25 + len(w) / pace[turn["who"]]
            lines[k] = dict(who=turn["who"], text=text, dur=round(n, 3), phone=False, words=[[i * n / len(w), (i + .9) * n / len(w), "kɑt", q] for i, q in enumerate(w)])
            a = (np.abs(np.sin(np.arange(int(n * 24000)) / 24000 * 9)) * 8000).astype("<i2")
            with wave.open(str(out / f"{k}.wav"), "wb") as f:
                f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(a.tobytes())
    (out / "lines.json").write_text(json.dumps(lines, ensure_ascii=False))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("name"); a.add_argument("what", choices=["fake", "plan", "still", "clip"])
    a.add_argument("--voices", type=Path)
    a.add_argument("--actors", type=Path)
    a.add_argument("--out", type=Path, default=Path("out"))
    a.add_argument("--at", type=float, nargs="*", help="still: these times; without it, the middle of every shot")
    a.add_argument("--fps", type=int, default=12)
    a.add_argument("--size", type=int, nargs=2, default=(540, 960))
    a.add_argument("--samples", type=int, default=16)
    a.add_argument("--threads", type=int, default=0, help="processor cores to use, 0 for all")
    a.add_argument("--part", type=int, nargs=2, default=(0, 1), help="render every n-th frame starting at i, to share the work")
    a = a.parse_args()
    if a.what == "fake":
        return fake(a.name, a.out)
    if a.what == "plan":
        s = Show(a.name, a.voices, draw=False); c = [*s.cuts, s.s.end]
        print(f"{s.s.end:.1f} seconds, {len(s.cuts)} shots:", " ".join(f"{x:.1f}+{y - x:.1f}" for x, y in zip(c, c[1:])))
        return print(" ".join(f"{k}@{t:.1f}" for k, t in s.sp.at.items()))
    s = Show(a.name, a.voices, a.actors, a.size, a.samples, a.threads)
    folder = a.out / "frames" if a.what == "clip" else a.out
    folder.mkdir(parents=True, exist_ok=True)
    c = [*s.cuts, s.s.end]
    times = a.at if a.at else [(x + y) / 2 for x, y in zip(c, c[1:])]
    jobs = [(t, folder / f"at_{t:05.2f}.png") for t in times] if a.what == "still" else [(i / a.fps, folder / f"{i:04d}.png") for i in range(int(s.s.end * a.fps))]
    stage.shoot(s.at, jobs[a.part[0]::a.part[1]], a.size)


if __name__ == "__main__":
    main()
