"""Season 1, episode 7, "World's Easiest Job": Otto hires everything that stands still. Pip asks three simple questions and ends up as the boss.

How the trick comes out: nobody explains it. Otto's big chair sinks a little with every question; while he plays his whole team, Pip takes
the free chair, and when Otto asks for money the office falls over. It is painted cardboard, and the window misses Pip by a hair.
Behind it is a broom closet, and Miso has been sitting there from the first picture on. Run it with show.py.
"""

import math

import bits
import bmesh
import bpy
import locations
import numpy as np
import rig
import stage
import wardrobe
from bits import away, on, put
from kit import circle, gradient, paint, rounded, text
from mathutils import Matrix, Vector
from stage import ball, box, cyl, holder, lathe, light, plate, pop, tube

PAUSES = {"a1": .95, "b1": .50, "c1": .45, "d1": .75, "e1": .45, "f1": 1.00, "g1": .60, "h1": 1.00, "i1": 3.0, "j1": .95, "k1": .60, "l1": 1.10, "l2": 2.45}
MOVES = ("otto_phone", "pip_phone")                                        # nobody needs a phone here
OFFICE = 240.0
BOSS, GUEST = (-.36, .30), (.56, -.04)                                     # the big chair behind the desk, the small one beside it
DESK, TOP = (-.36, -.30), .40                                              # the desk, and how high it is
HINGE = .98                                                                # the painted wall stands here and falls forward
WINDOW, PORTRAIT = (-.94, .22, .52, 1.96), (.30, .92, .66, 1.84)           # the two holes in it: left, right, bottom, top
CAT = (.17, 1.58, .74, -4)
LAST = (.80, 1.50)                                                         # Otto's second office, in the closet
OFFSTAGE = (2.8, .5, 0)
CUT = {}


def script(S, E):
    c = CUT
    W = lambda k, f: S(k) + (E(k) - S(k)) * f  # noqa: E731
    c |= dict(HIT=W("a1", .50), HELLO=S("b1", -.24), MONEY=S("c1", -.24), ZERO=W("c1", .52), ASK=S("d1", -.55), SHAPE=S("e1", -.28), SINK=S("e1", .25), WHO=S("f1", -.80), TEAM=S("g1", -.40), ALL=W("g1", .74), SIT=E("g1", -.10), FEE=S("h1", -.26),
              WIDE=E("h1", .14), NO=S("i1", .70), WIPE=S("i1", 1.00), CLEAN=S("j1", -.55), CALL=S("k1", -.34), NEXT=W("k1", .73), FINE=S("l1", -.70), STAMP=W("l1", .83), TIP=E("l1", .30), THUD=S("l2", -.70), END=E("l2", 2.25))
    c |= dict(R1=S("g1", -.30), R2=S("g1", .17), R3=S("g1", .58))          # the boss, the post office, the bank
    c |= dict(SKY=c["WIDE"] + .28, CREAK=c["WIDE"] + .72, FALL=c["WIDE"] + 1.45)
    c |= dict(LAND=c["FALL"] + .62)
    G = type("G", (), c)
    b, g = (*BOSS, 6), (*GUEST, -14)
    return dict(
        end=G.END, wear="boss", light="day", cast={"office": ("pip", "otto", "miso")},
        shots=[
            (0, ("office", (.08, -3.80, 1.10), (.12, -3.58, 1.10), (.10, 0, .96), (.12, 0, .95), 42, 4.0)),           # everybody is hired, the mug too
            (G.HELLO, ("office", (.50, -2.25, 1.02), (.52, -2.05, 1.00), (.53, 0, .74), (.54, 0, .75), 50, 2.6)),     # a very small chair
            (G.MONEY, ("office", (-.10, -2.90, .92), (-.12, -2.60, .94), (-.14, 0, 1.13), (-.14, 0, 1.15), 46, 3.0)),
            (G.ASK, ("office", (.44, -2.42, .82), (.46, -2.22, .84), (.50, 0, .76), (.51, 0, .78), 50, 2.8)),
            (G.SHAPE, ("office", (-.34, -2.50, .98), (-.34, -2.30, .96), (-.35, 0, .93), (-.35, 0, .91), 50, 2.8)),   # his chair has heard it too
            (G.WHO, ("office", (.16, -3.62, .98), (.15, -3.40, .98), (.13, 0, .90), (.13, 0, .90), 42, 3.6)),
            (G.TEAM, ("office", (-.04, -3.68, .92), (.04, -3.60, .94), (-.02, 0, .84), (.05, 0, .87), 42, 4.0)),       # the whole team; and a free chair
            (G.FEE, ("office", (.10, -3.85, 1.12), (.11, -3.62, 1.10), (.10, 0, .96), (.11, 0, .96), 42, 4.0)),       # the first picture again, the other way round
            (G.WIDE, ("office", (.02, -4.10, .58), (.08, -3.72, .66), (.11, 0, 1.06), (.11, 0, 1.04), 42, 6.0)),
            (G.NO, ("office", (-.22, -2.35, 1.16), (-.26, -2.12, 1.18), (-.33, 0, 1.19), (-.34, 0, 1.20), 50, 2.8)),
            (G.CLEAN, ("office", (.24, -.62, 1.56), (.23, -.44, 1.56), (.18, 1.5, 1.44), (.18, 1.5, 1.45), 50, 2.8)),
            (G.CALL, ("office", (.06, -3.75, .74), (.10, -3.60, .76), (.17, 0, .94), (.20, 0, .94), 42, 4.0)),
            (G.FINE, ("office", (.93, -1.95, 1.06), (.92, -1.78, 1.04), (.93, 1.4, .90), (.92, 1.4, .90), 42, 4.0)),         # somebody with experience
            (G.TIP, ("office", (1.00, -1.40, 1.16), (.98, -1.26, 1.16), (.99, 1.4, 1.00), (.97, 1.4, .99), 50, 3.0)),
            (G.THUD - .12, ("office", (.74, -1.95, 1.04), (.70, -1.74, 1.00), (.74, 1.4, .84), (.70, 1.4, .82), 42, 4.0)),
        ],
        pip=[
            (0, dict(at=g, phone=0, L="down", R="down", mood="happy", to=(-24, -14, 10), nod=-4, tilt=-5)), (.45, dict(tilt=4, to=(-26, -18, 2))), (S("a1"), dict(mood="unsure", to=(-20, -12, 12), nod=-3)),
            (G.HIT, dict(mood="shock", to="us", nod=-12, speed=1.8, L="up", R="up")), (G.HIT + .22, dict(nod=2, L="down", R="down")),
            (G.HELLO, dict(mood="unsure", to=(0, 0, 14), nod=-3, tilt=5, L="chest")), (S("b1", .1), dict(to="us", nod=3, tilt=-5, mood="worried", L="talk")), (S("b1", .8), dict(to=(-22, -16, 8), mood="unsure", tilt=4)),
            (G.MONEY, dict(at=OFFSTAGE)),
            (G.ASK, dict(at=g, mood="calm", to=(0, 0, -14), nod=8, tilt=-3)), (S("d1", -.05), dict(mood="happy", to=(-26, -18, 8), nod=-3, tilt=6)), (S("d1", .7), dict(mood="calm", tilt=-4, nod=4)), (E("d1", .02), dict(nod=0, to=(-22, -14, 10))),
            (G.WHO, dict(mood="doubt", to=(-10, -8, -8), nod=3, tilt=6, at=(*GUEST, -10))), (S("f1", -.10), dict(mood="calm", to=(-28, -18, -4), nod=2, tilt=-5)), (S("f1", .5), dict(tilt=4, nod=6)), (E("f1", .02), dict(mood="sly", nod=3)),
            (G.TEAM, dict(at=(1.7, .58, 0), mood="calm", to="left", nod=0, tilt=0)), (G.ALL - .30, dict(at=(.34, .60, -10), to=(-24, -18, 0), speed=.8)), (G.SIT, dict(at=(*BOSS, 4), mood="happy", to="us", speed=1.1)),
            (G.FEE, dict(at=b, mood="calm", to=(24, 16, -8), nod=5, tilt=-4)), (S("h1", .55), dict(mood="doubt", tilt=5, nod=2)), (E("h1"), dict(tilt=-3)),
            (G.WIDE, dict(at=b, mood="calm", to=(6, 4, -14), nod=8, tilt=2)), (G.SKY + .30, dict(to=(8, 8, -12), tilt=-4)), (G.CREAK + .35, dict(to=(0, 0, 12), mood="unsure", nod=-3)), (G.LAND, dict(mood="shock", to="us", nod=-2, tilt=0, speed=1.5)), (G.LAND + .55, dict(mood="calm", to=(20, 16, 0), tilt=4)), (S("i1", -.12), dict(to=(24, 16, -4), nod=5, tilt=-2)),
            (G.NO, dict(at=b, mood="calm", to="us", nod=0, tilt=-3)), (G.WIPE, dict(nod=-5, mood="brave")), (G.WIPE + .36, dict(nod=3, tilt=4, mood="happy")), (E("i1", .02), dict(mood="joy", nod=0, tilt=5)),
            (G.CLEAN, dict(at=OFFSTAGE)), (G.CALL, dict(at=b, mood="happy", to=(26, 18, -8), nod=4, tilt=-5)), (S("k1", .5), dict(tilt=4, nod=2)), (G.NEXT - .10, dict(to="us", nod=5, tilt=-3, mood="joy")), (E("k1", .15), dict(to=(22, 14, 0), nod=0)),
            (G.FINE, dict(at=OFFSTAGE)),
        ],
        otto=[
            (0, dict(at=b, phone=0, front="floor", side="floor", back=0, mood="greedy", to=(-14, -14, -12), nod=8, tilt=-5)), (.34, dict(to=(4, 6, -14), tilt=6)), (.70, dict(mood="proud", to=(22, 20, -2), nod=-4, tilt=-4)), (G.HIT, dict(nod=9, mood="greedy", tilt=5, speed=1.5)), (G.HIT + .25, dict(nod=-5, mood="proud", to="us", tilt=-6, hop=True)),
            (G.MONEY, dict(mood="greedy", to="us", nod=-5, tilt=-7, back=1)), (S("c1", .35), dict(tilt=6, nod=2)), (G.ZERO, dict(mood="smug", nod=-8, tilt=-8, to=(-8, -6, 4))), (E("c1", -.1), dict(mood="sweet", tilt=5, nod=0, to="us")),
            (G.ASK, dict(back=0)), (G.SHAPE, dict(mood="think", back=0, to=(14, 18, 8), nod=0, tilt=6)), (S("e1", .35), dict(mood="panic", to=(-12, -18, 6), tilt=-5)), (S("e1", .80), dict(mood="think", to=(6, 10, 0), tilt=4)), (E("e1", -.55), dict(mood="sweet", to="us", tilt=-6, nod=4)), (E("e1", .05), dict(mood="panic", nod=8)),
            (G.WHO, dict(mood="sweet", to=(16, 18, 14), nod=-4, tilt=-5, small=.5)), (S("f1", .35), dict(mood="panic", to=(18, 20, 16), tilt=4)), (E("f1", .05), dict(mood="think", to=(-10, -14, 10))),
            (G.TEAM, dict(at=(-.56, .36, 0), small=0, mood="bossy", to="us", nod=3, tilt=-7)), (G.R2, dict(at=(-.30, .36, 0), mood="sweet", tilt=8, nod=-3, speed=1.9)), (G.R3, dict(at=(-.02, .36, 0), mood="smug", tilt=-8, nod=4, speed=1.9)), (G.ALL, dict(at=(*GUEST, -8), mood="proud", tilt=5, nod=-6, hop=True, speed=1.1)), (E("g1", .06), dict(mood="sweet", tilt=-4, nod=3)),
            (G.FEE, dict(at=(*GUEST, -10), mood="bossy", to=(-16, -18, 10), nod=-4, tilt=4)), (S("h1", .50), dict(mood="greedy", to="us", nod=3, tilt=-5)), (S("h1", 1.1), dict(to=(-18, -20, 12), tilt=5, nod=-3)), (E("h1", -.05), dict(mood="sweet", to=(-14, -16, 12))),
            (G.WIDE, dict(mood="sweet", to=(-14, -16, 12), nod=-2, tilt=3, front="floor", side="floor")), (G.SKY + .22, dict(mood="think", to=(10, 18, 6), tilt=-5, nod=0)), (G.CREAK + .10, dict(mood="panic", to="us", nod=4, tilt=0)), (G.CREAK + .50, dict(to=(0, 0, 18), nod=-6)), (G.LAND, dict(mood="shock", to="us", nod=6, speed=1.6)), (G.LAND + .55, dict(to=(14, 20, 4), nod=-2)), (G.LAND + 1.0, dict(mood="sad", to=(-16, -16, 10), nod=6, tilt=-5)),
            (G.CLEAN, dict(at=OFFSTAGE)), (G.CALL, dict(at=(*GUEST, -10), mood="plead", to=(-18, -20, 14), nod=-3, tilt=6, small=1, front="hug", side="hug")), (S("k1", .45), dict(tilt=-6)), (G.NEXT, dict(mood="shock", to=(-6, -8, 4), tilt=3)), (G.NEXT + .42, dict(mood="sulk", to=(24, 24, 4), nod=3, tilt=5)),
            (G.FINE, dict(at=(*LAST, 0), mood="sulk", small=0, to="us", nod=5, tilt=-5, front="floor", side="floor")), (S("l1", .15), dict(mood="angry", to=(18, 20, 8), nod=0)), (G.STAMP - .25, dict(mood="proud", nod=-5, tilt=-5)), (G.STAMP, dict(nod=6, mood="proud", speed=1.6)), (G.TIP, dict(mood="smug", nod=0, tilt=5, to="us")), (G.TIP + .70, dict(to=(20, 22, 10), mood="think", tilt=-3)), (G.TIP + 1.15, dict(mood="shock", to=(8, 10, 4))),
            (G.THUD, dict(mood="shock", to=(-4, -4, -14), nod=5, speed=1.5)), (S("l2", -.10), dict(mood="sad", to="us", nod=3, tilt=-5)), (E("l2", .15), dict(to=(-6, -6, -14), nod=10, tilt=4)), (E("l2", 1.1), dict(mood="sulk", to="us", nod=5, tilt=-4)),
        ],
        miso=[
            (0, dict(mood="bored", at=CAT, to="us")), (G.WIDE, dict(mood="bored", to=(0, 0, 0), nod=3, tilt=0)), (G.LAND + .5, dict(mood="dry", nod=-2)), (G.NO, dict(at=(-2.6, 1.6, .4, 0))),
            (G.CLEAN, dict(at=CAT, mood="bored", to=(-28, -18, 8), nod=-3, tilt=-3)), (G.CLEAN + .42, dict(mood="dry", to=(26, 16, 4), tilt=4)), (S("j1", .30), dict(to="us", nod=3, tilt=-3)), (S("j1", 1.05), dict(mood="calm", to="us", tilt=5, nod=-1)), (E("j1", -.1), dict(mood="bored", nod=5)),
            (G.CALL, dict(mood="calm", to="us", nod=0, tilt=0)), (G.NEXT, dict(mood="dry", to=(16, 12, 0))), (G.FINE, dict(at=(-2.6, 1.6, .4, 0))),
        ],
        tips=[(S("h1", .15), E("h1", .9), "Clue: you pay first"), (E("l2", .50), G.END, "A real job pays you")],
        cues=[(.12, "lock", .8), (.50, "lock", .8), (G.HIT - .02, "splat"), (G.HELLO, "cut"), (G.HELLO + .1, "squeak", .5), (G.MONEY, "cut"), (S("c1", .05), "slide", .7), (G.ZERO - .05, "pop", .7), (G.ASK, "cut"), (G.ASK + .20, "pop"), (G.ASK + .38, "tap", .5), (G.SHAPE, "cut"), (E("e1", -.45), "slide"), (E("e1", .02), "squeak", .6),
              (G.WHO, "cut"), (G.WHO + .45, "tap", .6), (G.R1, "pop"), (G.R2, "pop"), (G.R3, "pop"), (G.ALL, "go", .6), (G.SIT + .46, "boing", .7), (G.FEE, "cut"), (G.FEE + .05, "slide", .6), (G.SKY, "slide"), (G.SKY + .30, "knock", .7), (G.CREAK, "creak", .9), (G.CREAK + .40, "creak"), (G.FALL - .05, "creak"), (G.FALL + .22, "rush"), (G.LAND, "open", 1.2), (G.LAND + .02, "splat", .8), (G.LAND + .48, "ting", .5),
              (G.NO, "cut"), (G.WIPE + .18, "squeak", .5), (G.CLEAN, "cut"), (G.CALL, "cut"), (G.NEXT, "ting"), (G.NEXT + .30, "step", .8), (G.FINE, "cut"), (G.STAMP, "lock"), (G.STAMP + .01, "splat", .7), (G.TIP + .85, "creak", .7), (G.TIP, "cut", .6), (G.THUD, "knock", 1.2), (G.THUD + .02, "splat", .5), (E("l2", .15), "sad", .8), (E("l2", 1.3), "big", .6)],
        moods=[(0, 2), (G.SHAPE, 0), (G.TEAM, 2), (G.FEE, 0), (G.NO, 1), (G.CALL, 2), (G.FINE, 0)],
        silent=[(G.SKY, S("i1")), (G.TIP, S("l2"))],
    )


# ------------------------------------------------------------------ the place: a broom closet, and what stands in front of it

def panel(outline, holes, depth, colour, y=0.0, finish="matt"):
    """A sheet of cardboard with holes cut into it. Outlines are lists of (x, z), seen from the front."""
    cu = bpy.data.curves.new("panel", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", depth / 2
    for p in (outline, *holes):
        s = cu.splines.new("POLY"); s.points.add(len(p) - 1)
        s.points.foreach_set("co", np.array([(a, b, 0, 1) for a, b in p], float).ravel()); s.use_cyclic_u = True
    o = bpy.data.objects.new("panel", cu); cu.materials.append(paint(colour, finish))
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = (0, y, 0), (math.radians(90), 0, 0)
    return o


def square(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def ragged(x0, x1, z0, z1, deep=.03, seed=3):
    """The edge of a hole that somebody went through."""
    r, out = np.random.default_rng(seed), []
    c = square(x0, x1, z0, z1)
    for a, b in zip(c, c[1:] + c[:1]):
        for k in np.linspace(0, 1, 9, endpoint=False):
            q = np.array(a) * (1 - k) + np.array(b) * k
            out.append(tuple(q + r.uniform(-deep, deep, 2)))
    return out


def broom(x, y, lean=0, hair="#E3B45A", stick="#B5713C"):
    """An ordinary broom, bristles down."""
    e = holder("broom", [cyl((0, 0, .80), .016, 1.10, stick, "wood"), box((0, 0, .255), (.24, .06, .05), "#C2413A", "matt", r=.012), lathe((0, 0, .03), [(.125, 0), (.118, .10), (.095, .205)], hair, "linen")])
    e.children[2].scale = (1, .34, 1)
    e.location, e.rotation_euler = (x, y, 0), (math.radians(-5), math.radians(lean), 0)
    return e


def bucket(x, y, colour, r=.17, h=.30, over=False, z=0.0):
    p = [(r * .78, 0), (r, h), (r * 1.06, h + .006), (r * 1.06, h - .014)] if not over else [(r * 1.06, .014), (r * 1.06, -.0), (r, .004), (r * .78, h), (.01, h)]
    lathe((x, y, z), p, colour, "shiny")
    for q in ((.30, .62) if over else (.5, .82)):
        w = r * (.78 + .22 * (1 - q if over else q)) + .003
        tube([(x + w * math.cos(a), y + w * math.sin(a), z + h * q) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .005, "#FFFFFF", "shiny", closed=True)


def closet():
    """The truth: a small room with shelves, brooms, a mop, paper rolls and buckets. The painted office in front of it is in `things`."""
    X = OFFICE
    box((X, 2.45, 2.60), (6, .1, 5.4), "#8C6A4F", "plaster", r=0)
    for i in range(13):                                                    # bare boards
        box((X - 2.4 + i * .40, 2.385, 2.60), (.385, .03, 5.3), "#9C7450" if i % 2 else "#93694A", "wood", r=.006)
    box((X, 0, -.05), (9, 9, .08), "#7B8088", "concrete", r=0)
    box((X + .05, -.25, -.008), (2.5, 2.0, .014), "#C2483F", "fabric", r=.004); box((X + .05, -.25, -.006), (2.34, 1.84, .014), "#D9604F", "fabric", r=.004)          # a carpet for guests
    for s in (-1, 1):                                                      # the sides
        box((X + s * 2.15, 1.75, 2.60), (.1, 1.4, 5.4), "#7E5C44", "plaster", r=0)
    for z in (1.50,):                                                      # a shelf
        box((X, 2.20, z), (4.2, .34, .045), "#B98552", "woodx", r=.008)
        for x in (-1.5, -.5, .5, 1.5):
            box((X + x, 2.24, z - .09), (.04, .22, .14), "#8A5A36", "wood", r=.006)
    r = np.random.default_rng(4)
    bottle = lambda x, z, c, cap, h=.22: (lathe((X + x, 2.15, z), [(.050, 0), (.056, .01), (.056, h * .62), (.022, h * .80), (.022, h)], c, "shiny"), cyl((X + x, 2.15, z + h + .012), .026, .03, cap, "shiny"), box((X + x, 2.092, z + h * .34), (.066, .006, .070), "#FFFFFF", "matt", r=.004))  # noqa: E731
    for i, (x, c, cap) in enumerate(((-1.30, "#3FA7D6", "#FFFFFF"), (-1.14, "#F2B632", "#D9423A"), (-.98, "#58B368", "#FFFFFF"), (.62, "#E8657F", "#FFFFFF"), (.78, "#3FA7D6", "#F2B632"), (.94, "#F2B632", "#3E7F6B"), (1.42, "#58B368", "#FFFFFF"))):
        bottle(x, 1.523, c, cap, .20 + .03 * (i % 3))
    for x, z, n in ((-.52, 1.523, 3), (.10, 1.523, 4), (1.16, 1.523, 2)):    # paper rolls in a heap
        for i in range(n):
            p = (X + x + (i % 3) * .135 + .067 * (i // 3), 2.14, z + .065 + .115 * (i // 3))
            cyl(p, .065, .13, "#FBF8F0", "fabric", rot=(90, 0, 0), bevel=.010); cyl((p[0], 2.073, p[2]), .022, .006, "#B98A5A", "matt", rot=(90, 0, 0), bevel=0)
    box((X, 2.35, 2.86), (4.2, .05, .10), "#B98552", "woodx", r=.008)          # and a rail, with all that hangs in a broom closet
    for x in (-1.15, -.74, -.36, .00, .36, .92, 1.30):
        cyl((X + x, 2.29, 2.86), .016, .09, "#DDE3E8", "metal", rot=(90, 0, 0))
    for x, hair, stick in ((-1.15, "#E3B45A", "#3FA7D6"), (-.74, "#D99A4E", "#B5713C"), (.36, "#E3B45A", "#D9423A"), (1.30, "#E3B45A", "#B5713C")):
        o = broom(X + x, 2.25, 1.5 * math.sin(x * 9), hair, stick); o.location.z, o.rotation_euler.x = 1.70, 0
    cyl((X - .36, 2.25, 2.44), .016, .80, "#F2B632", "wood")                   # a feather duster
    for i in range(34):
        a, h = i * 2.4, i / 33
        tube([(X - .36, 2.25, 2.08 - .20 * h), (X - .36 + .10 * math.cos(a), 2.24 + .07 * math.sin(a), 2.06 - .24 * h), (X - .36 + .15 * math.cos(a), 2.23 + .09 * math.sin(a), 1.97 - .24 * h)], .024, ("#E8657F", "#F4A3B4")[i % 2], "fabric", taper=(.6, 1.2, .3))
    cyl((X, 2.25, 2.42), .016, .88, "#E0A95E", "wood"); box((X, 2.24, 1.99), (.17, .07, .05), "#3E7F6B", "shiny", r=.012)          # a mop
    for i in range(22):
        q = (i % 11 - 5) / 5
        tube([(X + .07 * q, 2.22 + .03 * (i // 11), 1.97), (X + .11 * q, 2.20 + .03 * (i // 11), 1.84), (X + .135 * q + .01 * math.sin(i * 3), 2.21 + .03 * (i // 11), 1.66 + .035 * math.sin(i * 2.1))], .015, "#F4EEDF", "fabric")
    broom(X - 1.12, 1.95, -5); broom(X - .74, 2.05, 4, "#D99A4E", "#E0A95E"); broom(X + .56, 2.08, 5, "#E3B45A", "#3FA7D6")
    bucket(X + CAT[0], CAT[1], "#3FA7D6", .25, .385, over=True, z=CAT[2] - .38)       # Miso's seat
    box((X + CAT[0], CAT[1], .178), (.60, .46, .355), "#C4935E", "matt", r=.008); box((X + CAT[0], CAT[1] - .232, .178), (.09, .004, .355), "#E9E1C6", "matt", r=0)
    bucket(X - .95, 1.55, "#D9423A"); bucket(X + 1.30, 2.0, "#F2B632", .16, .28)
    lathe((X - .80, 1.52, .22), [(.01, 0), (.09, .02), (.12, .09), (.08, .14), (.01, .16)], "#9ED8EE", "fabric")
    # a dustpan on a nail
    plate([(-.13, 0), (.13, 0), (.10, .20), (-.10, .20)], .03, "#58B368", "shiny", (X + .92, 2.30, 2.42)); box((X + .92, 2.30, 2.72), (.04, .03, .22), "#58B368", "shiny", r=.01)
    return {"normal": [light((X - 1.9, -2.9, 2.9), 104, "#FFE9CF", 1.2, aim=(X, 0, .9)), light((X + 2.3, -2.6, 1.7), 32, "#CFE2FF", 1.6, aim=(X, 0, .9)),
                       light((X + 1.5, .60, 2.9), 54, "#FFC98E", .6, aim=(X, 0, .9)), light((X - 1.5, .60, 2.8), 52, "#DCEBFF", .6, aim=(X, 0, .9))]}


locations.SETS["office"] = (OFFICE, closet)
locations.LIGHT["day"]["office"] = [(104, "#FFE9CF"), (32, "#CFE2FF"), (54, "#FFC98E"), (52, "#DCEBFF")]
locations.LIGHT["day"]["sky"]["office"] = ("#B9C4D8", .24)


# ------------------------------------------------------------------ things

RED = "#E0202E"


def mark(wide=.24, bend=(0.0, 0.0), ink=RED):
    """HIRED in a frame, as a rubber stamp leaves it. `bend`: how round the thing below is, across and up."""
    h = wide * .42
    p = np.array(rounded(wide, h, h * .18)); q = np.vstack([p, p[:1]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    at = np.linspace(0, d[-1], 72, endpoint=False)
    ring = tube([(np.interp(a, d, q[:, 0]), 0, np.interp(a, d, q[:, 1])) for a in at], wide * .024, RED, "soft", closed=True, smooth=False)
    word = text("HIRED", (0, 0, -.002), wide * .262, RED, "soft", depth=wide * .016); word.data.offset = wide * .006
    bpy.context.view_layer.update()
    deps, bm = bpy.context.evaluated_depsgraph_get(), bmesh.new()
    for o in (ring, word):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); me.transform(o.matrix_basis); bm.from_mesh(me)
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("mark"); bm.to_mesh(me); bm.free()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    v[:, 1] += bend[0] * v[:, 0] ** 2 + bend[1] * v[:, 2] ** 2
    me.vertices.foreach_set("co", v.ravel())
    o = bpy.data.objects.new("mark", me); me.materials.clear(); me.materials.append(paint(ink, "lit" if ink != RED else "matt"))
    bpy.context.scene.collection.objects.link(o)
    return o


def rubber_stamp():
    """Its rubber lies at the origin and looks down; the handle is up."""
    return holder("stamp", [box((0, 0, .008), (.27, .125, .018), RED, "matt", r=.004), box((0, 0, .040), (.29, .145, .050), "#B5713C", "woodx", r=.012), lathe((0, 0, .062), [(.040, 0), (.026, .02), (.022, .06), (.048, .09), (.056, .125), (.040, .160), (.01, .172)], "#8A4B2A", "lacquer")])


def otto_face(r=.17):
    """Otto as he sees himself: flat, painted."""
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    skin = plate([(r * (1.0 + .10 * (math.sin(q) > 0)) * math.cos(q), r * 1.45 * math.sin(q) + .05) for q in a], .006, "#7B4FD0", "matt", r=.001)
    eyes = [q for s in (-1, 1) for q in (plate([(s * r * .44 + x, z) for x, z in circle(r * .30, 24)], .006, "#FFD83D", "matt", (0, -.006, 0), r=.001), plate([(s * r * .44 + x, z) for x, z in circle(r * .14, 20)], .006, "#1B1B22", "matt", (0, -.011, 0), r=.001))]
    lip = [tube([(0, -.012, -r * .50), (s * r * .30, -.012, -r * .44), (s * r * .62, -.012, -r * .58)], r * .10, "#2B1B16", "matt", taper=(.9, 1.1, .3)) for s in (-1, 1)]
    tie = plate([(-.03, -r * 1.30), (.03, -r * 1.30), (.055, -r * 2.2), (0, -r * 2.5), (-.055, -r * 2.2)], .006, "#E0382F", "matt", (0, -.006, 0), r=.001)
    return [skin, *eyes, *lip, tie]


def office():
    """The painted wall, hinged at the floor. Its front looks at us, its back is raw cardboard. Returns it, the view, and the portrait."""
    wide, tall = 1.75, 3.80
    w, p = square(*WINDOW), square(*PORTRAIT)
    hole = ragged(*PORTRAIT)
    front = [panel(square(-wide, wide, 0, tall), [w, hole], .020, "#A8D5C6"), panel(square(-wide, wide, 0, tall), [w, hole], .014, "#C4935E", .020)]
    y = -.014
    edge = lambda h, k, c, yy: panel(square(h[0] - k, h[1] + k, h[2] - k, h[3] + k), [square(*h)], .010, c, yy)  # noqa: E731
    front += [edge(WINDOW, .060, "#FFF8EA", y), edge(PORTRAIT, .050, "#E2A92E", y), edge((PORTRAIT[0] - .018, PORTRAIT[1] + .018, PORTRAIT[2] - .018, PORTRAIT[3] + .018), .012, "#A8741A", y - .006)]
    low = [(-wide, WINDOW[0] - .06), (WINDOW[1] + .06, wide)]                 # painted panels along the bottom
    for a, b in ((-wide, wide),):
        front += [box(((a + b) / 2, y, .22), (b - a, .006, .44), "#B5793F", "matt", r=0), box(((a + b) / 2, y - .004, .445), (b - a, .006, .035), "#8A5426", "matt", r=0)]
    for i in range(9):
        front.append(box((-1.55 + i * .39, y - .005, .215), (.30, .004, .30), "#C88C4E", "matt", r=0))
    # a painted shelf with painted books, and a painted clock
    for x, h, c in ((-1.62, .26, "#D9523F"), (-1.53, .31, "#F1C24B"), (-1.44, .24, "#3F6FB5"), (-1.35, .29, "#FFF8EA"), (-1.26, .25, "#D9523F")):
        front.append(box((x, y, 1.50 + h / 2), (.080, .006, h), c, "matt", r=0))
    front += [box((-1.44, y - .003, 1.485), (.52, .008, .035), "#8A5426", "matt", r=0), cyl((1.22, y, 2.02), .17, .010, "#FFF8EA", "matt", rot=(90, 0, 0), bevel=0), tube([(1.22 + a, y - .006, 2.02 + b) for a, b in circle(.17, 40)], .012, "#8A5426", closed=True),
              tube([(1.22, y - .010, 2.14), (1.22, y - .010, 2.02), (1.30, y - .010, 1.98)], .008, "#2B2B33", smooth=False)]
    for x, z, a in ((-.99, 2.02, 42), (.27, 2.02, -40), (.27, .47, 38), (.985, 1.90, -42), (.245, 1.90, 40)):      # tape
        front.append(box((x, y - .012, z), (.20, .004, .062), "#E9E1C6", "matt", r=0, rot=(0, a, 0)))
    for x, z, a, s in ((-1.24, 1.14, -9, .36), (1.22, 1.52, 8, .36), (.61, 2.04, 5, .34)):                       # hired, too
        m = mark(s); m.location, m.rotation_euler = (x, y - .010, z), (0, math.radians(a), 0); front.append(m)
    # the back: slats, tape, and the arrows that say which way is up
    for x in (-1.40, .262, 1.40):
        front.append(box((x, .045, 1.86), (.055, .035, 3.64), "#D9B07A", "wood", r=.006))
    for z in (.28, 2.35):
        front.append(box((0, .050, z), (3.3, .028, .055), "#D9B07A", "woodx", r=.006))
    for x in (-.52, -.30):
        front.append(plate([(-.035, 0), (.035, 0), (.035, .15), (.085, .15), (0, .27), (-.085, .15), (-.035, .15)], .004, "#7A4B2A", "matt", (x, .030, 2.50), r=0))
    wall = holder("wall", front)
    # what one sees through the window, painted on paper
    x0, x1, z0, z1 = WINDOW; m = (x0 + x1) / 2
    sky = box((m, .050, (z0 + z1) / 2), (x1 - x0 + .16, .008, z1 - z0 + .16), "#FFFFFF", r=0); sky.data.materials[0] = gradient("#CFEBFF", "#4AA3E8")
    town = [box((m + x, .042, z0 - .06 + h / 2), (.17, .006, h), "#5C7FA8" if i % 2 else "#48678F", "matt", r=0) for i, (x, h) in enumerate(((-.52, .62), (-.36, .95), (-.19, .70), (.0, .80), (.18, 1.05), (.35, .66), (.52, .90)))]
    town += [box((m + x + d, .037, z0 + .10 + k * .13), (.030, .004, .05), "#FFE9A8", "matt", r=0) for x, n in ((-.52, 3), (-.36, 6), (.18, 7), (.35, 4), (.52, 5)) for k in range(n) for d in (-.035, .035)]
    view = holder("view", [sky, *town, cyl((m + .33, .042, z1 - .22), .10, .004, "#FFE36B", "soft", rot=(90, 0, 0), bevel=0)])
    # the boss, painted by himself
    c = ((PORTRAIT[0] + PORTRAIT[1]) / 2, (PORTRAIT[2] + PORTRAIT[3]) / 2)
    face = holder("face", otto_face(.185)); face.location = (c[0], -.004, c[1] + .06)
    canvas = holder("canvas", [box((c[0], .004, c[1]), (PORTRAIT[1] - PORTRAIT[0] + .07, .008, PORTRAIT[3] - PORTRAIT[2] + .07), "#F3D98B", "matt", r=0), face]); canvas.parent = wall
    _ = low, p
    return wall, view, canvas


def torn():
    """What is left of the portrait, round his neck."""
    r = np.random.default_rng(8)
    a = np.linspace(0, 2 * math.pi, 44, endpoint=False)
    out = [((.44 + .05 * (i % 2) + r.uniform(-.03, .03)) * math.cos(q), (.36 + .05 * (i % 2) + r.uniform(-.03, .03)) * math.sin(q)) for i, q in enumerate(a)]
    hole = [((.255 + .03 * (i % 2)) * math.cos(q), (.235 + .03 * (i % 2)) * math.sin(q)) for i, q in enumerate(a)]
    e = holder("torn", [panel(out, [hole], .010, "#F3D98B"), panel(out, [hole], .008, "#C4935E", .010)])
    for o in e.children:                                                   # lying flat, the painted side up
        o.rotation_euler = (0, 0, 0); o.location = (0, 0, -o.location.y)
    return e


def big_chair():
    """Red velvet and gold. Returns its foot and the part that goes up and down."""
    red, gold = "#B3202E", "#E2A92E"
    foot = holder("foot", [cyl((0, 0, .09), .035, .22, "#DDE3E8", "metal"), *[box((.16 * math.cos(a), .16 * math.sin(a), .035), (.34, .05, .035), "#2E3038", "shiny", r=.012, rot=(0, 0, math.degrees(a))) for a in np.radians((0, 72, 144, 216, 288))]])
    back = [(x, z) for x, z in [(-.36, 0), (.36, 0), (.41, .50), (.40, .95), *[(.38 * math.cos(a), 1.02 + .22 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 14)], (-.40, .95), (-.41, .50)]]
    seat = [box((0, 0, -.045), (.74, .58, .11), red, "velvet", r=.05), plate(back, .07, red, "velvet", (0, .29, -.05), r=.035), tube([(x, .245, z - .05) for x, z in back[2:-1]], .020, gold, "brass")]
    seat += [ball((x, .238, z), .020, gold, "brass") for z in (.34, .60, .86) for x in ((-.26, 0, .26) if z != .60 else (-.13, .13))]
    for s in (-1, 1):
        seat += [box((s * .40, .02, .17), (.085, .50, .07), red, "velvet", r=.03), ball((s * .40, -.235, .17), .050, gold, "brass"), box((s * .40, .05, .05), (.05, .30, .20), "#8A1622", "velvet", r=.02)]
    return foot, holder("seat", seat)


def small_chair():
    """For guests. It comes from a kindergarten."""
    y = "#FFC533"
    return holder("small chair", [box((0, 0, .115), (.38, .36, .035), y, "shiny", r=.014), *[cyl((a * .15, b * .14, .05), .017, .11, "#E8743B", "shiny") for a in (-1, 1) for b in (-1, 1)], *[cyl((a * .16, .17, .34), .016, .46, "#E8743B", "shiny") for a in (-1, 1)],
                                  box((0, .17, .52), (.42, .030, .13), y, "shiny", r=.014), plate([(a, .002 + b) for a, b in circle(.035, 20)], .008, "#FFFFFF", "matt", (0, .150, .52), r=.001)])


def desk():
    """A desk as far as one can see: a box with wood painted on."""
    w, d = .98, .42
    k = [box((0, 0, TOP / 2), (w - .05, d - .04, TOP - .02), "#C4935E", "matt", r=.006), box((0, 0, TOP - .016), (w, d, .034), "#9A5F33", "matt", r=.006), box((0, -d / 2 + .016, TOP / 2), (w - .06, .008, TOP - .05), "#9A5F33", "matt", r=0)]
    for s in (-1, 1):
        k += [box((s * .24, -d / 2 + .010, .20), (.40, .006, .25), "#7F4A24", "matt", r=0), box((s * .24, -d / 2 + .006, .20), (.36, .006, .21), "#A86A3A", "matt", r=0)]
    k += [tube([(x, -d / 2 + .003, .11 + .05 * i + .008 * math.sin(x * 20 + i)) for x in np.linspace(.08 + .02 * i, .40, 14)], .0035, "#7F4A24", smooth=False) for i in range(4)]
    k += [tube([(-x, -d / 2 + .003, .11 + .05 * i + .008 * math.sin(x * 17 + i)) for x in np.linspace(.08, .40 - .02 * i, 14)], .0035, "#7F4A24", smooth=False) for i in range(4)]
    return holder("desk", [*k, box((w / 2 - .07, -d / 2 + .004, TOP - .03), (.16, .006, .07), "#E9E1C6", "matt", r=0, rot=(0, 24, 0))])


def sign(front, back="OZ"):
    """A name sign with two sides; turn it round its own middle."""
    w, h = .285, .165
    b = holder("back", [text(back, (0, -.021, -.004), .125, "#6A3FC4", "matt", depth=.003)]); b.rotation_euler = (0, 0, math.pi)
    f = text(front, (0, -.021, -.004), min(.094, .33 / len(front)), "#22304F", "matt", depth=.003)
    return holder("sign", [box((0, 0, 0), (w, .030, h), "#FFFDF4", "matt", r=.010), box((0, 0, -h / 2 - .006), (w + .03, .070, .022), "#9A5F33", "woodx", r=.006), f, b])


def paper_sign():
    """Torn from a notepad, folded, and written by hand."""
    return holder("paper sign", [box((0, 0, 0), (.33, .006, .175), "#FFF3B8", "matt", r=.002, rot=(-10, 0, 0)), text("WUB", (0, -.022, -.004), .118, "#1F3A6E", "matt", depth=.002)])


def notepad():
    """Its first page looks to -Y: the job as far as it is known."""
    w, h, ink = .215, .275, "#22304F"
    page = [box((0, .006, 0), (w, .014, h), "#FFF3B8", "matt", r=.004), box((0, .016, 0), (w + .01, .008, h + .01), "#3E7F6B", "matt", r=.004), box((0, -.0015, h / 2 - .018), (w, .004, .030), "#D9423A", "matt", r=.001)]
    page += [tube([(x, .018 + .016 * math.cos(a), h / 2 + .004 + .016 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], .0028, "#C8CED8", "metal", closed=True) for x in np.linspace(-w / 2 + .022, w / 2 - .022, 8)]
    drawn = holder("drawn", [tube([(-.066, -.003, .050), (.060, -.003, .058), (.068, -.003, -.066), (-.060, -.003, -.072)], .0046, ink, closed=True, smooth=False), text("?", (.002, -.003, -.006), .098, "#E0382F", "matt", depth=.001)])
    drawn.parent = (e := holder("notepad", page))
    return e


def pencil():
    return holder("pencil", [cyl((0, 0, .085), .011, .13, "#F2B632", "shiny", bevel=.002), lathe((0, 0, 0), [(.001, 0), (.0045, .008), (.011, .022)], "#F0D9B0", "matt"), ball((0, 0, .003), .0045, "#22222A"), cyl((0, 0, .158), .0115, .022, "#F08FA0", "matt", bevel=.003)])


def chart():
    """Money that only goes up. The arrow's shaft grows, see `act`."""
    board = holder("chart", [box((0, 0, 0), (.56, .018, .50), "#FFFDF4", "matt", r=.008), box((0, .004, 0), (.60, .014, .54), "#9A5F33", "woodx", r=.010), *[tube(p, .008, "#22304F", smooth=False) for p in ([(-.22, -.014, .19), (-.22, -.014, -.19), (.22, -.014, -.19)],)],
                             *[box((-.15 + i * .085, -.014, -.185 + h / 2), (.055, .010, h), c, "matt", r=.002) for i, (h, c) in enumerate(((.05, "#F2B632"), (.09, "#F2B632"), (.15, "#F2B632"), (.23, "#F2B632")))]])
    head = holder("tip", [plate([(-.085, 0), (.085, 0), (0, .125)], .022, "#21A65B", "shiny", r=.006)])
    return board, bits.Cable(.021, "#21A65B", 30), head


def drink():
    """Zero work: a coconut with an umbrella."""
    k = holder("drink", [ball((0, 0, 0), (.070, .070, .066), "#7A4B2A", "fabric"), cyl((0, 0, .050), .050, .014, "#FFF8EA", "matt"), tube([(.02, 0, .05), (.035, 0, .15), (.085, 0, .18)], .006, "#E0382F", "shiny", smooth=False), tube([(-.02, 0, .05), (-.045, 0, .19)], .004, "#F0D9B0")])
    u = lathe((-.047, 0, .165), [(.090, 0), (.055, .030), (.005, .046)], "#FF8FB0", "matt", rot=(0, -14, 0), n=10); u.parent = k
    return k


def fee():
    """What it is all about."""
    return holder("fee", [box((0, 0, 0), (.37, .016, .225), "#FFFDF4", "matt", r=.012), box((0, .003, 0), (.40, .014, .255), RED, "matt", r=.016), text("FEE", (0, -.011, -.004), .165, RED, "matt", depth=.003), cyl((0, .006, -.21), .012, .24, "#B5713C", "wood")])


def desk_bell():
    return holder("bell", [cyl((0, 0, .010), .062, .020, "#2E3038", "shiny"), lathe((0, 0, .022), [(.056, 0), (.054, .018), (.036, .042), (.01, .050)], "#F2C04A", "metal"), cyl((0, 0, .078), .010, .020, "#DDE3E8", "metal")])


def candidate():
    """A broom that wants to get on in life: bristles up, a tie, a good handle. Stands at the origin."""
    stick = cyl((0, 0, .46), .018, .92, "#B5713C", "wood")
    head = box((0, 0, .925), (.27, .075, .055), "#3F6FB5", "shiny", r=.014)
    r = np.random.default_rng(2)
    hair = [tube([(x, y, .945), (x * 1.12, y * 1.1, 1.06), (x * 1.26 + r.uniform(-.008, .008), y * 1.2, 1.215 + r.uniform(-.018, .012))], .0125, c, "fabric") for y, c in ((-.016, "#EBC475"), (.012, "#DDAF56")) for x in np.linspace(-.118, .118, 15)]
    flat = plate([(-.122, .955), (.122, .955), (.150, 1.20), (-.150, 1.20)], .030, "#EBC475", "linen", (0, 0, 0), r=.004)
    red = "#E0382F"
    tie = [box((0, -.026, .852), (.052, .030, .045), red, "fabric", r=.012), plate([(-.018, .830), (.018, .830), (.048, .610), (0, .555), (-.048, .610)], .014, red, "fabric", (0, -.030, 0), r=.005), *[box((0, -.041, z), (w, .006, .018), "#F2C04A", "matt", r=0, rot=(0, -24, 0)) for z, w in ((.77, .040), (.71, .052), (.65, .066))]]
    return holder("candidate", [stick, head, *hair, flat, *tie])


def dust(n):
    """Soft puffs without an edge: the puffs, and how thick they all are."""
    m = bpy.data.materials.new("dust"); m.use_nodes = True
    k, l = m.node_tree.nodes, m.node_tree.links
    k.clear()
    face, less, soft, thick, clear, body, mix, out = (k.new("ShaderNode" + q) for q in ("LayerWeight", "Math", "Math", "Math", "BsdfTransparent", "Emission", "MixShader", "OutputMaterial"))
    face.inputs[0].default_value, less.operation, soft.operation, thick.operation = .5, "SUBTRACT", "POWER", "MULTIPLY"
    less.inputs[0].default_value, soft.inputs[1].default_value = 1, 1.7
    body.inputs[0].default_value, body.inputs[1].default_value = (*stage.lin("#D8C3A0"), 1), .62
    l.new(face.outputs["Facing"], less.inputs[1]); l.new(less.outputs[0], soft.inputs[0]); l.new(soft.outputs[0], thick.inputs[0]); l.new(thick.outputs[0], mix.inputs[0])
    l.new(clear.outputs[0], mix.inputs[1]); l.new(body.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    puffs = [ball((0, 0, 0), 1, "#FFFFFF") for _ in range(n)]
    for o in puffs:
        o.data.materials[0] = m
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return puffs, thick.inputs[1]


def things():
    def build():
        wall, view, canvas = office()
        foot, seat = big_chair()
        cup = holder("cup", [lathe((0, 0, 0), [(.050, 0), (.060, .01), (.062, .115), (.054, .115)], "#FFF8EA", "shiny"), tube([(.058, 0, .09), (.100, 0, .085), (.098, 0, .035), (.058, 0, .030)], .010, "#FFF8EA", "shiny")]); cup.scale = (1.35,) * 3
        pot = holder("pot", [lathe((0, 0, 0), [(.062, 0), (.082, .11), (.088, .115), (.074, .115)], "#E8743B", "matt"), ball((0, 0, .195), (.068, .068, .10), "#4FA56B", "leafy"), ball((.078, 0, .20), (.028, .028, .045), "#4FA56B", "leafy"), ball((0, -.01, .30), .024, "#FF8FB0", "matt")]); pot.scale = (1.25,) * 3
        th = dict(wall=wall, view=view, canvas=canvas, torn=torn(), foot=foot, seat=seat, chair=small_chair(), desk=desk(), stamp=rubber_stamp(), brow=mark(.275, (1.35, 1.1), "#FF5148"), cup=cup, cup_mark=mark(.150, (4.2, 0)), own=mark(.235, (1.9, 1.0), "#FF5148"), desk_marks=[mark(.30), mark(.27)], pot=pot, pot_mark=mark(.165, (3.6, 0)),
                  signs=[sign(w) for w in ("BOSS", "MAIL", "MONEY")], paper=paper_sign(), pad=notepad(), pencil=pencil(), chart=chart(), drink=drink(), fee=fee(), bell=desk_bell(), broom=candidate(), broom_mark=mark(.245))
        th["crate"] = holder("crate", [box((0, 0, .17), (.62, .42, .34), "#C4935E", "matt", r=.008), box((0, -.213, .17), (.10, .004, .34), "#E9E1C6", "matt", r=0), box((0, 0, .342), (.10, .43, .004), "#E9E1C6", "matt", r=0)])
        th["lift"] = holder("lift", [box((0, 0, .115), (.52, .46, .23), "#C4935E", "matt", r=.008), box((0, 0, .231), (.09, .47, .004), "#E9E1C6", "matt", r=0), box((0, -.232, .17), (.09, .004, .12), "#E9E1C6", "matt", r=0)])
        th["dust"], th["thick"] = dust(30)
        th["drops"] = [ball((0, 0, 0), (.016, .012, .024), "#9EDCFF", "shiny") for _ in range(2)]
        # a bare bulb on a wire, switched on by the fall
        X = OFFICE
        th["bulb"] = holder("bulb", [tube([(0, 0, 1.6), (0, 0, -1.22)], .006, "#2E3038"), cyl((0, 0, -1.25), .026, .07, "#2E3038", "shiny"), ball((0, 0, -1.33), .058, "#FFE3A6", "glow")])
        th["bulb"].location = (X + .62, 1.50, 3.45)
        th["glow"] = light((X + .62, 1.38, 2.10), 0, "#FFCB8A", .10)
        return th
    return {"office": build}


# ------------------------------------------------------------------ what moves

def smooth(t, a, b):
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def steer(x, arm, pts, k=1.0, under=((0, 0, -1), (0, -1, 0)), wave=(0, 0, 0)):
    """Lay one of Otto's arms along a path of this episode; k 0 leaves it where show.py put it."""
    if k <= .001:
        return x.tip.get(arm)
    p = rig.resample(pts, rig.CH) + np.linspace(0, 1, rig.CH + 1)[:, None] ** 2 * np.array(wave)
    if k < 1:
        old = x.tip.get(arm)
        p = (rig.resample(rig.curl(int(arm[3])), rig.CH) if old is None else old) * (1 - k) + p * k
    x.tip[arm] = x.reach(arm, p, under=under)
    return p


def grab(x, arm, to, k=1.0, out=.16, up=.10, under=((0, 0, -1), (0, -1, 0))):
    """One of Otto's arms (arm1 on our right, arm6 on our left) to a point in the world."""
    s = 1 if arm == "arm1" else -1
    a, b = np.array((s * .12, -.05, .44)), np.array(x.arm.matrix_basis.inverted() @ Vector(to))
    p = [a, a + (s * .17, -.11, -.02), a * .45 + b * .55 + (s * out, -.05, up), b]
    return steer(x, arm, p, k, under)


def wing(x, side, to, k=1.0, drop=.05, mid=None):
    """One of Pip's wings to a point in the world; k 0 leaves it where show.py put it."""
    s = 1 if side == "L" else -1
    a, b = np.array((s * .262, -.015, .625)), np.array(x.arm.matrix_basis.inverted() @ Vector(to))
    p = np.array([a, a * .5 + b * .5 + (s * .035, -.02, -drop) if mid is None else np.array(mid), b])
    x.tip[side] = x.reach(f"wing.{side}", x.tip[side] * (1 - k) + rig.resample(p, 3) * k, under=(-1, .2, 0) if s > 0 else (1, 0, 0))


def strike(keys, t):
    """Where the stamp is: [(time, place, turn)]. It comes down fast and goes back slowly."""
    for (a, p, u), (b, q, v) in zip(keys, keys[1:]):
        if t < b:
            k = max(0, (t - a) / (b - a))
            return Vector(p).lerp(Vector(q), k * k * (3 - 2 * k)), np.array(u, float) * (1 - k) + np.array(v, float) * k
    return Vector(keys[-1][1]), np.array(keys[-1][2], float)


def act(t, c, show):
    G = type("G", (), CUT)
    th, S, E, X = show.th, show.S, show.E, OFFICE
    oz, pip, cat = show.x["otto"], show.x["pip"], show.x["miso"]
    at = lambda x, y, z: Vector((X + x, y, z))  # noqa: E731
    away(th["otto_phone"], th["pip_phone"], th["shine"])

    # ---- how high the big chair is, and who sits how high
    high = .46
    if t >= G.SHAPE:                                                       # every question costs Otto a little height
        high -= .30 * smooth(t, G.SINK, E("e1", .10)) + .012 * math.sin(t * 40) * (G.SINK < t < E("e1", .1))
    if t >= G.WHO:
        high = .14 - .06 * smooth(t, S("f1", .2), E("f1"))
    if t >= G.FEE:
        high = .10 + .42 * pop(t, G.FEE + .05, .42)
    put(th["foot"], at(*BOSS, 0), (0, 0, 6)); put(th["seat"], at(*BOSS, high), (0, 0, 6))
    put(th["chair"], at(*GUEST, .23 * (G.WHO <= t < G.TEAM)), (0, 0, -14))
    if G.WHO <= t < G.TEAM:
        put(th["lift"], at(*GUEST, 0), (0, 0, -9))
    else:
        away(th["lift"])
    put(th["desk"], at(*DESK, 0))
    if G.CLEAN <= t < G.CALL:                                              # between us and Miso
        away(th["seat"], th["foot"], th["chair"])
    if t >= G.FINE:                                                        # years later
        away(th["chair"], th["desk"], *th["desk_marks"], th["seat"], th["foot"])
    oz_up, pip_up = high, .10
    if t >= G.WHO:
        pip_up = .33                                                       # and Pip has found a box
    if t >= G.TEAM:
        oz_up = .10 + .03 * smooth(t, G.ALL, G.ALL + .35)
        k = (t - G.SIT) / .46
        pip_up = 0 if k <= 0 else high + .40 * 4 * k * (1 - k) * .8 if k < 1 else high - .03 * math.exp(-6 * (t - G.SIT - .46)) * math.cos(20 * (t - G.SIT - .46))
        pip_up = pip_up if k >= 1 else pip_up * min(1, max(0, k) * 2.2)
    if t >= G.FEE:
        pip_up = high
    if t >= G.FINE:
        oz_up = 0
    oz.arm.location.z += oz_up; pip.arm.location.z += pip_up
    sits = t < G.TEAM or t >= G.SIT + .30
    if sits:                                                               # feet in front, and they swing a little
        for s, side in ((0, "L"), (1.6, "R")):
            pip.turn(f"foot.{side}", -52 + 9 * math.sin(t * 3.4 + s), 0, 0, shift=(0, -.10, .035))

    if G.SHAPE <= t < G.ALL:                                               # his other arms stay behind the desk, not in it
        for i in (0, 7):
            k = smooth(t, G.SINK - .15, G.SINK + .55)
            oz.reach(f"arm{i}", rig.curl(i, far=.47 - .21 * k, tight=.098 - .03 * k))

    # ---- the office: creak, creak, and down
    q = 0.0
    if t >= G.CREAK:
        d = t - G.CREAK
        q = 4.5 * smooth(d, 0, .30) + 4.5 * smooth(d, .38, .64) + .6 * math.sin(d * 30) * math.exp(-4 * d)
    if t >= G.FALL:
        k = min(1, (t - G.FALL) / (G.LAND - G.FALL))
        q = 9 + 81 * (.12 * k + .88 * k ** 2.7)
    if t >= G.LAND:
        d = t - G.LAND
        q = 90 - 5.0 * abs(math.sin(d * 11)) * math.exp(-6 * d) * (d < .6)
    put(th["wall"], at(0, HINGE, .012 + .020 * (t >= G.LAND)), (q, 0, 0))
    d = t - G.SKY
    if d < 0:
        put(th["view"], at(0, HINGE, 0))
    elif d < .8:                                                           # first only the view comes loose
        slip = .10 * smooth(d, 0, .12) + max(0, d - .16) ** 2 * 5.6
        put(th["view"], at(0, HINGE, -slip), (0, 5 * smooth(d, 0, .14), 0))
    else:
        away(th["view"])
    head = bits.on(oz, "bulb", (0, .0, 1.20))
    broke = t >= G.FALL and (q > 50)
    th["canvas"].location = (0, 0, 0) if not broke else (0, 0, -40)
    if broke and t < G.FINE:
        k = pop(t, G.LAND, .25) if t < G.NO else 1
        on(oz, "head", (0, .03, .545 + .05 * (1 - k)), (9 + 3 * math.sin(t * 2), 6, 8), th["torn"], .92)
    else:
        away(th["torn"])
    _ = head
    if 0 <= t - G.LAND < .5 and t < G.NO:                                               # the whole room feels it
        d = t - G.LAND
        show.cam.location.z += .045 * math.exp(-7 * d) * math.cos(d * 38); pip.arm.location.z += .07 * math.sin(math.pi * min(1, d / .22)); oz.arm.location.z += .05 * math.sin(math.pi * min(1, d / .22)); cat.arm.location.z += .03 * math.sin(math.pi * min(1, d / .2))
    bpy.context.scene.cycles.transparent_max_bounces = 40                  # many puffs one behind the other would turn black
    th["thick"].default_value = .62 * (1 - smooth(t, G.LAND + .35, G.LAND + 1.25))
    for i, o in enumerate(th["dust"]):
        d = t - G.LAND - .01 * (i % 4)
        if 0 <= d < 1.2:
            a, s = (i - 14.5) / 14.5, 1 - math.exp(-4.2 * d)
            side = i % 3
            p = at(a * (1.0 + .45 * s), (-.95 - .45 * s, .75 + .35 * s, -.75 - .2 * s)[side], .04 + (.06 + .09 * (i * 5 % 4)) * s)
            put(o, p, (0, 0, 0), .04 + .10 * s + .024 * (i * 7 % 5) * s)
        else:
            away(o)
    on_ = smooth(t, G.LAND + .30, G.LAND + .36) * (1 - .6 * (G.LAND + .42 < t < G.LAND + .48))
    th["glow"].data.energy = 16 * on_ + 1.2 * (t >= G.SKY)
    swing = 11 * math.exp(-.45 * max(0, t - G.LAND)) * math.sin(2.9 * (t - G.LAND)) if t >= G.LAND else 0
    th["bulb"].rotation_euler = (0, math.radians(swing), 0)
    th["glow"].location = th["bulb"].location + Vector((-1.33 * math.sin(math.radians(swing)), -.10, -1.33 * math.cos(math.radians(swing))))

    # ---- what stands on the desk
    full = not G.TEAM <= t < G.FEE
    cup, pot = at(-.44 if t < G.TEAM else -.70, -.36, TOP), at(-.02, -.36, TOP)
    bump = lambda a: 1 - .22 * math.sin(math.pi * min(1, max(0, (t - a) / .20)))  # noqa: E731
    if full and t < G.FINE:
        put(th["cup"], cup, (0, 0, 10), 1.35); put(th["pot"], pot, (0, 0, 0), 1.25)
        th["cup"].scale.z *= bump(.12); th["pot"].scale.z *= bump(.50)
    else:
        away(th["cup"], th["pot"])
    put(th["cup_mark"], cup + Vector((0, -.087, .078)), (0, -6, 0)) if full and .12 <= t < G.FINE else away(th["cup_mark"])
    put(th["pot_mark"], pot + Vector((0, -.104, .080)), (-10, 6, 0)) if full and .50 <= t < G.FINE else away(th["pot_mark"])
    job = {"courier": ("cap",)} if G.R2 <= t < G.R3 else "banker" if G.R3 <= t < G.ALL + .10 else None
    if job:                                                                # every job has its own hat
        wardrobe.wear(oz, job); away(th["own"])
    else:
        on(oz, "bulb", (.075, wardrobe.front(.075, 1.02) - .014, 1.02), (-20, 9, 10), th["own"])           # the first one he hired was himself
    for o, x, a in zip(th["desk_marks"], (-.24, .23), (-7, 5)):
        put(o, at(DESK[0] + x, DESK[1] - .216, .215), (0, a, 0))
    for i, (o, a) in enumerate(zip(th["signs"], (G.R1, G.R2, G.R3))):      # the whole team
        k = pop(t, a, .20)
        if G.TEAM <= t < G.FEE and k > 0:
            turn = 180 * pop(t, G.ALL + .07 * i, .30) + 360 * (1 - min(1, k))
            put(o, at(-.64 + .32 * i, -.37, TOP + .097 - .25 * (1 - k)), (0, 0, turn))
        else:
            away(o)
    if G.FEE <= t < G.FINE:
        put(th["paper"], at(-.37, -.42, TOP + .088), (0, 2, 0))
    else:
        away(th["paper"])
    if G.CALL <= t < G.FINE:
        put(th["bell"], at(-.13, -.28, TOP), (0, 0, 0), 1.15)
    else:
        away(th["bell"])

    # ---- the stamp
    brow = on(pip, "head", (.0, -.232, 1.035))
    if t < G.HELLO:
        u = G.HIT
        keys = [(-.10, at(-.46, -.80, .84), (62, 0, 0)), (.12, at(-.44, -.475, .49), (76, 0, 0)), (.16, at(-.44, -.475, .49), (76, 0, 0)), (.32, at(-.20, -.80, .84), (55, 0, 0)), (.50, at(-.02, -.495, .49), (76, 0, 0)), (.54, at(-.02, -.495, .49), (76, 0, 0)), (.78, at(-.04, -.66, 1.14), (40, -30, 0)),
                (u - .13, at(.02, -.70, 1.30), (30, -45, 0)), (u, brow + Vector((-.01, -.030, .005)), (66, -18, 0)), (u + .13, brow + Vector((-.01, -.030, .005)), (66, -18, 0)), (u + .40, at(.02, -.55, 1.45), (20, -25, 0)), (u + .9, at(.06, -.50, 1.52), (16, -18, 0))]
        p, r = strike(keys, t)
        put(th["stamp"], p, r)
        grab(oz, "arm1", p + th["stamp"].rotation_euler.to_matrix() @ Vector((0, 0, .150)), 1, .10, .16)
    elif t >= G.FINE:
        pass                                                               # see the end
    else:
        away(th["stamp"])
    if G.HIT <= t < G.HIT + .5:                                            # a stamp of some weight
        d = t - G.HIT
        pip.squash(1 - .20 * math.exp(-8 * d) * math.cos(d * 26))
    if G.HIT <= t < G.WIPE + .20:
        on(pip, "head", (.0, -.232, 1.035), (-34, -7, 0), th["brow"])
    else:
        away(th["brow"])

    # ---- big money, zero work
    board, line, arrow = th["chart"]
    if G.MONEY <= t < G.ASK:
        k = pop(t, G.MONEY + .02, .28)
        base = at(.27, -.10, .86 - .5 * (1 - k))
        put(board, base, (0, 4 + 1.5 * math.sin(t * 2.4), 0))
        m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(4 + 1.5 * math.sin(t * 2.4)), 4, "Y")
        g = smooth(t, S("c1", -.05), S("c1", .62))
        path = [(-.17, -.03, -.11), (-.07, -.03, -.03), (.00, -.03, -.06), (.07, -.03, .05 + .05 * g), (.10 + .05 * g, -.03, .11 + .74 * g)]
        line.lay([tuple(m @ Vector(q)) for q in path])
        line.o.hide_render = False
        put(arrow, m @ Vector(path[-1]) + Vector((0, 0, -.015)), (0, 10, 0), 1.0)
        grab(oz, "arm1", m @ Vector((-.27, .03, -.16)), k, .05, -.06)
        z = pop(t, G.ZERO - .08, .30)
        if z > 0:
            hand = at(-.60, -.38, .76 - .30 * (1 - z) + .012 * math.sin(t * 5))
            put(th["drink"], hand + Vector((.0, -.03, .055)), (0, 6 * math.sin(t * 3), 0), 1.15)
            grab(oz, "arm6", hand, min(1, z), .10, -.10)
        else:
            away(th["drink"])
    else:
        away(board, arrow, th["drink"]); line.o.hide_render = True

    # ---- the shape of a job: two arms feel for it in the air
    if G.SHAPE <= t < G.WHO:
        w = (t - G.SHAPE) * 4.2
        k = smooth(t, G.SHAPE, G.SHAPE + .3)
        box_ = lambda q: (.17 + .07 * max(-1, min(1, 1.5 * math.sin(q))), .07 + .10 * max(-1, min(1, 1.5 * math.cos(q))))  # noqa: E731
        dx, dz = box_(w)
        mid = oz.arm.location.z
        grab(oz, "arm1", at(BOSS[0] + .13 + dx, -.30, mid + .50 + dz), k, .16, -.06, ((0, 0, -1), (-1, 0, 0))); grab(oz, "arm6", at(BOSS[0] - .13 - dx, -.30, mid + .50 + dz), k, .16, -.06, ((0, 0, -1), (1, 0, 0)))
    for i, o in enumerate(th["drops"]):                                     # cold sweat
        d = (t - (G.SINK + .1 + .55 * i)) % 1.1
        if (G.SINK + .1 + .55 * i) <= t < G.TEAM and d < .9:
            on(oz, "head", ((-.235, .225)[i], -.190 - .04 * d, .90 - .26 * d * d), (0, 0, 0), o, 1.3 * min(1, d * 6))
        else:
            away(o)

    # ---- the notepad
    pad, pen, drawn = th["pad"], th["pencil"], th["pad"].children[-1]
    drawn.hide_render = False
    for o in drawn.children:
        o.hide_render = t < G.WHO
    place = None
    scribble = 0
    if G.ASK <= t < G.SHAPE:
        k = pop(t, G.ASK + .18, .32)
        place, turn = at(.72, -.43, .46 - .16 * (1 - k)), (14, 3 * math.sin(t * 2), 196)
        scribble = t > G.ASK + .5 and not S("d1", -.1) < t < S("d1", .8)
    elif G.WHO <= t < G.TEAM:
        k = smooth(t, S("f1", -.22), S("f1", .05))                          # first we see what is on it, then Pip writes again
        place, turn = at(.70 + .02 * k, -.44, .78 - .03 * k), (-8 + 24 * k, 3 * math.sin(t * 2), 4 + 190 * k)
        scribble = k > .9
    elif G.FEE <= t < G.NO:
        place, turn = at(BOSS[0] + .17, -.10, high + .36), (16, 3 * math.sin(t * 2), 190)
        scribble = t < G.CREAK + .2
    elif G.CALL <= t < G.FINE:
        k = pop(t, S("k1", .25), .3)
        place, turn = at(BOSS[0] - .20, -.10, high + .36), (10, 3 * math.sin(t * 2), 170)
    if place is None:
        away(pad, pen)
    else:
        pad.rotation_mode = "XYZ"
        put(pad, place, turn, 1.15)
        M = pad.rotation_euler.to_matrix()
        back = .065 * math.cos(math.radians(turn[2]))                       # the side of the pad that looks at Pip
        if G.CALL <= t:
            wing(pip, "R", place + M @ Vector((0, back, -.09)), 1)
            away(pen)
        else:
            wing(pip, "L", place + M @ Vector((0, back, -.09)), 1)
            j = Vector((.030 * math.sin(t * 23), 0, .018 * math.sin(t * 31))) * (1 if scribble else 0)
            tip = place + M @ (Vector((.02, -.012, .03)) + j)
            tip = tip if G.ASK + .4 < t else tip + Vector((-.10, 0, -.12))
            put(pen, tip, (28, -34, 0), 1.25)
            wing(pip, "R", tip + Vector((-.055, -.055, .075)), 1)
    if G.CALL <= t < G.FINE:                                               # a small bell, as real bosses have
        d = t - G.NEXT
        hit = at(-.13, -.30, TOP + .115)
        up = hit + Vector((-.02, .02, .22))
        k = smooth(t, G.NEXT - .14, G.NEXT) * (1 - smooth(t, G.NEXT + .06, G.NEXT + .26))
        wing(pip, "L", up.lerp(hit, k), smooth(t, G.NEXT - .75, G.NEXT - .35), .0)
        if 0 <= d < .5:
            th["bell"].rotation_euler = (0, math.radians(7 * math.sin(d * 50) * math.exp(-7 * d)), 0)
    if G.NO <= t < G.CLEAN:                                                # and the word on the forehead goes, too
        k = smooth(t, G.WIPE - .12, G.WIPE + .08) * (1 - smooth(t, G.WIPE + .36, G.WIPE + .60))
        w = smooth(t, G.WIPE + .05, G.WIPE + .34)
        wing(pip, "R", brow + Vector((-.14 + .24 * w, -.085, .005)), k, mid=(-.40, -.34, .86))

    # ---- the fee
    if G.FEE <= t < G.NO:
        k = pop(t, S("h1", .30), .28)
        slump = smooth(t, G.LAND + .5, G.LAND + .9)
        hand = at(GUEST[0] - .43, -.44, .28 + .40 * k - .20 * slump)
        put(th["fee"], hand + Vector((0, -.01, .28)), (0, 4 * math.sin(t * 4) * (1 - slump) - 26 * slump, 0), 1.05 if k > 0 else .01)
        grab(oz, "arm6", hand, min(1, k), .05, -.02)
        if t >= G.CREAK + .45 and t < G.LAND:                              # he can count to two: a shadow, and a creak
            grab(oz, "arm1", at(GUEST[0] + .22, -.25, 1.16), smooth(t, G.CREAK + .45, G.CREAK + .8), .14, .05)
    else:
        away(th["fee"])

    # ---- the next candidate
    b = th["broom"]
    if t < G.FINE:
        k = smooth(t, G.NEXT + .10, G.NEXT + .62)
        hop = abs(math.sin(math.pi * 2 * k)) * .10
        home = at(1.02, 1.62, 0)
        if t < G.CALL:
            put(b, home, (-4, 5, 0))
        else:
            put(b, at(1.50, .66, .20).lerp(at(.93, .66, .34), k) + Vector((0, 0, hop)), (0, 9 * math.sin(math.pi * 2 * k) * (k < 1) + 1.2 * math.sin(t * 2), -8))
        away(th["broom_mark"], th["crate"])
        return
    put(th["crate"], at(.78, .84, 0), (0, 0, 2))
    lean = 1.0 * math.sin(t * 2.1)                                         # it stands there very well. Nearly
    f = t - G.STAMP
    if f > 0:
        lean += 5 * math.exp(-5 * f) * math.sin(f * 22)
    d = t - G.TIP - .55
    whole = G.THUD - G.TIP - .55
    if d > 0:
        k = min(1, d / whole)
        lean = -(3.5 * smooth(k, 0, .25) + 3 * smooth(k, .32, .55) + 79.5 * max(0, (k - .45) / .55) ** 2.6)
    if d >= whole:
        e = d - whole
        lean = -86 + 6 * abs(math.sin(e * 13)) * math.exp(-7 * e)
    foot = at(1.26, .84, .0 + .365 * smooth(-lean, 30, 84))
    put(b, foot, (0, lean, 0))
    M = b.rotation_euler.to_matrix()
    if t >= G.STAMP:
        put(th["broom_mark"], foot + M @ Vector((0, -.028, 1.078)), (0, lean - 5, 0))
    else:
        away(th["broom_mark"])
    face = foot + M @ Vector((0, -.040, 1.078))
    if t < G.TIP + .3:
        u = G.STAMP
        p, r = strike([(G.FINE, at(1.10, .60, .58), (40, 0, 0)), (u - .40, at(1.13, .50, 1.00), (55, -12, 0)), (u - .12, at(1.12, .42, 1.34), (60, -12, 0)), (u, face, (86, 0, 0)), (u + .12, face, (86, 0, 0)), (u + .32, at(1.00, .46, .74), (50, 0, 0)), (u + .56, at(1.00, .56, .50), (30, 0, 0))], t)
    else:
        p, r = strike([(G.TIP + .3, at(1.00, .56, .50), (30, 0, 0)), (G.TIP + .8, at(1.10, .60, .54), (20, 0, 0)), (G.THUD, at(1.18, .60, .62), (20, 0, 0)), (G.THUD + .6, at(1.18, .62, .48), (16, 0, 0))], t)
    put(th["stamp"], p, r)
    grab(oz, "arm1", p + th["stamp"].rotation_euler.to_matrix() @ Vector((0, 0, .150)), 1, .14, .05)


_ = Matrix, stage, wardrobe
