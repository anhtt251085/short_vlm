"""Story 2, "Wink is calling": a crying Wink begs for money on the phone, while Wink sits right behind Wub. Oz has copied the voice.

  python story_voice.py still --voices DIR --out out --at 1.0 5.5 16
  python story_voice.py clip  --voices DIR --out out --fps 12

Times hang on the spoken lines: S("b1") is when line b1 starts, E("b1") when it ends. Move a pause and everything follows.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import rig  # noqa: E402
import stage  # noqa: E402
from stage import DEN, Speech, blink, group, hold, key, pop  # noqa: E402

# The silence before each line, in seconds
PAUSES = {"a1": .30, "a2": .22, "b1": .28, "b2": .20, "c1": .22, "c2": .18, "c3": .15, "d1": .25, "d2": .22, "d3": .12, "e1": .50, "f1": .15, "f2": .12, "f3": 1.05, "g1": 1.35, "g2": .28,
          "h1": .50, "h2": .20, "i1": .75, "i2": .25, "j1": .50, "j2": .35, "k1": .45, "k2": .22, "l1": .40, "m1": .65, "n1": .25, "m2": .25, "n2": .20, "m3": .40, "o1": .55, "p1": .45, "p2": .20,
          "q1": .65, "r1": 1.85, "s1": .30, "u1": .75, "v1": .30, "v2": .35, "v3": .22, "w1": .35, "x1": .55, "y1": .45, "y2": .12, "aa1": .40, "z1": .65}
LINES = stage.planned("voice", PAUSES, {"s1": 26, "x1": 29})                # the film was drawn when Oz was called Otto
S = lambda k, d=0.0: LINES[k][0] + d  # noqa: E731
E = lambda k, d=0.0: sum(LINES[k]) + d  # noqa: E731
END = E("z1", 2.3)

# When the picture cuts
SIDE, PIG, BEHIND, FREEZE, WAVE, WHO = S("c1", -.10), S("d1", -.10), S("e1", -.25), S("f3", -.50), E("f3", .18), S("g1", -.15)
TRICK, PROUD, MINE, COLD, ASK, SPLIT = S("h1", -.35), E("h2", .22), S("i2", -.06), S("j1", -.32), S("j2", -.08), S("k1", -.28)
WORD, GUESS, HERO, CURSE, CALL, SMALL = S("l1", -.15), S("m1", -.38), S("p1", -.18), S("q1", -.38), S("r1", -.28), S("u1", -.42)
MUM, WASH, SORRY, DRY, LOUD, HEARD, LAST = S("v2", -.22), S("v3", -.10), S("w1", -.20), S("x1", -.32), S("y1", -.22), S("aa1", -.25), S("z1", -.42)

TIPS = [(.15, E("a2", .15), "Wink is calling..."), (E("z1", .30), END, "Pick a family secret word. Don't post it!")]
CUES = [(0, "open"), (SIDE, "cut"), (S("d2"), "coin"), (S("d3"), "coin"), (S("d3", .4), "coin"), (E("f2", .12), "freeze"), (WAVE + .15, "pop"), (TRICK, "shock"), (PROUD - .05, "glitch"), (MINE, "cut"), (SPLIT, "cut"),
        (WORD, "cut"), (GUESS, "glitch"), (HERO, "joy"), (E("p2", .02), "beep"), (CURSE, "sad"), (S("r1", -1.65), "ring"), (S("r1", -.85), "ring"), (SMALL, "shock"), (MUM, "pop"), (SORRY, "cut"), (E("w1"), "sad"),
        (S("y2"), "joy"), (HEARD, "pop"), (E("z1", .25), "big")]
MOODS = [(0, 0), (SPLIT, 1), (HERO, 2), (CURSE, 1), (S("s1"), 0), (MUM, 2), (LAST, 1)]                    # 0 trouble, 1 calm, 2 bright
SILENT = [(E("f2", .10), TRICK - .05), (S("r1", -1.7), S("r1", -.1))]                                 # no music: something is wrong here
PLACES = []

CHAT = (("home", (.05, -2.06, .98), (.08, -1.95, .98), (.20, 0, .88), (.20, 0, .88), 50, 4.0), ("den", (-.05, -2.12, .96), (-.04, -1.96, .96), (-.06, 0, .85), (-.05, 0, .85), 50, 3.2))
# start, then: set, camera from, to, look at from, to, lens, f-stop. Two of them make a split screen.
SHOTS = [
    (0.0, ("home", (-.17, -2.45, .94), (-.15, -2.28, .94), (-.11, 0, .84), (-.09, 0, .85), 50, 2.0)),             # a cry for help
    (SIDE, ("home", (.36, -2.50, .82), (.26, -2.20, .84), (-.17, 0, .80), (-.17, 0, .82), 50, 2.0)),
    (PIG, ("home", (-.20, -2.85, .72), (-.14, -2.55, .76), (-.08, 0, .70), (-.08, 0, .70), 50, 2.4)),                 # the savings
    (BEHIND, ("home", (.36, -3.35, 1.02), (.34, -3.15, 1.00), (.28, .1, .74), (.29, .1, .75), 42, 4.5)),            # who sits there?
    (FREEZE, ("home", (-.17, -2.45, .92), (-.11, -2.12, .93), (-.13, 0, .84), (-.07, 0, .85), 50, 2.0)),
    (WAVE, ("home", (.54, -1.30, .94), (.55, -1.24, .94), (.72, .20, .90), (.72, .20, .90), 46, 2.4)),             # hello
    (WHO, ("home", (-.02, -2.90, .96), (.02, -2.60, .96), (.10, 0, .83), (.11, 0, .84), 50, 3.6)),
    (TRICK, ("den", (.10, -2.15, .98), (.11, -1.95, .98), (.11, 0, .93), (.12, 0, .93), 50, 2.0)),                  # the other end of the line
    (PROUD, ("den", (.04, -2.45, .98), (-.20, -3.70, 1.08), (.03, 0, .92), (-.10, 0, .88), 42, 3.6)),
    (MINE, ("den", (.28, -1.85, .70), (.22, -1.55, .74), (.13, 0, .86), (.13, 0, .88), 46, 2.2)),
    (COLD, ("home", (.54, -1.45, .96), (.58, -1.22, .96), (.72, .20, .92), (.72, .20, .93), 50, 2.2)),             # Miso understands
    (ASK, ("home", (.34, -3.00, .98), (.31, -2.75, .98), (.27, .1, .80), (.28, .1, .81), 46, 4.0)),
    (SPLIT, *CHAT),
    (WORD, ("den", (.14, -1.95, .96), (.14, -1.50, .97), (.13, 0, .92), (.13, 0, .92), 50, 2.0)),
    (GUESS, *CHAT),
    (HERO, ("home", (-.42, -2.35, .58), (-.34, -2.00, .62), (-.15, 0, .80), (-.13, 0, .82), 46, 2.4)),              # goodbye
    (CURSE, ("den", (.05, -3.55, 1.02), (.02, -3.25, 1.02), (.04, 0, .90), (.03, 0, .90), 42, 4.0)),
    (CALL, ("den", (.03, -2.65, .96), (.04, -2.35, .97), (.02, 0, .88), (.03, 0, .88), 50, 2.2)),                   # another call
    (SMALL, ("den", (.06, -2.35, 1.44), (.06, -2.10, 1.40), (.03, 0, .78), (.04, 0, .78), 46, 2.4)),
    (MUM, ("home", (.28, -2.45, .98), (.38, -2.05, .98), (.38, .1, .84), (.43, .1, .87), 46, 3.4)),                 # the other end of this one
    (WASH, ("home", (.48, -1.55, .96), (.52, -1.40, .96), (.64, .15, .93), (.65, .15, .93), 50, 2.4)),
    (SORRY, ("den", (.04, -2.90, 1.62), (.05, -2.70, 1.58), (.06, 0, .68), (.06, 0, .66), 46, 3.4)),
    (DRY, ("home", (.50, -1.75, 1.00), (.53, -1.55, 1.00), (.68, .20, .93), (.69, .20, .93), 50, 2.2)),
    (LOUD, ("home", (-.20, -2.45, .74), (-.12, -2.15, .78), (.00, 0, .72), (.00, 0, .76), 50, 2.4)),                # a well kept secret
    (HEARD, ("den", (.14, -2.35, .92), (.12, -2.12, .92), (.03, 0, .87), (.03, 0, .87), 50, 2.0)),
    (LAST, ("home", (.30, -3.30, .98), (.32, -2.98, .99), (.28, .1, .80), (.29, .1, .82), 42, 4.0)),
]


def blinks(seed, *extra):
    r, t, out = np.random.default_rng(seed), 1.6, list(extra)
    while t < END:
        out.append(t); t += r.uniform(2.1, 3.9)
    return out


BLINK = {"otto": blinks(1, PROUD + .3), "pip": [b for b in blinks(2, E("f3", -.05)) if all(not -.2 < b - S(k) < .7 for k in ("a1", "c3", "d2", "d3", "f3", "p2", "y2"))], "miso": blinks(3, WAVE + .55, S("o1", -.25), E("z1", .9))}
COPIED = [(S("h1", -.15), E("h2", .1)), *[(S(k, -.12), E(k, .12)) for k in ("m1", "m2", "m3")]]           # when the machine speaks for Otto


# ---- acting. Bones: nod, tilt, yaw.
def step(*keys):
    """Keys with cuts: [(start of shot, [(time, value), ...]), ...]; nothing eases across a cut."""
    out = []
    for i, (t0, ks) in enumerate(keys):
        if out:
            out = [(min(t, t0 - .003), v) for t, v in out] + [(t0 - .002, out[-1][1])]
        out += [(t0, ks[0][1]), *[(max(t, t0 + .001), v) for t, v in ks]]
    return out


N = (0, 0, 0)
PIP = dict(
    at=step((0, [(0, (-.04, -.05, 0))]), (BEHIND, [(BEHIND, (-.16, -.05, 0))]), (FREEZE, [(0, (-.08, -.05, 0))]), (WHO, [(0, (-.06, -.05, 6))]), (COLD, [(0, (-.12, 0, 16))]), (SPLIT, [(0, (-.06, 0, 4))]),
            (HERO, [(0, (-.04, -.05, 0))]), (MUM, [(0, (.10, .18, 24))]), (DRY, [(0, (-.04, -.05, 0))]), (LAST, [(0, (-.14, -.02, 4))])),
    head=step((0, [(0, (6, 2, 0)), (S("a1", .05), (6, 2, 0)), (S("a1", .22), (-14, -5, -4)), (S("a1", .9), (-6, 5, 2)), (S("a2"), (-7, -6, -2)), (S("b1"), (2, -7, 2)), (E("b2"), (-4, 7, 3))]), (SIDE, [(0, (0, 4, 10)), (S("c2"), (3, -6, 6)), (S("c3"), (-6, 5, 8))]),
              (PIG, [(0, (8, 6, 6)), (E("d1"), (10, 8, 6)), (S("d2"), (-6, -4, 0)), (S("d3", .1), (-9, 3, 0)), (E("d3"), (-3, 0, 0))]),
              (BEHIND, [(0, (4, 4, -8)), (S("f1"), (6, -6, -14)), (S("f1", .35), (4, 6, -12)), (S("f2"), (2, -5, -8)), (S("f2", .5), (-4, 5, -4)), (E("f2"), (-2, 0, 0)), (E("f2", .30), (-2, 0, 0))]),
              (FREEZE, [(0, N), (S("f3", -.1), N), (E("f3"), (0, 6, 16)), (WAVE, (-2, 8, 34))]),
              (WHO, [(0, (4, -6, 34)), (S("g1", .3), (4, -6, 32)), (S("g1", .8), (16, 4, -12)), (S("g2"), (16, 6, -14)), (S("g2", .7), (4, -7, 2)), (E("g2"), (2, -8, 4))]),
              (COLD, [(0, (0, 0, 28)), (E("j2"), (4, 4, 28))]), (SPLIT, [(0, (2, 8, -4)), (E("k1"), (-2, -8, 2)), (S("k2", .5), (4, 8, -2)), (GUESS, (0, 0, -2)), (S("m1", .4), (-4, 10, -4)), (S("n1"), (0, -4, 4)), (S("n1", .25), (6, 4, -8)),
                                                                                 (S("m2", .2), (-4, -10, -2)), (S("n2"), (0, 4, 6)), (S("n2", .25), (6, -4, -8)), (S("m3", .3), (-8, 8, 0)), (S("o1"), (0, 6, 26)), (E("o1"), (0, 4, 30))]),
              (HERO, [(0, (6, 0, 0)), (S("p1", .2), (-2, -5, 0)), (S("p2"), (10, 0, 0)), (E("p2"), (3, 5, 0))]), (MUM, [(0, (0, 8, 8)), (S("v3"), (-6, 10, -10)), (E("v3"), (2, 10, -12))]),
              (LOUD, [(0, (4, 8, 0)), (S("y1", .5), (0, -7, 2)), (S("y2"), (-10, 0, 0)), (S("y2", .6), (-4, 5, 0)), (E("y2"), (0, 6, 0))]), (LAST, [(0, (-4, 7, 0)), (S("z1", .2), (-2, 7, 0)), (E("z1"), (2, -4, 30))])),
    lids=step((0, [(0, 0), (S("a1", .05), 0), (S("a1", .25), 30), (S("a2"), 20), (S("b1"), 14)]), (SIDE, [(0, 8), (S("c2"), 14), (S("c3"), 24)]), (PIG, [(0, 4), (S("d2"), 14)]), (BEHIND, [(0, 2), (S("f2"), -4), (E("f2"), 4), (E("f2", .25), 12)]), (FREEZE, [(0, 8), (E("f3"), 16)]),
              (WHO, [(0, 18), (S("g2"), 10), (E("g2"), 18)]), (COLD, [(0, 12)]), (SPLIT, [(0, -4), (S("k2"), -8), (GUESS, -4)]), (HERO, [(0, -15)]), (MUM, [(0, 2)]), (LOUD, [(0, 2), (S("y2"), 12)]), (LAST, [(0, 2), (E("z1"), 14)])),
    worry=step((0, [(0, 0), (S("a1", .05), 0), (S("a1", .3), 14), (S("b2"), 20)]), (SIDE, [(0, 18), (S("c3"), 28)]), (PIG, [(0, 14), (S("d2"), -4), (S("d3"), -12)]), (BEHIND, [(0, -4), (S("f1"), -14), (E("f2"), -6), (E("f2", .3), 2)]), (FREEZE, [(0, 2), (E("f3"), 12)]),
               (WHO, [(0, 14), (E("g2"), 18)]), (COLD, [(0, 12), (E("j2"), 0)]), (SPLIT, [(0, 2), (S("n1"), -8)]), (HERO, [(0, -22)]), (MUM, [(0, 4)]), (LOUD, [(0, 0)]), (LAST, [(0, 0), (E("z1"), 14)])),
    brow=step((0, [(0, .2), (S("a1", .05), .2), (S("a1", .22), 1)]), (PIG, [(0, .3), (S("d2"), .8)]), (BEHIND, [(0, 0), (E("f2", .2), .8)]), (FREEZE, [(0, .6), (E("f3"), 1)]), (WHO, [(0, 1)]), (COLD, [(0, .8)]), (SPLIT, [(0, .7), (S("n1"), .2), (S("m2"), .6), (S("n2"), .1), (S("m3"), .8)]),
              (HERO, [(0, 0)]), (MUM, [(0, .8)]), (LOUD, [(0, .8), (S("y2"), 1)]), (LAST, [(0, .8), (E("z1"), 1)])),
    gaze=step((0, [(0, (-8, 2)), (S("a2"), (6, 4)), (S("b1"), (-10, 0))]), (SIDE, [(0, (10, 0)), (S("c2"), (-6, -4)), (S("c3"), (8, 2))]), (PIG, [(0, (10, -16)), (E("d1"), (10, -16)), (S("d2"), (0, 2))]),
              (BEHIND, [(0, (-6, -4)), (S("f2"), (0, 0)), (E("f2", .2), (0, 2))]), (FREEZE, [(0, (0, 0)), (S("f3"), (0, 0)), (E("f3"), (24, 2)), (WAVE, (22, 2))]), (WHO, [(0, (22, 4)), (S("g1", .5), (16, 2)), (S("g1", .8), (-10, -12)), (S("g2", .3), (-10, -12)), (S("g2", .7), (0, 0))]),
              (COLD, [(0, (16, 6))]), (SPLIT, [(0, (4, 2)), (E("k1"), (-8, 0)), (GUESS, (0, 4)), (S("m2"), (4, 6)), (S("m3"), (0, 8)), (S("o1"), (18, 2))]), (HERO, [(0, (0, 0))]), (MUM, [(0, (12, 6)), (S("v3"), (-2, 0))]),
              (LOUD, [(0, (-4, 0)), (S("y2"), (0, 2))]), (LAST, [(0, (0, 2)), (S("z1", .3), (0, 2)), (E("z1"), (18, 2))])),
    right=[(0, "ear"), (S("g1", .45), "ear"), (S("g1", .9), "look"), (COLD - .01, "look"), (COLD, "low"), (SPLIT - .01, "low"), (SPLIT, "ear"), (S("p2", -.15), "ear"), (S("p2", .05), "high"), (E("p2", .1), "look"), (MUM - .01, "look"), (MUM, "down"), (LOUD - .01, "down"), (LOUD, "low")],
    left=[(0, "down"), (S("b1"), "talk"), (S("b2"), "chest"), (PIG - .01, "chest"), (PIG, "hug"), (BEHIND - .01, "hug"), (BEHIND, "talk"), (S("f1", -.05), "down"), (S("f1", .2), "shoo"), (S("f1", .5), "talk"), (S("f1", .8), "shoo"), (S("f2", .2), "chest"), (WHO, "chest"),
          (E("g2"), "talk"), (SPLIT, "down"), (S("n1"), "hip"), (HERO, "hip"), (MUM - .01, "hip"), (MUM, "offer"), (DRY - .01, "offer"), (DRY, "hug"), (LAST - .01, "hug"), (LAST, "hug")],
    hops=[S("a1", .06), S("c3", .05), S("d2", .1), S("d3", .15), S("p2", .05), S("y2", .05)])

OTTO = dict(
    head=step((0, [(0, N)]), (TRICK, [(0, (2, 10, -6)), (S("h1", .6), (-4, -10, 4)), (S("h2"), (-2, 12, 0)), (E("h2"), (4, -8, 0))]), (PROUD, [(0, N), (PROUD + .3, (6, 0, 0)), (S("i1", .3), (-6, 5, -6)), (E("i1"), (-3, -6, 8))]),
              (MINE, [(0, (8, 4, 0)), (S("i2", .5), (4, -5, 0)), (E("i2"), (-4, 0, 0))]), (SPLIT, [(0, (2, 6, -8)), (S("k1", .8), (4, 9, -10)), (S("k2", .6), (2, 6, -8))]), (WORD, [(0, (-6, 0, 0)), (S("l1", .3), (4, 5, 4)), (S("l1", .6), (4, -6, -4)), (E("l1"), (-2, 0, 0))]),
              (GUESS, [(0, (4, 0, 10)), (S("m1"), (6, 6, 6)), (S("m1", .6), (-2, -4, -6)), (S("n1", .2), (8, 0, 0)), (S("m2"), (-2, 8, 8)), (E("m2"), (2, 8, 0)), (S("n2", .2), (10, -4, 0)), (S("m3"), (-4, -10, -6)), (E("m3"), (-8, -6, 0)), (S("o1", .3), (2, 4, 0))]),
              (CURSE, [(0, (8, 0, 0)), (S("q1", .1), (-12, 0, 0)), (S("q1", .6), (-4, 7, 6)), (E("q1"), (10, -4, 0)), (S("r1", -1.1), (12, -4, 0)), (S("r1", -.8), (0, 5, -24))]), (CALL, [(0, (4, -5, -6)), (E("r1"), (2, 4, 0)), (S("s1", .2), (-10, 0, 0)), (E("s1"), (-8, 2, 0))]),
              (SMALL, [(0, (-8, 0, 0)), (S("u1"), (4, 6, 0)), (S("v1"), (-4, 0, 0)), (E("v1"), (10, -5, 0))]), (SORRY, [(0, (4, 0, 0)), (S("w1", .3), (16, 0, 0)), (S("w1", .6), (4, 4, 0)), (S("w1", 1.0), (16, 0, 0)), (E("w1"), (10, -4, 0))]),
              (HEARD, [(0, (6, 9, -8)), (S("aa1", .3), (-4, -5, 4)), (E("aa1"), (4, 8, 0))])),
    bulb=step((0, [(0, N)]), (TRICK, [(0, (0, 5, 0)), (S("h2"), (0, -7, 0))]), (PROUD, [(0, N), (S("i1", .3), (-6, -4, 0)), (E("i1"), (3, 6, 0))]), (MINE, [(0, (5, 0, 0)), (E("i2"), (-6, 0, 0))]), (SPLIT, [(0, (0, 4, 0))]), (WORD, [(0, (-9, 0, 0)), (S("l1", .4), (6, 4, 0))]),
              (GUESS, [(0, (0, -3, 0)), (S("m2"), (0, 6, 0)), (S("m3"), (0, -7, 0))]), (CURSE, [(0, (8, 0, 0)), (S("q1", .15), (-10, 0, 0)), (E("q1"), (9, 3, 0))]), (CALL, [(0, (0, 4, 0)), (S("s1", .2), (-10, 0, 0))]), (SMALL, [(0, (5, 0, 0)), (E("v1"), (9, 4, 0))]), (SORRY, [(0, (10, 0, 0))]),
              (HEARD, [(0, (0, 5, 0)), (E("aa1"), (0, -5, 0))])),
    lids=step((0, [(0, 10)]), (TRICK, [(0, 20), (S("h2"), 4)]), (PROUD, [(0, 2), (S("i1"), 12), (E("i1"), -2)]), (MINE, [(0, -4)]), (SPLIT, [(0, 4)]), (WORD, [(0, 34)]), (GUESS, [(0, 22), (S("n1"), 28), (S("m2"), 16), (S("n2"), 30), (S("m3"), 22)]),
              (CURSE, [(0, 30), (S("q1", .5), 4), (S("r1", -1.1), 6), (S("r1", -.8), 18)]), (CALL, [(0, 0), (S("s1"), 0), (S("s1", .25), 34)]), (SMALL, [(0, 30)]), (SORRY, [(0, 22)]), (HEARD, [(0, 2), (S("aa1", .3), 22)])),
    worry=step((0, [(0, 0)]), (TRICK, [(0, 8)]), (PROUD, [(0, -6)]), (MINE, [(0, -14)]), (SPLIT, [(0, -4)]), (WORD, [(0, 12)]), (GUESS, [(0, 14)]), (CURSE, [(0, 4), (S("q1", .1), -16), (S("r1", -1), 8)]), (CALL, [(0, -6), (S("s1", .2), 14)]), (SMALL, [(0, 24)]), (SORRY, [(0, 28)]), (HEARD, [(0, -8)])),
    smile=step((0, [(0, .5)]), (TRICK, [(0, .9)]), (PROUD, [(0, .8)]), (MINE, [(0, 1)]), (SPLIT, [(0, .7)]), (WORD, [(0, -.5)]), (GUESS, [(0, .3), (S("n1", .2), -.5), (S("m2"), .5), (S("n2", .2), -.6), (S("m3"), .6), (S("o1"), .3)]), (CURSE, [(0, -.6)]), (CALL, [(0, -.3), (S("s1", .2), -.7)]), (SMALL, [(0, -.7)]), (SORRY, [(0, -.9)]), (HEARD, [(0, 1)])),
    gaze=step((0, [(0, (0, 0))]), (TRICK, [(0, (-10, -4)), (E("h1"), (12, 2)), (S("h2"), (0, 0))]), (PROUD, [(0, (0, 0))]), (SPLIT, [(0, (-16, 0)), (S("k2"), (14, 4))]), (WORD, [(0, (0, 0)), (S("l1", .3), (-18, 2)), (S("l1", .6), (18, 2))]),
              (GUESS, [(0, (16, 6)), (S("m1", .6), (-4, 0)), (S("m2", -.1), (-16, 8)), (E("m2"), (0, 0)), (S("m3", -.2), (14, 10)), (E("m3"), (-6, 0))]), (CURSE, [(0, (0, 0)), (S("r1", -1.1), (0, -10)), (S("r1", -.8), (-26, -4))]), (CALL, [(0, (0, 4)), (S("s1", .2), (0, 0))]),
              (SMALL, [(0, (0, 10))]), (SORRY, [(0, (0, -12))]), (HEARD, [(0, (-12, 0)), (S("aa1", .2), (0, 0))])),
    front=[(0, "floor"), (TRICK - .01, "floor"), (TRICK, "wave"), (PROUD - .01, "wave"), (PROUD, "floor"), (S("i1"), "floor"), (S("i1", .4), "up"), (MINE - .01, "up"), (MINE, "point"), (SPLIT - .01, "point"), (SPLIT, "floor"), (WORD - .01, "floor"), (WORD, "up"), (GUESS - .01, "up"), (GUESS, "chin"), (S("m1", .3), "point"),
           (S("n1"), "chin"), (S("m2", .2), "point"), (S("n2"), "chin"), (S("m3", .3), "wave"), (CURSE - .01, "wave"), (CURSE, "floor"), (S("q1", .15), "up"), (E("q1"), "up"), (E("q1", .5), "floor"), (CALL, "floor"), (SMALL - .01, "floor"), (SMALL, "chin"), (SORRY - .01, "chin"), (SORRY, "floor"), (HEARD - .01, "floor"), (HEARD, "chin")],
    side=[(0, "mic"), (CURSE - .01, "mic"), (CURSE, "low"), (S("q1", .15), "high"), (E("q1"), "high"), (E("q1", .5), "low"), (CALL - .01, "low"), (CALL, "phone")],
    back=[(0, "curl"), (PROUD, "curl"), (S("i1", .4), "up"), (MINE, "up"), (SPLIT - .01, "up"), (SPLIT, "curl"), (WORD - .01, "curl"), (WORD, "up"), (GUESS - .01, "up"), (GUESS, "curl"), (S("m3"), "curl"), (S("m3", .4), "up"), (CURSE - .01, "up"), (CURSE, "curl"), (S("q1", .2), "up"), (E("q1"), "up"), (E("q1", .6), "curl")])

MISO = dict(
    head=step((0, [(0, (0, 0, -30))]), (BEHIND, [(0, (2, 4, -42)), (E("e1"), (0, -6, -42)), (S("f2"), (0, 4, -36)), (E("f2"), (0, 8, -40))]), (FREEZE, [(0, (0, 5, -30))]), (WAVE, [(0, (0, 7, -16)), (WAVE + .8, (2, 9, -14))]), (WHO, [(0, (0, 5, -34)), (S("g2"), (4, -5, -38))]),
              (COLD, [(0, (4, 0, -14)), (S("j1", .3), (6, -3, -10)), (S("j1", 1.1), (2, 3, -6)), (E("j1"), (4, 0, -6))]), (ASK, [(0, (2, 4, -36)), (S("j2", .7), (6, -4, -40))]), (SPLIT, [(0, (2, 5, -34)), (GUESS, (0, 0, -32)), (S("m1", .5), (0, -6, -30)), (S("m2", .4), (-3, 4, -26)), (S("m3", .7), (-4, -4, -14)), (S("o1"), (2, 4, -4)), (E("o1"), (3, 6, -2))]),
              (HERO, [(0, (0, 0, -34))]), (MUM, [(0, (-2, -5, -20)), (S("v2", .4), (4, 5, -18)), (S("v2", .8), (-4, -4, -16)), (S("v3", .3), (6, 5, -18)), (E("v3"), (-2, 0, -10))]), (DRY, [(0, (2, 0, -20)), (S("x1"), (0, 4, -8)), (S("x1", .9), (3, -4, -4)), (E("x1"), (1, 5, -4))]),
              (LAST, [(0, (2, 4, -42)), (S("z1", -.1), (6, 0, -36)), (S("z1", .5), (4, 0, -12)), (E("z1"), (3, 4, 0)), (E("z1", 1.2), (5, 6, 0))])),
    lids=step((0, [(0, 2)]), (BEHIND, [(0, 6), (E("f2"), 10)]), (WAVE, [(0, 4)]), (COLD, [(0, -2), (E("j1"), 2)]), (SPLIT, [(0, 4), (S("m1", .5), 8), (S("m3", .6), 12), (S("o1", -.1), -4)]), (MUM, [(0, 14), (E("v3"), 6)]), (DRY, [(0, 0)]), (LAST, [(0, 8), (S("z1"), -3), (E("z1"), -5)])),
    gaze=step((0, [(0, (-10, 0))]), (BEHIND, [(0, (-12, 0))]), (WAVE, [(0, (-8, 0))]), (COLD, [(0, (-10, -6)), (S("j1", .9), (0, 0))]), (ASK, [(0, (-12, 0))]), (SPLIT, [(0, (-12, 0)), (S("m3", .7), (-6, 2)), (S("o1"), (0, 0))]), (MUM, [(0, (-8, -4)), (E("v3"), (2, 0))]), (DRY, [(0, (-4, 0)), (S("x1"), (0, 0))]),
              (LAST, [(0, (-12, 0)), (S("z1", .5), (0, 0))])),
    paw=[(0, "rest"), (WAVE - .01, "rest"), (WAVE, "out"), (WHO - .01, "out"), (WHO, "rest"), (ASK, "rest"), (S("j2", .3), "out"), (E("j2"), "rest"), (S("v3"), "rest"), (S("v3", .3), "out"), (E("v3"), "rest")])


# ---- ways to hold an arm, in the character's own space
def lay(p):
    return rig.spline([np.array(q, float) for q in p], 24)


def flip(p):
    return [(-x, y, z) for x, y, z in p]


def pose(keys, table, t):
    """Between two named poses, eased."""
    i = max([0] + [j for j, (a, _) in enumerate(keys) if a <= t])
    if i + 1 == len(keys):
        return table[keys[i][1]]
    (a, v), (b, w) = keys[i], keys[i + 1]
    k = float(np.clip((t - a) / max(b - a, 1e-3), 0, 1)); k = k * k * (3 - 2 * k)
    return table[v] * (1 - k) + table[w] * k


LOW = [(.12, -.05, .44), (.30, -.16, .24), (.46, -.26, .11), (.58, -.32, .09), (.66, -.30, .15), (.64, -.28, .22), (.58, -.28, .21), (.585, -.28, .165)]
UP = [(.13, .00, .44), (.40, -.02, .36), (.60, -.04, .58), (.56, -.08, .86), (.64, -.08, 1.08)]
BACK_UP = [(.13, .03, .44), (.44, .10, .34), (.70, .10, .52), (.78, .04, .84), (.70, .0, 1.05)]
FRONT = {k: lay(v) for k, v in dict(floor=LOW, up=UP, wave=rig.WAVE, point=[(.12, -.05, .44), (.34, -.20, .40), (.46, -.38, .56), (.40, -.56, .74), (.34, -.66, .82)], chin=[(.12, -.05, .44), (.38, -.20, .32), (.44, -.40, .40), (.28, -.44, .50), (.15, -.36, .535)]).items()}
SIDE_ = {k: lay(flip(v)) for k, v in dict(low=LOW, high=UP, mic=[(.12, -.05, .44), (.38, -.20, .30), (.46, -.42, .36), (.30, -.50, .43), (.17, -.46, .46)], phone=[(.12, -.05, .44), (.40, -.20, .36), (.58, -.30, .56), (.52, -.32, .80), (.44, -.27, .90)]).items()}
SH = {1: np.array((.262, -.015, .625)), -1: np.array((-.262, -.015, .625))}
WING = {k: np.array([SH[1], *v]) for k, v in dict(down=[SH[1] + (.075, -.01, -.15), SH[1] + (.13, -.05, -.30)], talk=[SH[1] + (.13, -.10, -.06), SH[1] + (.22, -.24, .05)], chest=[SH[1] + (.07, -.17, -.06), SH[1] + (-.08, -.28, -.02)],
                                              hug=[SH[1] + (.10, -.20, -.13), SH[1] + (-.07, -.36, -.17)], shoo=[SH[1] + (.19, -.03, .04), SH[1] + (.33, -.06, .20)], hip=[SH[1] + (.17, -.02, -.10), SH[1] + (.03, -.17, -.22)], offer=[SH[1] + (.06, -.17, .02), (.24, -.34, .74)]).items()}
WING_R = {k: np.array([SH[-1], *v]) for k, v in dict(down=[SH[-1] + (-.075, -.01, -.15), SH[-1] + (-.13, -.05, -.30)], ear=[SH[-1] + (-.15, -.14, -.05), SH[-1] + (-.155, -.215, .20)], look=[SH[-1] + (-.08, -.18, -.06), SH[-1] + (.03, -.33, .05)],
                                                low=[SH[-1] + (-.10, -.12, -.14), SH[-1] + (-.06, -.28, -.16)], high=[SH[-1] + (-.16, -.08, .08), SH[-1] + (-.16, -.16, .34)]).items()}
PAW = {k: np.array(v) for k, v in dict(rest=[(.090, -.115, .42), (.086, -.150, .27), (.082, -.185, .12), (.082, -.235, .035)], out=[(.090, -.115, .42), (.20, -.24, .42), (.25, -.34, .52), (.24, -.40, .62)]).items()}


def speak(x, sp, who, t, lids, worry, gaze, smile=0.0, brow=0.0):
    o, r, w, loud = sp.mouth(who, t)
    x.face(open=o * (.55 + .6 * loud), round=r * min(1, loud * 3), wide=w * min(1, loud * 3) * (1 - r), blink=blink(t, BLINK[who]), lids=lids + 4 * loud, worry=worry, gaze_x=gaze[0], gaze_y=gaze[1], smile=smile * (1 - .6 * min(1, o * 2)), brow=brow)
    return loud


def otto(x, t, sp, th):
    K = OTTO
    loud = speak(x, sp, "otto", t, key(K["lids"], t), key(K["worry"], t), key(K["gaze"], t), key(K["smile"], t))
    h, b = key(K["head"], t), key(K["bulb"], t)
    small = float(key(step((0, [(0, 0)]), (SMALL, [(0, .5), (E("u1"), 1)]), (HEARD, [(0, 0)])), t))             # a child again
    shake = math.sin(t * 46) * .010 * (S("q1", .1) < t < E("q1", .2)) + math.sin(t * 52) * .006 * (SMALL < t < HEARD)
    x.squash(1 - .10 * small + .012 * math.sin(t * 2.6) + .07 * (pop(t, WORD, .18) * (1 - pop(t, WORD + .3, .3)) if WORD - .1 < t < GUESS else 0))
    x.turn("body", 0, 1.5 * math.sin(t * 2.1), 0, shift=(shake, 0, .010 * math.sin(t * 2.6)))
    x.turn("head", h[0] - 3 * loud, h[1], h[2])
    x.turn("bulb", b[0] + math.sin(t * 9) * 2.0 * loud, b[1] + 2 * math.sin(t * 2.1 - .8), 0)
    for i in range(8):
        s = .010 * math.sin(t * 2.2 + i * 1.7)
        x.reach(f"arm{i}", [np.array(p) + (0, 0, s * k / 6) for k, p in enumerate(rig.curl(i, far=.47 - .05 * small, tight=.098 + .010 * math.sin(t * 1.6 + i)))])
    tip = np.linspace(0, 1, 24)[:, None] ** 2
    far = lambda ax, ay, az: tip * np.array((ax, ay, az))  # noqa: E731
    fist = math.sin(t * 24) * .03 * (S("q1", .15) < t < E("q1", .1))
    front = pose(K["front"], FRONT, t) + far(.03 * math.sin(t * 5), 0, .02 * math.sin(t * 6.5) + .05 * loud + fist)
    x.reach("arm1", front, under=((0, 0, -1), (0, -1, 0)))
    side = pose(K["side"], SIDE_, t) + far(0, 0, .008 * math.sin(t * 5) + .012 * loud - fist)
    p6 = x.reach("arm6", side, under=((0, 0, -1), (-.6, -.6, 0)))
    up = {"up": 1.0, "curl": 0.0}
    w = float(key([(a, up[v]) for a, v in K["back"]], t))
    for arm, s in (("arm2", 1), ("arm5", -1)):
        if w > .01:
            q = lay(BACK_UP if s > 0 else flip(BACK_UP)) + far(.03 * math.sin(t * 3 + s), 0, .03 * math.sin(t * 4 + s) + fist * s)
            c = rig.resample(rig.curl(int(arm[3])), 23)
            x.reach(arm, c * (1 - w) + q * w, under=((0, 0, -1), (0, -1, 0)))
    if t < CURSE:
        hold(th["mic"], x, p6[-1] + np.array((.01, -.03, .05)), (-12, 24, 0))
    else:                                                                  # thrown away
        th["mic"].location, th["mic"].rotation_mode, th["mic"].rotation_euler = (DEN - .20, -.62, .035), "XYZ", (math.radians(90), 0, math.radians(35))
    ring = any(0 < t - S("r1", d) < .85 for d in (-1.65, -.85))
    if t < CALL:
        th["otto_phone"].rotation_mode = "XYZ"
        th["otto_phone"].location = (DEN - .45, -.02, .822 + .010 * ring * abs(math.sin(t * 60)))
        th["otto_phone"].rotation_euler = (math.radians(-14), math.radians(5 * ring * math.sin(t * 55)), math.radians(8))
    else:
        hold(th["otto_phone"], x, p6[-3] + np.array((.030, -.045, .03)), (0, 14, 52))
    on = any(a < t < b for a, b in COPIED)
    m = sp.mouth("otto", t)
    for i, o in enumerate(th["bars"]):
        o.scale = (1, 1, (.16 + 1.1 * m[3] * (.45 + .55 * abs(math.sin(t * 17 + i * 1.9))) * (1 - .09 * abs(i - 4))) if on else .05)
    for o in th["cat"][0]:
        o.hide_render = not on
    for o in th["cat"][1]:
        o.hide_render = on
    th["ears"].rotation_euler = (0, math.radians(float(key([(0, 0), (S("q1", .1), 0), (S("q1", .5), 9), (S("s1", .2), 9), (S("s1", .5), 24), (HEARD - .01, 24), (HEARD, 0)], t))), 0)


def pip(x, t, sp, th):
    K = PIP
    loud = speak(x, sp, "pip", t, key(K["lids"], t), key(K["worry"], t), key(K["gaze"], t), 0, key(K["brow"], t))
    px, py, heading = key(K["at"], t)
    jump = sum(pop(t, a, .17) * (1 - pop(t, a + .22, .18)) for a in K["hops"] if a <= t < a + .6)
    shiver = .004 * math.sin(t * 40) * (t < PIG or WHO < t < TRICK)
    x.place((px + shiver, py, .09 * jump), heading)
    h = key(K["head"], t)
    x.squash(1 + .012 * math.sin(t * 2.4) + .06 * jump)
    fret = float(key([(S("c1", .3), 0), (S("c2"), 1), (PIG - .01, 1), (PIG, 0)], t))                       # cannot stand still
    x.turn("body", 2 * math.sin(t * 1.3), 1.5 * math.sin(t * 1.7) + 4 * math.sin(t * 8) * fret, 0)
    x.turn("chest", 0, 0, h[2] * .18)
    x.turn("head", h[0] - 4 * loud, h[1], h[2] * .82)
    x.turn("tuft", 6 * math.sin(t * 3) - 14 * loud + 16 * jump, 4 * math.sin(t * 2.3), 0)
    x.turn("bag", 4 * math.sin(t * 2), 10 * jump, 0)
    for side in "LR":
        x.turn(f"foot.{side}", 0, 0, 0, shift=(0, 0, .02 * jump + .045 * fret * max(0, math.sin(t * 8) * (1 if side == "L" else -1))))
    wob = np.array([[0], [.4], [1]])
    left = pose(K["left"], WING, t) + wob * np.array((0, 0, .012 * math.sin(t * 2.4) + .04 * loud * (1 - jump)))
    x.reach("wing.L", left, under=(-1, .2, 0))
    right = pose(K["right"], WING_R, t) + wob * np.array((0, 0, .008 * math.sin(t * 2.6)))
    p = x.reach("wing.R", right, under=(1, 0, 0))
    offer = MUM <= t < DRY
    if offer:
        hold(th["pip_phone"], x, left[-1] + np.array((.03, -.03, .05)), (-14, 26, 165))
    else:
        ear = float(key([(0, 1), (S("g1", .45), 1), (S("g1", .9), 0), (SPLIT - .01, 0), (SPLIT, 1), (S("p2", -.15), 1), (E("p2"), 0)], t))
        hold(th["pip_phone"], x, p[-1] * .6 + p[-2] * .4 + np.array((.022, -.085 + .002 * ear, .045 + .02 * ear)), (-12 * (1 - ear), 10 * ear, 125 * ear + 20 + 150 * (1 - ear) * (t < LOUD)))                          # at the end its lit screen faces us: the call is still on
    g = th["pip_phone"].location
    th["shine"].location = (g[0] + .05, g[1] - .10, g[2] + .02)
    # the savings: in the wing, or on the floor beside the rug's edge
    shaken = S("d2", -.05) < t < E("d3", .1)
    if PIG <= t < BEHIND or LOUD <= t:
        rattle = math.sin(t * 30) * shaken
        hold(th["piggy"], x, (.055, -.395 + .01 * rattle, .385 + .022 * rattle), (4 + 6 * rattle, 7 + 10 * rattle, 10))
    else:
        th["piggy"].rotation_mode, th["piggy"].location, th["piggy"].rotation_euler = "XYZ", (.34, -.50, .012), (0, 0, math.radians(-16))
    for i, c in enumerate(th["coins"]):
        r = np.random.default_rng(i + 3)
        f = t - S("d2", .12 + i * .17)
        land = .72
        if f <= 0 or not PIG <= t < BEHIND:
            c.location = (0, 0, -3)
            continue
        side, up = r.uniform(-.55, .55), r.uniform(1.2, 1.9)
        c.location = (px + .06 + side * min(f, land), -.46 - .25 * min(f, land), max(.60 + up * f - 3.6 * f * f, .02))
        c.rotation_euler = (f * 7 + i, f * 5, i * 1.3) if c.location[2] > .03 else (math.pi / 2, 0, i)


def miso(x, t, sp, th):
    K = MISO
    loud = speak(x, sp, "miso", t, key(K["lids"], t), 0, key(K["gaze"], t), .5)
    h = key(K["head"], t)
    scold = MUM <= t < DRY
    x.place((.72, .42, .285 if t >= SIDE else -9), -6, .86)                # nobody sees the real Miso in the first shot
    x.turn("body", 0, 0, 0, scale=(1, 1, 1 + .008 * math.sin(t * 2)))
    x.turn("chest", 2 * math.sin(t * 2) + 5 * scold * loud, 0, h[2] * .15)
    x.turn("head", h[0] - (3 + 4 * scold) * loud, h[1], h[2] * .85)
    x.turn("ear.L", 0, 16 * blink(t, [S("e1", -.1), S("j1"), S("m3", .9), S("z1")]), 0); x.turn("ear.R", 0, -10 * blink(t, [S("f2"), S("k2"), S("o1")]), 0)
    u = np.linspace(0, 1, 7)
    tail = [(.10, .24, .10), (.26, .24, .06), (.40, .10, .0), (.44, -.02, -.10), (.43, -.06, -.20), (.38, -.10, -.24), (.33, -.12, -.20)]
    x.reach("tail", [np.array(p) + (.10 * k * k * math.sin(t * (1.9 + 1.5 * scold) - k * 1.5), 0, .02 * k * math.sin(t * 2.3)) for k, p in zip(u, tail)])
    up = float(key([(a, v == "out") for a, v in K["paw"]], t))
    wag = np.array([[0], [.2], [.6], [1]]) * np.array((.05 * math.sin((t - WAVE) * 13) if WAVE <= t < WHO else .02 * math.sin(t * 9), 0, .02 * math.sin(t * 7)))
    x.reach("leg.L", pose(K["paw"], PAW, t) + wag * up, under=((0, 1, 0), (0, 1 - up, up * .9 + .01)))
    x.turn("watch", 3 * math.sin(t * 2.2), 0, 0)


NIGHT = [(50, "#FFD8AE"), (30, "#86A9FF"), (78, "#FFAE62"), (58, "#7C9BFF")]
HOME, HIDE = ("#6E86C4", .20), ("#6B6FA8", .22)


def build(voices, actors, size, samples, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sp = Speech(voices, LINES)
    cam = stage.camera(size, samples, threads)
    a = {k: rig.Actor.load(actors / f"{k}.blend") for k in ("pip", "otto", "miso")}
    a["otto"].wear("cat"); a["otto"].place((DEN + .14, 0, 0), 0, 1.0)
    room, lights = group("home", stage.home)
    for o, (power, colour) in zip(lights["normal"], NIGHT):
        o.data.energy, o.data.color = power, stage.lin(colour)
    hide, _ = group("den", stage.den)
    c1, th = group("in home", lambda: dict(pip_phone=stage.phone("#E8483F", "#8FD9FF", 1.2), piggy=stage.piggy(), coins=[stage.coin() for _ in range(7)], shine=stage.light((0, -.4, .9), 1.1, "#9FD8FF", .10)))

    def den_things():
        stage.box((DEN - .60, .02, .17), (.58, .36, .34), "#5B4636", "wood", r=.012)
        e, bars, cat = stage.machine()
        e.location, e.rotation_euler = (DEN - .60, .02, .34), (0, 0, math.radians(12))
        return dict(machine=e, bars=bars, cat=cat, mic=stage.mic(), otto_phone=stage.phone("#23252E", "#8FD9FF", 1.25))
    c2, th2 = group("in den", den_things)
    th |= th2 | {"ears": a["otto"].part("ears")}
    show = {"home": [room, c1], "den": [hide, c2]}
    for o in bpy.context.scene.collection.children:
        for who, x in a.items():
            if x.arm.name in o.objects:
                show["den" if who == "otto" else "home"].append(o)
    act = {"home": lambda t: (pip(a["pip"], t, sp, th), miso(a["miso"], t, sp, th)), "den": lambda t: otto(a["otto"], t, sp, th)}

    def view(t, shot, k):
        def go():
            place = stage.aim(cam, shot, k)
            for name, cols in show.items():
                for c in cols:
                    c.hide_render = name != place
            act[place](t)
            stage.sky(*(HOME if place == "home" else HIDE))
            bpy.context.view_layer.update()
        return go

    def at(t):
        t = sp.plan(t)
        i = max(j for j, s in enumerate(SHOTS) if s[0] <= t + 1e-6)
        k = (t - SHOTS[i][0]) / ((SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END) - SHOTS[i][0])
        return [view(t, s, k) for s in SHOTS[i][1:]]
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
    stage.shoot(at, jobs, a.size)


if __name__ == "__main__":
    main()
