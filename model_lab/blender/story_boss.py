"""Story 1, "Your boss is calling": Otto, dressed as the boss, asks Pip for gift cards. Miso stops time and shows the trick.

  python story_boss.py still --voices DIR --out out --at 1.0 5.5 16
  python story_boss.py clip  --voices DIR --out out --fps 12
"""

import argparse
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import rig  # noqa: E402
import stage  # noqa: E402
from stage import DEN, Speech, blink, film, group, hold, key, pop  # noqa: E402

# Planned start and length of every line; the real voices stretch this, see stage.Speech
LINES = {"o1a": (0.12, 0.88), "o1b": (1.03, 1.07), "p1a": (2.35, 0.59), "p1b": (3.15, 1.17), "o2a": (4.75, 1.05), "o2b": (6.15, 1.71), "o2c": (8.05,
         0.83), "o2d": (9.2, 1.31), "p2a": (10.85, 1.23), "p2b": (12.2, 0.85), "m1": (14.2, 0.53), "m2a": (15.35, 1.14), "m2b": (16.75, 1.09), "m2c":
         (18.35, 1.49), "m2d": (20.1, 1.13), "m3a": (22.25, 0.89), "m3b": (23.5, 1.49), "p3a": (25.6, 1.43), "p3b": (27.2, 1.11), "o3": (29.75, 0.80)}
STOP, GO, END = 14.0, 21.85, 32.4                                          # Miso stops time, and lets it go
TIPS = [(30.9, END, "Big hurry + big secret = a trick")]                # a note at the top: from, to, text
CUES = [(0, "open"), (2.20, "cut"), (4.55, "cut"), (6.35, "pop"), (8.95, "cut"), (10.65, "cut"), (11.0, "joy"), (12.18, "pop"), (12.95, "step"), (13.15, "coin"), (13.35, "coin"), (13.5, "step"), (13.6, "coin"),
        (STOP, "freeze"), (GO, "go"), (22.05, "coin"), (22.4, "coin"), (25.35, "cut"), (28.45, "cut"), (28.72, "pop"), (29.30, "sad"), (30.9, "big")]
MOODS = [(0, 1), (4.55, 0), (10.65, 2), (21.85, 1), (28.45, 2)]            # 0 trouble, 1 calm, 2 bright
SILENT, WATCH = [(STOP, GO)], True                                         # no music while time stands still, only the watch
PLACES = [(0, 2.2, "office", False), (21.9, 28.4, "office", False)]

SHOTS = [
    (0.0, "den", (.02, -3.05, .98), (-.02, -2.65, 1.00), (-.15, 0, .84), (-.14, 0, .87), 50, 2.4),              # the "boss"
    (2.20, "home", (-.28, -2.60, .92), (-.20, -2.35, .94), (-.03, 0, .78), (-.03, 0, .80), 50, 2.0),       # Pip, unsure
    (4.55, "den", (.25, -3.1, 1.10), (-.05, -4.6, 1.30), (0, 0, .95), (.05, .2, 1.05), 42, 4.0),         # pull back: a cardboard office
    (8.95, "den", (.05, -2.25, .94), (.02, -1.95, .94), (0, 0, .88), (.01, 0, .88), 50, 1.8),               # a secret
    (10.65, "home", (-.05, -2.75, .80), (-.15, -3.0, .82), (-.02, 0, .76), (-.14, 0, .74), 46, 2.4),     # yes, boss!
    (13.78, "home", (.56, -1.15, .92), (.58, -1.08, .93), (.72, .20, .91), (.72, .20, .92), 50, 2.4),    # the watch
    (15.15, "home", (.40, -3.95, 1.00), (.04, -3.85, 1.04), (.10, 0, .76), (.10, 0, .78), 42, 3.6),       # the frozen room
    (18.15, "home", (.30, -1.95, 1.06), (.42, -1.75, 1.08), (.62, .30, 1.02), (.66, .30, 1.04), 46, 1.8),   # Miso explains
    (21.65, "home", (.34, -3.85, 1.02), (.24, -3.60, 1.02), (.10, 0, .74), (.10, 0, .76), 42, 3.2),      # time runs again
    (25.35, "home", (.10, -2.60, .88), (.04, -2.30, .92), (-.09, 0, .80), (-.10, 0, .83), 50, 2.0),      # Pip calls back
    (28.45, "den", (.06, -2.35, .96), (.03, -2.0, .95), (0, 0, .88), (0, 0, .89), 50, 1.8),             # oh, no
]

# ---- acting. Bones: nod, tilt, yaw.
OTTO = dict(
    head=[(0, (2, 0, -4)), (.5, (-5, 3, 2)), (1.9, (0, -3, 0)), (4.6, (0, 0, 8)), (5.3, (-6, -6, -6)), (6.3, (2, 4, 2)), (7.7, (-2, -4, -3)), (8.1, (7, 0, 0)), (8.8, (-3, 0, 0)), (9.2, (6, 6, 6)), (10.2, (9, 7, 8)),
          (28.4, (0, 0, 0)), (29.0, (3, 0, 0)), (29.5, (7, -3, 0)), (29.9, (2, -6, -4)), (31, (4, -7, -5))],
    bulb=[(0, (0, 2, 0)), (.65, (0, -4, 0)), (2, (0, 2, 0)), (5, (0, 6, 0)), (5.6, (0, -5, 0)), (6.6, (0, 4, 0)), (8.3, (-7, 0, 0)), (8.7, (4, 0, 0)), (9.5, (0, 5, 0)), (28.5, (0, 0, 0)), (29.6, (0, 4, 0)), (31, (0, -3, 0))],
    lids=[(0, 14), (1.9, 10), (4.7, 20), (6.1, 6), (8.0, 22), (8.9, 4), (9.3, -4), (28.4, 8), (28.9, 8), (29.25, 34), (31, 30)],
    worry=[(0, 0), (8.9, 0), (9.2, -6), (28.4, 0), (29.1, 0), (29.4, 22), (31, 24)], smile=[(0, .5), (8.9, .5), (9.3, .9), (28.4, .7), (29.1, .6), (29.5, -.7)],
    gaze=[(0, (0, 0)), (4.6, (0, 0)), (5.0, (-22, 4)), (5.8, (20, 4)), (6.2, (0, 0)), (9.1, (-16, 2)), (9.5, (14, 2)), (9.9, (0, 0)), (28.6, (0, 0)), (28.9, (0, -18)), (29.4, (0, -18)), (29.6, (0, 2))])
PIP = dict(
    head=[(2, (0, 0, 4)), (2.4, (-4, -7, -3)), (3.1, (0, -7, 0)), (3.5, (-3, 7, 6)), (4.4, (-2, 9, 6)), (10.6, (0, -3, 0)), (11.0, (-7, 3, 0)), (11.9, (-3, -3, 0)), (12.25, (-9, 0, 0)), (12.9, (-5, 0, 0)), (13.3, (6, 0, -10)),
          (21.85, (6, 0, -10)), (22.15, (-4, 0, 36)), (23.3, (-5, 6, 38)), (24.6, (3, 4, 36)), (25.34, (2, -5, 20)), (25.35, (2, -5, 0)), (25.8, (5, -5, 2)), (26.9, (4, -4, 0)), (27.3, (8, 0, 0)), (28.3, (6, 0, 0))],
    lids=[(2, 6), (2.4, 14), (3.3, 2), (10.6, 8), (11.1, 16), (12.2, 14), (21.85, 14), (22.2, 20), (24.4, 6), (25.3, -4), (27.2, -12)],
    worry=[(2, 4), (3.2, 12), (10.6, 0), (11, -4), (21.9, 0), (22.2, 14), (24.5, 8), (25.3, -12), (27.2, -18)], brow=[(2, .3), (2.4, 1), (3.3, .4), (10.7, 1), (21.9, .8), (22.2, 1), (25.3, 0)],
    gaze=[(2, (0, 0)), (3.1, (0, 0)), (3.5, (-16, 8)), (4.3, (-10, 6)), (4.5, (0, 0)), (10.6, (0, 2)), (12.9, (0, 0)), (13.3, (-14, 0)), (21.85, (-14, 0)), (22.2, (18, 8)), (25.2, (18, 8)), (25.3, (0, 0))])
MISO = dict(
    head=[(0, (2, 0, -22)), (10.6, (2, 0, -20)), (12.6, (6, 0, -14)), (13.7, (9, 0, 0)), (14.05, (11, 0, 0)), (14.3, (-2, 4, -8)), (15.1, (0, 4, -10)), (15.9, (0, -4, -34)), (16.5, (0, -3, -30)), (17.3, (2, 5, -16)), (18.2, (0, 3, -12)),
          (18.9, (-3, -4, -10)), (19.9, (0, 0, -10)), (20.6, (4, 5, -12)), (21.6, (2, 3, -12)), (21.85, (8, 0, -10)), (22.3, (4, 4, -44)), (23.6, (2, -4, -46)), (25.2, (0, 0, -44))],
    lids=[(0, 2), (12.6, 0), (14.2, 8), (17, 4), (18.3, 10), (20.2, 2), (22, 6)], gaze=[(0, (-8, 0)), (13.7, (0, -14)), (14.1, (0, -14)), (14.3, (-4, 0)), (15.5, (-4, 0)), (15.9, (-14, 0)), (17.3, (-2, 0)), (21.7, (-2, -10)), (22.2, (-12, -2))])
BLINK = {"otto": [1.95, 5.95, 7.9, 28.75], "pip": [2.2, 3.05, 10.75, 12.1, 22.05, 24.3, 25.4, 27.05], "miso": [3.0, 11.4, 15.25, 18.05, 20.0, 23.4]}

HEADSET = [(-.12, -.05, .44), (-.40, -.20, .36), (-.58, -.30, .56), (-.52, -.32, .80), (-.44, -.27, .90)]      # tentacle 6, phone at the head
FLOOR = [(.12, -.05, .44), (.30, -.16, .24), (.46, -.26, .11), (.58, -.32, .09), (.66, -.30, .15), (.64, -.28, .22), (.58, -.28, .21), (.585, -.28, .165)]
POINT = [(.12, -.05, .44), (.34, -.20, .40), (.46, -.38, .56), (.40, -.56, .74), (.34, -.66, .82)]
HUSH = [(.12, -.05, .44), (.36, -.24, .34), (.44, -.44, .44), (.28, -.50, .56), (.14, -.45, .62)]
UP_R = [(.13, .03, .44), (.42, .10, .34), (.66, .10, .52), (.72, .04, .84), (.66, .0, 1.05)]
UP_L = [(-.13, .03, .44), (-.42, .12, .34), (-.70, .12, .50), (-.80, .06, .80), (-.76, .0, 1.02)]


def mixed(a, b, k):
    n = 24
    f = lambda p: rig.spline([np.array(q, float) for q in p], n)  # noqa: E731
    return f(a) * (1 - k) + f(b) * k


def speak(actor, sp, who, t, lids, worry, gaze, smile=0.0, brow=0.0):
    o, r, w, loud = sp.mouth(who, t)
    actor.face(open=o * (.55 + .6 * loud), round=r * min(1, loud * 3), wide=w * min(1, loud * 3) * (1 - r), blink=blink(t, BLINK[who]), lids=lids + 4 * loud, worry=worry, gaze_x=gaze[0], gaze_y=gaze[1], smile=smile * (1 - .6 * min(1, o * 2)), brow=brow)
    return loud


def otto(x, t, sp, things):
    K = OTTO
    loud = speak(x, sp, "otto", t, key(K["lids"], t), key(K["worry"], t), key(K["gaze"], t), key(K["smile"], t))
    h, b = key(K["head"], t), key(K["bulb"], t)
    x.turn("body", 0, 1.5 * math.sin(t * 2.1), 0, shift=(0, 0, .010 * math.sin(t * 2.6)))
    x.turn("head", h[0] - 3 * loud, h[1], h[2])
    wob = math.sin(t * 9) * 2.0 * loud
    x.turn("bulb", b[0] + wob, b[1] + 2 * math.sin(t * 2.1 - .8), 0)
    for i in range(8):
        s = .010 * math.sin(t * 2.2 + i * 1.7)
        x.reach(f"arm{i}", [np.array(p) + (0, 0, s * k / 6) for k, p in enumerate(rig.curl(i, tight=.098 + .010 * math.sin(t * 1.6 + i)))])
    # the phone stays at the head; other tentacles join in
    nudge = (0, 0, .006 * math.sin(t * 5) + .012 * loud)
    p = x.reach("arm6", [np.array(q) + np.array(nudge) * i / 4 for i, q in enumerate(HEADSET)], under=((0, 0, -1), (.6, -.6, 0)))
    hold(things["otto_phone"], x, p[-3] + (.030, -.045, .03), (0, 14, 52))
    point = pop(t, 6.2, .5) * (1 - float(key([(8.45, 0), (8.94, 1)], t)))
    jab = .05 * max(0, math.sin((t - 6.3) * 9.5)) * (6.3 < t < 8.8)
    hush = float(key([(8.95, .3), (9.45, 1)], t)) if 8.95 <= t < 11 else 0
    path = mixed(FLOOR, POINT, point) + np.linspace(0, 1, 24)[:, None] ** 2 * np.array((0, -jab, -jab * .6)) if not hush else mixed(FLOOR, HUSH, hush)
    wave = .5 + .5 * math.sin(t * 7)
    if 4.5 < t < 6.2:
        path = mixed(FLOOR, rig.WAVE, float(key([(4.55, .5), (4.9, 1), (5.75, 1), (6.2, 0)], t))) + np.linspace(0, 1, 24)[:, None] ** 2 * np.array((.07 * wave * float(key([(5.75, 1), (6.2, 0)], t)), 0, 0))
    x.reach("arm1", path, under=((0, 0, -1), (0, -1, 0)) if not point else ((0, 0, -1), (0, 0, -1)))
    for name, arm, up, s in (("phone_r", "arm2", UP_R, 1), ("phone_l", "arm5", UP_L, -1)):
        q = np.array(up) + np.linspace(0, 1, len(up))[:, None] * (.03 * math.sin(t * 3 + s), 0, .03 * math.sin(t * 4 + s))
        p = x.reach(arm, q, under=((0, 0, -1), (0, -1, 0)))
        hold(things[name], x, p[-2] + (-.02 * s, -.055, .06), (-6, 10 * s + 6 * math.sin(t * 9) * (4.5 < t < 9), -14 * s))
    # the moustache lets go
    m = things["moustache"]
    a = pop(t, 28.72, .25)
    b = key([(29.05, 0), (29.32, 1)], t) if t > 20 else 0
    m.rotation_euler[1] = math.radians(3 * math.sin(t * 11) * loud + 46 * a + 20 * b)
    m.location = things["moustache_at"] + stage.Vector((.022 * a + .01 * b, -.085 * b - .03 * a, -.012 * a - .235 * b * b))


def pip(x, t, sp, things):
    now = STOP if STOP <= t < GO else t                                    # Pip is caught in the stopped time
    K = PIP
    loud = speak(x, sp, "pip", now, key(K["lids"], now), key(K["worry"], now), key(K["gaze"], now), 0, key(K["brow"], now))
    if STOP <= t < GO:
        x.face(blink=0, open=.75)
    run = float(key([(12.95, 0), (13.35, .35), (14.0, 1), (21.85, 1), (22.1, 1.05)], now)) if now < 25.35 else 0
    step = run * 15
    go = float(key([(12.9, 0), (13.15, 1), (21.85, 1), (22.1, 0)], now)) if now < 25.35 else 0
    hop = abs(math.sin(step)) * go
    turned = float(key([(12.75, 0), (13.15, -24), (21.85, -24), (22.2, 14), (25.34, 14), (25.35, 0)], now))
    jump = pop(now, 12.18, .18) * (1 - pop(now, 12.42, .18)) if 12 < now < 12.9 else 0
    x.place((.02 - .34 * run if now < 25.35 else 0, -.05 - .18 * run if now < 25.35 else 0, .05 * hop + .11 * jump), turned)
    h = key(K["head"], now)
    lean = go * 14
    x.squash(1 + .010 * math.sin(now * 2.4) + .05 * hop - .04 * go + .06 * jump - .05 * (pop(now, 2.3, .12) * (1 - pop(now, 2.45, .2)) if now < 4 else 0))
    x.turn("body", lean, 11 * math.sin(step) * go, 0)
    x.turn("chest", lean * .3, -4 * math.sin(step) * go, h[2] * .18)
    x.turn("head", h[0] - 4 * loud - lean * .8, h[1] - 6 * math.sin(step) * go, h[2] * .82)
    x.turn("tuft", 10 * go + 6 * math.sin(now * 3) - 14 * loud, 10 * math.sin(step * 2) * go + 4 * math.sin(now * 2.3), 0)
    x.turn("bag", 4 * math.sin(now * 2), 26 * go + 10 * math.sin(step) * go, 0)
    for s, side in ((1, "L"), (-1, "R")):
        a = max(0, math.sin(step + (0 if s > 0 else math.pi))) * go
        x.turn(f"foot.{side}", -34 * a, 0, 0, shift=(0, .10 * math.cos(step) * s * go, .10 * a + .02 * jump))
    sh = {s: np.array((s * .262, -.015, .625)) for s in (1, -1)}
    down = {s: [sh[s], sh[s] + (s * .075, -.01, -.15), sh[s] + (s * .13, -.05, -.30 + .015 * math.sin(now * 2.4))] for s in (1, -1)}
    back = {s: [sh[s], sh[s] + (s * .14, .10, -.02), sh[s] + (s * .26, .22, .06 + .05 * math.sin(step * 2 + s))] for s in (1, -1)}
    ear = [sh[-1], sh[-1] + (-.15, -.14, -.05), sh[-1] + (-.155, -.215, .20)]
    salute = [sh[1], sh[1] + (.19, -.10, .10), sh[1] + (.03, -.285, .375)]
    talk = [sh[1], sh[1] + (.13, -.10, -.06), sh[1] + (.22, -.24, .03 + .05 * loud)]
    firm = [sh[1], sh[1] + (.17, -.02, -.10), sh[1] + (.03, -.17, -.22)]                                    # wing on the hip
    k = lambda a, b, w: [(np.array(p) * (1 - w) + np.array(q) * w) for p, q in zip(a, b)]  # noqa: E731
    left = k(down[1], talk, key([(2.2, 0), (2.5, .5), (3.2, .9), (4.4, .4), (10.7, 0), (11.0, 1), (12.0, .6), (12.2, 0)], now))
    left = k(left, salute, key([(12.1, 0), (12.3, 1), (12.75, 1), (12.95, 0)], now))
    left = k(left, back[1], go)
    left = k(left, firm, key([(25, 0), (25.3, 1)], now))
    x.reach("wing.L", left, under=(-1, .2, 0))
    call = float(key([(12.9, 1), (13.1, 0), (24.9, 0), (25.3, 1)], now))
    right = k(k(down[-1], back[-1], go), ear, call)
    p = x.reach("wing.R", right, under=(1, 0, 0))
    hold(things["pip_phone"], x, p[-1] * .6 + p[-2] * .4 + np.array((.022, -.035 - .035 * call, .035 + .03 * call)), (key([(12.9, 0), (13.2, -50), (21.9, -50), (25, 0)], now), 10 * call, 125 * call + 20))
    # coins jump out of the bag, hang in the stopped time, then finish their fall
    clock = t if t < STOP else STOP if t < GO else STOP + t - GO
    still = (t - STOP) * (STOP < t < GO) + (GO - STOP) * (t >= GO)
    for i, c in enumerate(things["coins"]):
        r = np.random.default_rng(i + 3)
        q = clock - (13.12 + i * .07)
        if q <= 0 or t >= 25.35:
            c.location = (0, 0, -3)
            continue
        side, drift, away, up = r.uniform(-.06, .10), r.uniform(-.25, .55), r.uniform(0, .25), r.uniform(1.5, 2.5)
        land = (up + math.sqrt(up ** 2 + 4 * 2.3 * .385)) / 4.6                # when it reaches the floor
        f = min(q, land)
        c.location = (-.141 + side + (.35 + drift) * f, -.42 - away * f - .05 * (i % 3), .42 + up * f - 2.3 * f * f)
        c.rotation_euler = (f * 7 + i + .10 * still, f * 4 + i * 2, i * 1.3 + .25 * still) if q < land else (math.pi / 2, 0, i)

def miso(x, t, sp, things):
    K = MISO
    loud = speak(x, sp, "miso", t, key(K["lids"], t), 0, key(K["gaze"], t), .5)
    h = key(K["head"], t)
    x.place((.72, .42, .285), -6, .86)
    x.turn("body", 0, 0, 0, scale=(1, 1, 1 + .008 * math.sin(t * 2)))
    x.turn("chest", 2 * math.sin(t * 2), 0, h[2] * .15)
    x.turn("head", h[0] - 3 * loud, h[1], h[2] * .85)
    f = blink(t, [11.0, 14.35, 16.2, 19.4, 22.5])
    x.turn("ear.L", 0, 16 * f, 0); x.turn("ear.R", 0, -10 * blink(t, [2.6, 16.3, 20.9]), 0)
    u = np.linspace(0, 1, 7)
    tail = rig.trio.INFO.get("tail_keys") or [(.10, .24, .10), (.26, .24, .06), (.40, .10, .0), (.44, -.02, -.10), (.43, -.06, -.20), (.38, -.10, -.24), (.33, -.12, -.20)]
    x.reach("tail", [np.array(p) + (.10 * k * k * math.sin(t * 1.9 - k * 1.5), 0, .02 * k * math.sin(t * 2.3)) for k, p in zip(u, tail)])      # hangs over the seat, tip swinging
    press = max(pop(t, STOP - .22, .2) * (1 - pop(t, STOP + .22, .3)) if t < 16 else 0, pop(t, GO - .20, .18) * (1 - pop(t, GO + .15, .25)) if t > 20 else 0)
    show = float(key([(15.2, 0), (15.6, 1), (16.3, 1), (16.8, .7), (17.6, .9), (18.1, 0), (19.9, 0), (20.3, 1), (21.2, 1), (21.5, 0)], t))
    rest = [(.090, -.115, .42), (.086, -.150, .27), (.082, -.185, .12), (.082, -.235, .035)]
    tap = [(.090, -.115, .42), (.17, -.25, .38), (.12, -.345, .46), (.035, -.335, .535)]
    out = [(.090, -.115, .42), (.20, -.24, .42), (.25, -.34, .52), (.24, -.40, .62 + .03 * math.sin(t * 5))]
    k = lambda a, b, w: [np.array(p) * (1 - w) + np.array(q) * w for p, q in zip(a, b)]  # noqa: E731
    w = max(press, show)
    x.reach("leg.L", k(k(rest, out, show), tap, press), under=((0, 1, 0), (0, 1 - w * 1.0, w * .9 + .01)) if press <= show else ((0, 1, 0), (0, .5, 1)))
    d = .012 * press
    x.turn("watch", 3 * math.sin(t * 2.2) - 4 * press, 0, 0, shift=(0, d, 0))


def light_mood(lights, t):
    """While time stands still the room turns blue and only Miso keeps the warm light."""
    k = float(key([(STOP, 0), (STOP + .14, 1), (GO, 1), (GO + .16, 0)], t))
    for o, (power, colour), (p2, c2) in zip(lights["normal"], [(92, "#FFE6C8"), (24, "#BFD8FF"), (62, "#FFC27E"), (40, "#9DB8FF")], [(24, "#6FA3FF"), (18, "#7FB0FF"), (34, "#5E8CFF"), (40, "#86A8FF")]):
        o.data.energy = power + (p2 - power) * k
        o.data.color = lin(colour) * (1 - k) + lin(c2) * k
    lights["spot"].data.energy = 46 * k
    stage.sky("#8FA6C8" if k < .5 else "#3E64C8", .28)


lin = stage.lin


def build(voices, actors, size, samples, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sp = Speech(voices, LINES)
    cam = stage.camera(size, samples, threads)
    a = {k: rig.Actor.load(actors / f"{k}.blend") for k in ("pip", "otto", "miso")}
    a["otto"].wear("boss"); a["otto"].place((DEN, 0, 0), 0, 1.0)
    room, lights = group("home", stage.home)
    hide, _ = group("den", stage.den)
    th = {"moustache": a["otto"].part("moustache")}
    th["moustache_at"] = th["moustache"].location.copy()
    c1, th_ = group("in home", lambda: dict(pip_phone=stage.phone("#E8483F", "#8FD9FF", 1.2), coins=[stage.coin() for _ in range(9)]))
    c2, th2 = group("in den", lambda: dict(otto_phone=stage.phone("#23252E", "#8FD9FF", 1.35), phone_r=stage.phone("#F1C24B", "#B9F0FF", 1.25), phone_l=stage.phone("#2E7D5B", "#B9F0FF", 1.25)))
    th |= th_ | th2
    show = {"home": [room, c1], "den": [hide, c2]}
    for o in bpy.context.scene.collection.children:
        for who, x in a.items():
            if x.arm.name in o.objects:
                show["den" if who == "otto" else "home"].append(o)

    def at(t):
        t = sp.plan(t)
        place = film(cam, SHOTS, t, END)
        for k, cols in show.items():
            for c in cols:
                c.hide_render = k != place
        if place == "den":
            otto(a["otto"], t, sp, th)
            stage.sky("#6B6FA8", .22)
        else:
            pip(a["pip"], t, sp, th); miso(a["miso"], t, sp, th)
            light_mood(lights, t)
        bpy.context.view_layer.update()
    return at, sp.real(END)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("what", choices=["still", "clip"])
    a.add_argument("--voices", type=Path, required=True)
    a.add_argument("--actors", type=Path, default=Path(__file__).resolve().parents[2] / "assets/actors")
    a.add_argument("--out", type=Path, default=Path("out"))
    a.add_argument("--at", type=float, nargs="*", default=[1.0])
    a.add_argument("--fps", type=int, default=12)
    a.add_argument("--size", type=int, nargs=2, default=(540, 960))
    a.add_argument("--samples", type=int, default=16)
    a.add_argument("--threads", type=int, default=0, help="processor cores to use, 0 for all")
    a.add_argument("--part", type=int, nargs=2, default=(0, 1), help="render every n-th frame starting at i, to share the work")
    a = a.parse_args()
    at, end = build(a.voices, a.actors, a.size, a.samples, a.threads)
    folder = a.out / "frames" if a.what == "clip" else a.out
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(t, folder / f"at_{t:05.2f}.png") for t in a.at] if a.what == "still" else [(i / a.fps, folder / f"{i:04d}.png") for i in range(int(end * a.fps))][a.part[0]::a.part[1]]
    for t, f in jobs:
        if a.what == "clip" and f.exists():
            continue
        t0 = time.time()
        at(t)
        bpy.context.scene.render.filepath = str(f.resolve())
        bpy.ops.render.render(write_still=True)
        print(f"frame {f.stem} in {time.time() - t0:.1f} s", flush=True)


if __name__ == "__main__":
    main()
