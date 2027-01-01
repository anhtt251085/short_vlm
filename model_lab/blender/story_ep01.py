"""Season 1, episode 1, "Your Package Is Holding Its Breath": Otto comes to the door with a parcel nobody ordered. Miso stops time for the first time.

How the trick comes out: the stopped moment, one clue after the other. Run it with show.py.
"""

import math

import bits
import bpy
import numpy as np
import stage
from locations import DOOR
from mathutils import Vector
from stage import pop

PAUSES = {"a1": .30, "a2": .32, "b1": .40, "c1": .35, "d1": .50, "e1": 1.35, "e2": .45, "e3": .40, "f1": .55, "g1": .85, "h1": .45, "i1": 2.55}
OTTO, PIP, MISO, TOWER = (.58, -.12, -14), (-.56, -.06, 16), (.06, .55, .372, 0), (1.13, -.34)
CUT = {}


def script(S, E):
    CUT.update(FEE=S("a2", -.16), PIP=S("b1", -.24), BACK=S("c1", -.22), WHERE=S("d1", -.30), FREEZE=E("d1", .45), STOP=S("e1", -.30), NAME=S("e2", -.28), BILL=S("e3", -.24), REAL=S("f1", -.34), GO=E("f1", .30), THANKS=S("g1", -.38), LOVE=S("h1", -.26), DOWN=E("h1", .18), DUCK=S("i1", -.40))
    c = CUT
    c.update(OPEN1=c["DOWN"] + .32, OPEN2=c["DOWN"] + .80, OPEN3=c["DOWN"] + 1.28)
    G, END = type("G", (), c), E("i1", 2.2)
    return dict(
        end=END, wear={"courier": ("cap",)}, cast={"door": ("pip", "otto", "miso")}, freeze=[(G.FREEZE, G.GO)], watch=True,
        shots=[
            (0, ("door", (.40, -3.05, .84), (.46, -2.62, .86), (.44, 0, .73), (.52, 0, .75), 50, 2.4)),             # the box cannot wait
            (G.FEE, ("door", (.61, -2.50, .92), (.66, -3.00, .74), (.64, 0, .74), (.68, 0, .58), 46, 2.8)),          # a tiny fee, and how long it is
            (G.PIP, ("door", (-.36, -2.20, .90), (-.38, -2.02, .90), (-.54, 0, .82), (-.54, 0, .83), 50, 2.4)),
            (G.BACK, ("door", (.26, -2.25, .74), (.30, -1.95, .78), (.53, 0, .77), (.50, 0, .79), 46, 2.4)),
            (G.WHERE, ("door", (.03, -4.10, .80), (.03, -3.95, .80), (.03, 0, .74), (.03, 0, .74), 42, 5.0)),        # nobody knows
            (G.STOP, ("door", (.01, -1.22, 1.04), (.03, -1.02, 1.04), (.05, .4, .99), (.05, .4, 1.00), 50, 2.2)),
            (G.NAME, ("door", (.30, -1.85, .46), (.30, -1.42, .38), (.50, -.60, .32), (.43, -.62, .265), 50, 2.6)),   # clue one
            (G.BILL, ("door", (.80, -2.20, .78), (.84, -2.15, .36), (.92, -.6, .72), (.96, -.6, .24), 46, 2.6)),    # clue two
            (G.REAL, ("door", (.03, -1.16, 1.04), (.04, -.98, 1.04), (.05, .4, .99), (.05, .4, 1.00), 50, 2.2)),
            (G.GO, ("door", (-.44, -2.60, .90), (-.46, -2.38, .92), (-.60, 0, .88), (-.60, 0, .89), 50, 2.4)),
            (G.LOVE, ("door", (.40, -2.45, .76), (.42, -2.20, .80), (.55, 0, .72), (.51, 0, .74), 50, 2.4)),
            (G.DOWN, ("door", (.74, -3.15, .74), (.75, -2.90, .76), (.76, 0, .58), (.76, 0, .62), 46, 3.4)),         # a box in a box in a box
            (G.DUCK, ("door", (1.62, -2.75, .74), (1.56, -2.58, .76), (.70, -.2, .62), (.70, -.2, .64), 50, 3.4)),
        ],
        otto=[
            (0, dict(mood="panic", to="us", front="box", side="box", phone=0, at=OTTO, nod=-4, shake=.9, hop=True)), (S("a1", .55), dict(mood="bossy", tilt=-6, nod=4, to=(-16, -12, 0))), (E("a1"), dict(to=(-8, -4, -12), mood="shock", tilt=5)),
            (G.FEE, dict(mood="sweet", to=(-6, -4, 0), front="give", tilt=-7, nod=2)), (S("a2", .55), dict(mood="sneaky", tilt=6)), (E("a2"), dict(mood="sweet", to=(6, 8, -10), nod=8, tilt=3)),
            (G.PIP, dict(mood="sweet", to="left")), (G.BACK, dict(mood="panic", to=(-22, -18, 0), nod=6, tilt=6, back=1)), (S("c1", .7), dict(mood="bossy", nod=-4, tilt=-5, shake=.5)), (E("c1"), dict(mood="greedy", nod=5)),
            (G.WHERE, dict(mood="greedy", back=0, to=(-20, -16, 0), tilt=4, nod=2)), (E("d1", .05), dict(mood="think", to=(6, 10, 12), nod=-5, tilt=-8)),
            (G.GO, dict(mood="greedy", to="left", tilt=0)), (G.LOVE, dict(mood="shock", to="left", front="hug", nod=-3, tilt=-4)), (S("h1"), dict(mood="sad", to=(-14, -10, 2), nod=5, tilt=9)), (S("h1", .7), dict(tilt=-7, mood="plead")), (E("h1"), dict(nod=10, tilt=6)),
            (G.DOWN, dict(mood="shock", at=(.43, -.12, -14), to=(20, 18, -14), front="chin", side="floor", nod=10, tilt=5, back=0)), (G.OPEN1, dict(nod=4, hop=True)), (G.OPEN2, dict(nod=0, to=(20, 18, -8), tilt=8)), (G.OPEN3, dict(nod=-4, to=(20, 18, 0), mood="panic", hop=True)),
            (G.DUCK, dict(mood="sad", to=(26, 20, 0), nod=2, tilt=6)), (S("i1", .2), dict(tilt=-5, nod=6)), (E("i1", .55), dict(mood="sulk", to=(32, 8, 0), nod=3, tilt=0)), (E("i1", 1.15), dict(mood="sad", to=(26, 8, -14), nod=12)),
        ],
        pip=[
            (0, dict(at=PIP, R="down", L="chest", phone=0, mood="unsure", to="right")), (G.PIP, dict(mood="shock", to=(26, 16, -6), nod=3, L="chest", tilt=-4)), (S("b1", .05), dict(mood="unsure", to=(18, 14, 0), tilt=6, L="talk")), (E("b1"), dict(mood="worried", tilt=-4, nod=4)),
            (G.WHERE, dict(mood="doubt", to=(20, 14, 0), tilt=-7, L="talk")), (S("d1", .9), dict(tilt=8)), (E("d1", .1), dict(mood="doubt", nod=-3, L="chest")),
            (G.GO, dict(mood="shock", to=(0, 0, 0), nod=-4, L="down", hop=True)), (G.THANKS, dict(mood="calm", R="high", phone=1, screen=1, to="screen", nod=2, tilt=-5)), (S("g1"), dict(mood="happy", to="us", tilt=5, L="hip")), (S("g1", .9), dict(mood="sly", nod=6, tilt=-4)), (E("g1"), dict(mood="happy", nod=0)),
            (G.DOWN, dict(mood="doubt", to="right", phone=0, R="down")),
        ],
        miso=[
            (0, dict(at=MISO, mood="bored", to=(0, 0, -6), nod=6)), (G.WHERE, dict(mood="bored", to=(-20, -12, -4), nod=5)), (S("d1", .5), dict(to=(20, 12, -4), tilt=4)), (G.FREEZE - .24, dict(mood="dry", to="us", nod=0, tilt=-3)),
            (S("e1", -.05), dict(mood="calm", tilt=5)), (E("e1", .05), dict(mood="dry", to=(18, 14, -8), tilt=-4)), (G.REAL, dict(mood="calm", to=(-16, -8, 0), tilt=-4)), (S("f1", .3), dict(mood="kind", to="us", tilt=5, nod=4)), (E("f1", -.05), dict(nod=0, tilt=-3)),
            (G.GO, dict(mood="dry", to="pip")),
        ],
        tips=[(.15, E("a1", .1), "Your parcel needs you. NOW!"), (S("e2", -.1), E("e2", .15), "Clue 1: no name"), (S("e3", -.05), E("e3", .2), "Clue 2: a surprise fee"), (E("i1", .45), END, "Not expecting it? Check the real app.")],
        cues=[(0, "whine"), (.10, "shock"), (G.FEE + .05, "pop"), (G.FEE + .75, "coin"), (G.PIP, "cut"), (G.BACK, "whine"), (S("c1", -.05), "tap"), (G.WHERE, "cut"), (G.FREEZE, "freeze"), (G.NAME, "tick"), (G.BILL, "tick"), (G.REAL, "tick"), (G.GO, "go"), (G.THANKS + .2, "pop"), (G.LOVE, "sad"),
              (G.OPEN1, "boing"), (G.OPEN2, "boing"), (G.OPEN3, "boing"), (G.OPEN3 + .42, "squeak"), (G.DUCK, "cut"), (E("i1", .20), "squeak"), (E("i1", .75), "big")],
        moods=[(0, 0), (G.PIP, 2), (G.BACK, 0), (G.WHERE, 2), (G.FREEZE, 1), (G.GO, 2), (G.LOVE, 1)],
        silent=[(E("d1"), G.FREEZE)],
    )


def things():
    def door():
        th = {}
        for i, (w, c) in enumerate(((.34, "#D2A06A"), (.235, "#E0B27C"), (.155, "#C98F58"))):
            th[f"box{i}"], th[f"lid{i}"] = bits.crate(w, c, label=i == 0)
        glow = stage.light((DOOR + .5, -1.5, 1.5), 0, "#FFB060", .30, aim=(DOOR + .06, .5, .9))
        return th | dict(glow=glow, bill=bits.Ribbon(.15), duck=bits.duck(), app=bits.basket())
    return {"door": door}


def act(t, c, show):
    th, G = show.th, type("G", (), CUT)
    x, pip = show.x["otto"], show.x["pip"]
    # stopped time is blue all over, and only Miso stays warm
    k = min(1, max(0, (t - G.FREEZE) / .14)) * min(1, max(0, (G.GO + .16 - t) / .16))
    v = bpy.context.scene.view_settings
    v.use_white_balance, v.white_balance_temperature, v.white_balance_tint = k > 0, 6500 - 3200 * k, 10
    th["glow"].data.energy = 30 * k
    world = lambda p: x.arm.matrix_basis @ Vector(p)  # noqa: E731
    small = [th["box1"], th["box2"], th["duck"]]
    # the parcel: in his arms it trembles and holds its breath, later it stands on the porch
    if t < G.DOWN:
        alarm = (c < 2.0) + .6 * (G.BACK < c < G.WHERE)
        breath = .5 + .5 * math.sin(c * 5)
        at = world((.02, -.555, .165)) + Vector((.010 * math.sin(c * 47) * alarm, 0, .012 * abs(math.sin(c * 31)) * alarm))
        bits.put(th["box0"], at, (0, 2.5 * math.sin(c * 41) * alarm, -14), 1.0)
        th["box0"].scale = (1 + (.03 + .04 * alarm) * breath, 1 + .03 * breath, 1 + .05 * alarm * breath)
        bits.lids(th["lid0"], .025 + .07 * breath * (.2 + alarm))
        bits.away(*small)
    else:
        land = pop(t, G.DOWN - .10, .25)
        z = .018
        bits.put(th["box0"], (DOOR + TOWER[0], TOWER[1], z + .10 * (1 - land)), (0, 0, -16))
        sizes = (.34 * .80, .235 * .80, .155 * .80)
        for i, (start, name) in enumerate(((G.OPEN1, "box1"), (G.OPEN2, "box2"), (G.OPEN3, "duck"))):
            bits.lids(th[f"lid{i}"], min(1, max(0, (t - start + .08) / .16)))
            z += sizes[i]
            k = pop(t, start, .30)
            o = th[name]
            bits.put(o, (DOOR + TOWER[0], TOWER[1], z - (1 - k) * sizes[i] * .85 + .14 * math.sin(math.pi * min(1, max(0, (t - start) / .34)))), (0, (12 if name == "duck" else 5) * math.sin((t - start) * 13) * math.exp(-2.2 * max(0, t - start)), (-10, 8, 18)[i]), max(.02, min(1, k * 1.4)))
            if k <= 0:
                bits.away(o)
    # the tiny fee gets longer and longer
    if G.FEE <= c and t < G.LOVE:
        k = min(1, max(0, (c - G.FEE - .55) / .9)); k = k * k * (3 - 2 * k)
        hand = world(x.tip["arm1"][-1]) + Vector((.0, -.035, -.045))
        n = np.linspace(0, 1, 40)
        long = .13 + 1.55 * k
        fall = np.array([(hand.x + .05 * math.sin(6 * q * k + c * 2.2) * q * k, hand.y - .02 - .05 * q * k, hand.z - long * q) for q in n])
        low = .034                                                         # what does not fit lies in a curl on the porch
        for i, p in enumerate(fall):
            if p[2] < low:
                over = low - p[2]
                fall[i] = (p[0] - .05 * math.sin(over * 9), fall[i - 1][1] - long / 40 * .8, low + .06 * abs(math.sin(over * 8)))
        th["bill"].lay(fall)
    else:
        th["bill"].lay([(0, 0, -9 - .1 * i) for i in range(4)])
    # what the real app says
    k = pop(t, G.THANKS + .22, .32) * (t < G.LOVE)
    if k > 0:
        g = th["pip_phone"].location
        bits.put(th["app"], (g[0] + .11, g[1] - .03, g[2] + .25 * k), (0, 3 * math.sin(t * 2.5), 6), max(.02, .82 * k))
    else:
        bits.away(th["app"])
