"""Season 1, episode 11, "Oops! That's My Money": Otto wants money back that he never sent. All he has is a picture of it.

How the trick comes out: Pip pays a picture with a picture. Both are drawings in wax crayon on a light page, big enough for a phone: Otto's is
a coin with a smile and an arrow, Pip's is a coin with a beak and feet. Until Otto turns his screen round, we only see a golden light fly over,
so for a moment we believe that Pip has really paid. A pigeon sees all of it, and learns. Run it with show.py.
"""

import math

import bits
import bpy
import locations
import numpy as np
import rig
import wardrobe
from kit import ball, box, circle, cyl, gradient, lathe, light, lin, plate, tube
from mathutils import Vector
from stage import holder, pop
from trio import put as hang
from trio import ring_path

PAUSES = {"a1": 0.9, "a2": .35, "b1": .35, "c1": .35, "d1": 1.25, "e1": .35, "f1": 1.55, "g1": 2.0, "g2": 2.05, "h1": 1.2, "i1": .50, "j1": .85, "j2": 2.4}
CUT = {}
PARK, STALL = 200.0, 230.0
OTTO, PIP, MISO = (-.80, -.05, 0), (.02, -.05, 0), (.80, .40, .285, -6)
GONE, OUT, AWAY = (-4.5, .6, 0), (4.5, .6, 0), (4.5, .4, .285, 0)                                    # Otto and Pip wait here while they are not in the picture
RAIL = .775                                                                # the top of the bench, where a pigeon sits


def ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def script(S, E):
    c = CUT
    c |= dict(SEND=S("a2", -.20), NONE=S("b1", -.25), LOOK=S("c1", -.28), NICE=S("d1", -.34), SEE=E("c1", .10), SEE2=E("g2", .12), BACK=S("e1", -.22), DRAW=S("f1", -1.28), SAID=S("f1", -.14), SENT=E("f1", .06), EYE=E("f1", .46), GOT=S("g1", -.58), TURN=S("g2", -1.75), SHOW=S("g2", -.30),
              SAME=S("h1", -.32), WINK=S("i1", -.30), SHOP=S("j1", -.74), CARD=S("j2", -.62))
    c |= dict(SHUT=.88, DUCK=E("j1", .70), UP=E("j1", 1.12))
    G, END = type("G", (), c), E("j2", 2.1)
    return dict(
        end=END, wear="scarf", cast={"park": ("pip", "otto", "miso"), "stall": ("otto",)},
        shots=[
            (0, ("park", (-.58, -2.95, .96), (-.60, -2.72, .96), (-.58, 0, .82), (-.60, 0, .83), 50, 3.2)),                # nothing left but a moth
            (G.SEND, ("park", (-.40, -3.40, .92), (-.39, -3.18, .92), (-.40, 0, .78), (-.39, 0, .79), 46, 4.0)),
            (G.NONE, ("park", (-.10, -2.62, .86), (-.11, -2.45, .87), (-.10, 0, .82), (-.11, 0, .83), 50, 2.8)),
            (G.LOOK, ("park", (-.80, -3.00, .84), (-.80, -2.82, .82), (-.80, 0, .65), (-.80, 0, .64), 50, 4.5)),            # picture one
            (G.SEE, ("park", (-.80, -2.16, .74), (-.80, -2.06, .72), (-.80, -.6, .56), (-.80, -.6, .55), 50, 5.0)),          # and now with nothing but the picture
            (G.NICE, ("park", (-.24, -2.95, .84), (-.23, -2.78, .85), (-.19, 0, .76), (-.18, 0, .77), 50, 4.5)),
            (G.BACK, ("park", (-.74, -2.10, 1.22), (-.75, -1.85, 1.18), (-.80, 0, .80), (-.80, 0, .80), 46, 2.4)),
            (G.DRAW, ("park", (.14, -2.45, .62), (.10, -2.25, .68), (.02, 0, .90), (.02, 0, .90), 46, 2.8)),                 # very busy
            (G.EYE, ("park", (.74, -1.75, 1.00), (.76, -1.45, 1.00), (.78, .3, .95), (.79, .3, .97), 50, 2.2)),              # did he really?
            (G.GOT, ("park", (-.80, -2.70, .90), (-.80, -2.45, .90), (-.80, 0, .80), (-.80, 0, .80), 50, 2.8)),
            (G.TURN, ("park", (-.66, -2.60, .92), (-.70, -2.30, .92), (-.80, 0, .74), (-.80, 0, .74), 50, 3.2)),
            (G.SHOW, ("park", (-.80, -2.98, .84), (-.80, -2.74, .82), (-.80, 0, .65), (-.80, 0, .64), 50, 4.5)),            # picture two
            (G.SEE2, ("park", (-.80, -2.16, .74), (-.80, -2.06, .72), (-.80, -.6, .56), (-.80, -.6, .55), 50, 5.0)),
            (G.SAME, ("park", (.17, -2.72, .84), (.17, -2.56, .85), (.17, 0, .80), (.17, 0, .81), 50, 2.8)),
            (G.WINK, ("park", (.72, -2.15, .96), (.74, -1.98, .97), (.78, .3, .88), (.78, .3, .89), 50, 2.6)),
            (G.SHOP, ("stall", (.04, -3.70, .94), (.03, -3.48, .94), (.04, 0, .74), (.03, 0, .74), 50, 4.5)),                 # a new customer
            (G.CARD, ("stall", (-.06, -3.30, .92), (-.08, -3.06, .90), (-.06, 0, .72), (-.08, 0, .71), 50, 4.5)),            # picture three
        ],
        otto=[
            (0, dict(at=OTTO, phone=0, mood="panic", to="us", front="up", side="up", tilt=-9, nod=-5, shake=.9)), (.55, dict(tilt=6, mood="sad", nod=2)), (S("a1", -.05), dict(mood="panic", tilt=-8, nod=-8, hop=True)), (S("a1", .7), dict(tilt=9, mood="sad", side="chin")),
            (G.SEND, dict(mood="plead", to=(22, 20, 0), front="give", side="hug", lean=0, tilt=7, nod=2)), (S("a2", .7), dict(front="point", mood="sad", tilt=-6, nod=5)), (S("a2", 1.3), dict(mood="plead", front="hug", tilt=6)),
            (G.NONE, dict(at=GONE)), (G.LOOK, dict(at=OTTO, mood="proud", to="us", front="box", side="box", tilt=-5, nod=-4, hop=True)), (S("c1", .5), dict(mood="greedy", tilt=6, nod=0)), (E("c1", .05), dict(mood="smug", tilt=-4, nod=3)), (E("c1", .45), dict(mood="sweet", tilt=4)),
            (G.NICE, dict(at=(-.98, -.05, 0), to="right", mood="sweet")),
            (G.BACK, dict(at=OTTO, mood="plead", to=(8, 10, 4), front="give", side="give", tilt=-7, nod=-3, back=1, hop=True)), (S("e1", .55), dict(front="point", tilt=6, mood="bossy", nod=3)), (S("e1", 1.0), dict(front="up", side="up", mood="panic", nod=-6, tilt=-6, hop=True, shake=.6)),
            (G.DRAW, dict(at=GONE, back=0)),
            (G.GOT, dict(at=OTTO, mood="shock", to="down", front="box", side="box", tilt=0, nod=10)), (G.GOT + .30, dict(mood="greedy", hop=True, nod=4)), (S("g1", -.04), dict(mood="sweet", to="up", nod=-9, tilt=-10, hop=True)), (S("g1", .55), dict(tilt=10, nod=4, to="down", mood="sweet")), (E("g1", -.1), dict(tilt=-7, nod=2)),
            (G.TURN, dict(mood="sweet", to=(0, 0, -14), nod=10, tilt=-4)), (G.TURN + .40, dict(mood="think", nod=14, tilt=4)), (G.TURN + .80, dict(tilt=16, nod=12, mood="think")), (G.TURN + 1.22, dict(mood="shock", tilt=0, nod=6)),
            (G.SHOW, dict(mood="angry", to="us", tilt=4, nod=0, hop=True)), (S("g2", .5), dict(mood="shock", tilt=-6, nod=-3, shake=.5)), (E("g2"), dict(mood="sulk", tilt=3, nod=4)),
            (G.SAME, dict(at=GONE)), (G.SHOP, dict(at=(-.36, -.05, 6), mood="sweet", to=(26, 20, 0), front="box", side="chin", tilt=-5, nod=0)), (S("j1", .1), dict(tilt=6, nod=4)), (S("j1", .8), dict(tilt=-5, nod=-2)), (E("j1", .15), dict(mood="plead", tilt=4, nod=2)),
            (G.DUCK + .15, dict(mood="greedy", tilt=-6, nod=-4)), (G.UP + .25, dict(mood="think", tilt=5, nod=6)),
            (G.CARD, dict(at=(-.28, -.05, 0), mood="calm", to=(0, 0, -16), side="box", nod=11, tilt=-4)), (S("j2", -.1), dict(mood="sad", to="us", nod=3, tilt=6)), (S("j2", .8), dict(tilt=-5, nod=7)), (E("j2", .25), dict(mood="sulk", to=(26, 20, 2), nod=2, tilt=4)), (E("j2", 1.05), dict(mood="sad", to="us", tilt=-6, nod=6)),
        ],
        pip=[
            (0, dict(at=OUT, mood="calm", R="down", L="down", phone=0)),
            (G.SEND, dict(at=PIP, mood="shock", to="left", tilt=6, nod=-3, hop=True, L="up")), (S("a2", .7), dict(mood="worried", tilt=-6, nod=3, L="chest")), (E("a2", -.1), dict(mood="unsure", tilt=3)),
            (G.NONE, dict(mood="calm", to="screen", R="high", screen=1, phone=1, L="chest", tilt=-6, nod=3)), (S("b1", .05), dict(mood="doubt", tilt=6, nod=5)), (S("b1", .7), dict(mood="unsure", to="us", L="up", tilt=-5, nod=0)), (E("b1", -.05), dict(L="chest", tilt=3, nod=3)),
            (G.LOOK, dict(at=OUT)),
            (G.NICE, dict(at=(.10, -.05, -4), phone=0, R="down", L="chest", mood="calm", to=(-20, -16, -8), nod=9, tilt=-8)), (S("d1", .1), dict(mood="happy", tilt=5, nod=6)), (S("d1", .8), dict(mood="joy", to="us", tilt=-6, nod=0)), (E("d1"), dict(mood="happy", to=(-20, -16, -8), nod=5, tilt=4)),
            (G.BACK, dict(at=OUT)),
            (G.DRAW, dict(at=PIP, phone=1, screen=0, R="chest", L="chest", mood="brave", to=(-4, -4, -14), nod=12, tilt=-6)), (G.DRAW + .55, dict(tilt=7, nod=14)), (G.DRAW + .85, dict(tilt=-5, nod=11, mood="calm")), (S("f1", -.12), dict(mood="joy", to="us", nod=-2, tilt=5, L="up", hop=True)),
            (S("f1", .7), dict(tilt=-5, mood="happy", L="talk")), (G.SENT - .05, dict(mood="joy", to=(-14, -14, 10), nod=-5, hop=True)),
            (G.EYE, dict(at=OUT)), (G.SAME, dict(at=(.10, -.05, 0), mood="happy", to="us", phone=0, R="hip", L="high", tilt=-5, nod=2)), (S("h1", .1), dict(tilt=6, nod=4)), (E("h1", .02), dict(mood="joy", tilt=-3, nod=0, hop=True)),
            (G.WINK, dict(at=OUT)),
        ],
        miso=[
            (0, dict(at=AWAY, mood="asleep", to=(0, 0, 0), nod=14, tilt=6)), (G.EYE, dict(at=MISO, mood="asleep", nod=12, tilt=6)), (G.EYE + .22, dict(mood="wide", to=(-16, -14, 2), nod=-3, tilt=-2, speed=1.6)), (G.EYE + .60, dict(to="us", tilt=4)),
            (G.GOT, dict(at=AWAY)), (G.WINK, dict(at=MISO, mood="dry", to=(-14, -10, 0), tilt=-4, nod=2)), (S("i1", -.05), dict(to="us", tilt=3, nod=0)), (S("i1", .8), dict(tilt=-4, nod=4, paw="out")), (E("i1", -.1), dict(mood="kind", tilt=3, nod=6)), (E("i1", .2), dict(paw="rest")),
        ],
        tips=[(S("c1", .55), E("d1", -.1), "Clue: a picture is not a payment"), (S("i1", -.05), E("i1", .45), "Money by mistake? Let your bank reverse it")],
        cues=[(.05, "sad", .7), (G.SHUT, "chomp", .5), (G.SEND, "cut"), (G.NONE, "cut"), (G.LOOK + .12, "tada", .7), (G.NICE, "cut"), (G.BACK, "cut"), (G.DRAW, "tap", .8), (G.DRAW + .55, "tap", .8), (G.SENT, "rush", .8), (G.EYE + .22, "ting"), (G.GOT + .25, "coin"), (G.GOT + .42, "coin", .6),
              (G.TURN, "cut", .6), (G.TURN + 1.22, "boing", .6), (G.SHOW + .05, "shock", .8), (G.SAME, "pop"), (G.WINK, "cut"), (G.SHOP, "cut"), (G.DUCK, "slide", .5), (G.UP + .05, "pop"), (G.CARD, "cut"), (E("j2", .15), "sad", .8), (E("j2", 1.0), "chomp", .35)],
        moods=[(0, 1), (G.NONE, 2), (G.LOOK, 1), (G.BACK, 0), (G.DRAW, 2), (G.GOT, 2), (G.TURN, 0), (G.SAME, 2), (G.SHOP, 1)],
        silent=[(G.EYE, G.GOT + .2), (G.TURN + .1, S("g2", -.05)), (G.DUCK, S("j2", -.05))],
        places=[(0, END, "park", False)],
    )


# ------------------------------------------------------------------ costume: a long striped scarf

def scarf(root, body):
    red, cream = "#E8403A", "#FFF3DC"
    p = np.asarray(ring_path(wardrobe.HEAD, (0, .16), .505, off=.022))
    n = len(p); parts = 14
    for i in range(parts):
        a, b = i * n // parts, (i + 1) * n // parts
        hang(tube([p[j % n] for j in range(a, b + 1)], .050, (red, cream)[i % 2], "fabric", smooth=False), root)
    for i in range(6):                                                     # the end that hangs down in front
        z = .445 - i * .048
        hang(box((-.105 - .006 * i, body(-.105, z) - .030, z), (.105, .036, .052), (red, cream)[i % 2], "fabric", r=.012, rot=(0, 7, 0)), root, "body")


wardrobe.COSTUME["scarf"] = scarf


# ------------------------------------------------------------------ the park

def park(X, bench):
    """Early autumn: a path, grass, round trees, hills. The same park for the bench and for the shop a little further on."""
    r = np.random.default_rng(int(X))
    sky = box((X, 9.5, 3.4), (26, .1, 11), "#FFFFFF", r=0); sky.data.materials[0] = gradient("#A6DEFF", "#0A5FD6"); next(n for n in sky.data.materials[0].node_tree.nodes if n.type == "EMISSION").inputs[1].default_value = 1.35
    box((X, 3.9, -.06), (26, 11.6, .10), "#79C24E", "fabric", r=0)
    box((X, -1.55, -.055), (26, 3.5, .11), "#EBCB98", "plaster", r=.02)                     # the path
    for i in range(26):
        ball((X + r.uniform(-2.2, 2.2), r.uniform(-1.6, .05), .0), r.uniform(.010, .022), ("#D9B47C", "#F6E2BE", "#C79F6A")[i % 3])
    for x, y, a, h, c in ((-4.6, 8.0, 3.6, 2.0, "#8FD06A"), (.6, 8.6, 4.4, 2.3, "#7CC45C"), (5.0, 8.0, 3.4, 1.8, "#98D672")):
        ball((X + x, y, -.3), (a, 1.0, h), c)
    for x, z, k in ((-2.3, 4.5, .9), (1.9, 5.1, 1.1), (4.6, 4.2, .8), (-.4, 3.7, .55)):
        for dx, dz, q in ((-.55, 0, .32), (0, .12, .46), (.55, 0, .34)):
            ball((X + x + dx * k, 9.2, z + dz * k), (q * k * 1.25, .05, q * k), "#FFFFFF", "soft")
    trees = ((-2.35, 3.2, 1.0, "#F2A12E"), (-1.15, 4.9, 1.1, "#5FB64A"), (.15, 4.2, .9, "#F4C33A"), (1.45, 3.4, 1.0, "#EE7F35"), (2.7, 4.6, 1.2, "#5FB64A"), (-3.5, 4.6, 1.2, "#6CBF50"))
    for x, y, k, c in trees if bench else tuple((-x + .2, y, k, c) for x, y, k, c in trees):
        cyl((X + x, y, .55 * k), .085 * k, 1.3 * k, "#8A5A37", "wood")
        for dx, dy, z, q in ((0, 0, 1.62, .58), (-.38, .1, 1.35, .40), (.40, -.05, 1.38, .42), (.10, -.2, 2.02, .38)):
            ball((X + x + dx * k, y + dy, z * k), q * k, c, "leafy")
    for i in range(16):                                                    # bushes along the meadow, and flowers
        ball((X - 3.2 + i * .42, 1.9 + .25 * (i % 3), .10), (.30, .26, .24 + .07 * (i % 2)), ("#4FA544", "#62B450")[i % 2], "leafy")
    for i in range(30):
        x, y = r.uniform(-2.3, 2.3), r.uniform(.75, 1.6)
        cyl((X + x, y, .06), .005, .12, "#4FA544", bevel=0); ball((X + x, y, .13), (.026, .026, .018), ("#FFFFFF", "#FF7F9C", "#FFD83A")[i % 3], "soft")
    if bench:
        wood, iron = "#C27B45", "#2F4A46"
        for i in range(4):
            box((X + .02, .24 + i * .115, .262), (2.50, .100, .040), wood, "woodx", r=.012)
        for z, y in ((.43, .665), (.57, .685), (.71, .705)):
            box((X + .02, y, z), (2.50, .038, .115), wood, "woodx", r=.012, rot=(-8, 0, 0))
        for x in (-1.12, .02, 1.16):
            for y in (.24, .60):
                cyl((X + x, y, .12), .022, .25, iron, "shiny")
            tube([(X + x, .62, .24), (X + x, .70, .45), (X + x, .745, .74)], .020, iron, "shiny")
        cyl((X + 1.75, 1.15, 1.0), .030, 2.0, iron, "shiny"); ball((X + 1.75, 1.15, 2.08), .13, "#FFF3D6", "lamp"); cyl((X + 1.75, 1.15, 2.20), .10, .05, iron, "shiny")
    sun = light((X - 3, -4, 6), 3, "#FFF0D2", 1, aim=(X, .5, .5)); sun.data.type = "SUN"; sun.data.angle = .12
    return {"normal": [light((X - 1.9, -2.7, 2.7), 60, "#FFE9CC", 1.3, aim=(X, 0, .8)), light((X + 2.4, -2.5, 1.5), 26, "#CFE4FF", 1.7, aim=(X, 0, .8)),
                       light((X + 1.6, 1.5, 2.6), 46, "#FFD08A", .7, aim=(X, 0, .8)), sun]}


locations.SETS["park"] = (PARK, lambda: park(PARK, True))
locations.SETS["stall"] = (STALL, lambda: park(STALL, False))
for _p in ("park", "stall"):
    locations.LIGHT["day"][_p] = [(62, "#FFEBD0"), (30, "#D6E8FF"), (60, "#FFD08A"), (4.2, "#FFEBC6")]
    locations.LIGHT["day"]["sky"][_p] = ("#B5D6F8", .55)


GOLD, EDGE = "#FFE400", "#E08A00"


# ------------------------------------------------------------------ three drawings in wax crayon

def crayon(pts, colour, r=.011, seed=0, closed=False):
    """A wobbly, fat line on the page, in units of the page's width."""
    p = np.array(pts, float)
    g = np.random.default_rng(seed).normal(0, .0035, (len(p), 2))
    o = tube([(x + a, 0, z + b) for (x, z), (a, b) in zip(p, g)], r, colour, "matt", closed=closed, smooth=False)
    o.scale, o.location.y = (1, .25, 1), -.004 - .005 * (r < .019)           # pressed flat; lines lie on top of filled places
    return o


def ring(x, z, a, b=None, n=34, turns=1.06):
    return [(x + a * math.cos(q + 1), z + (b or a) * math.sin(q + 1)) for q in np.linspace(0, 2 * math.pi * turns, int(n * turns))]


def filled(x, z, a, colour, b=None, gap=.026, r=.021, seed=0):
    """An oval filled the way children do it: one long line up and down that nearly stays inside."""
    b, out, up = b or a, [], 1
    for q in np.arange(-a * .93, a * .94, gap):
        h = b * math.sqrt(max(0, 1 - (q / a) ** 2)) * .93
        out += [(x + q - .006, z - up * h), (x + q + .006, z + up * h)]; up = -up
    return holder("fill", [plate([(x + a * .97 * math.cos(q), z + b * .97 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .002, colour, "soft", (0, -.001, 0), r=.001), crayon(out, colour, r, seed)])


def page(w, parts):
    """A drawing on white, .66 as high as wide, seen from the front."""
    e = holder("page", [box((0, .004, 0), (1, .012, .66), "#FFFDF6", "soft", r=.004), *parts])
    e.scale = (w,) * 3
    return e


def smile(x, z, a, colour, r=.012, seed=1):
    return crayon([(x + a * math.cos(q), z + a * .8 * math.sin(q)) for q in np.linspace(math.pi * 1.10, math.pi * 1.90, 12)], colour, r, seed)


def otto_coin(w):
    ink, red = "#7A4A12", "#E8262A"
    x, z = -.215, .0
    arrow = [(.10, .0), (.20, .012), (.30, -.004), (.42, .0)]
    return page(w, [filled(x, z, .235, GOLD, seed=3), crayon(ring(x, z, .248), ink, .013, 4), crayon(ring(x, z, .200), EDGE, .008, 5), ball((x - .085, -.014, z + .065), (.022, .010, .034), ink), ball((x + .085, -.014, z + .065), (.022, .010, .034), ink), smile(x, z - .015, .130, ink, .014),
                    crayon(arrow, red, .022, 6), crayon([(.325, .095), (.43, .0), (.325, -.095)], red, .022, 7)])


def pip_coin(w):
    ink, blue = "#1F4FC4", "#1F4FC4"
    x, z = -.04, .005
    heart = [(.345 + .0062 * 16 * math.sin(q) ** 3, .165 + .0062 * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))) for q in np.linspace(0, 2 * math.pi, 30)]
    feet = [crayon([(x + s * .10, z - .225), (x + s * .11, z - .275), (x + s * .17, z - .285), (x + s * .11, z - .275), (x + s * .06, z - .290)], "#F47A1C", .014, 9) for s in (-1, 1)]
    tuft = [crayon([(x + d * .2, z + .215), (x + d, z + .300)], ink, .012, 11) for d in (-.045, 0, .045)]
    wings = [crayon([(x + s * .215, z + .02), (x + s * .30, z + .07), (x + s * .335, z + .15)], ink, .015, 12) for s in (-1, 1)]
    eyes = [ball((x + s * .085, -.014, z + .055), (.034, .009, .042), "#FFFFFF", "soft") for s in (-1, 1)] + [ball((x + s * .080, -.022, z + .050), (.018, .007, .024), "#14203F") for s in (-1, 1)]
    beak = [plate([(-.055, .0), (0, .030), (.055, .0), (0, -.045)], .004, "#F47A1C", "soft", (x, -.020, z - .035), r=.002)]
    return page(w, [filled(x, z, .215, GOLD, seed=13), crayon(ring(x, z, .228), ink, .013, 14), crayon(ring(x, z, .188), EDGE, .007, 16), *feet, *tuft, *wings, *eyes, *beak, smile(x, z - .050, .085, ink, .014),
                    plate([(a, b) for a, b in heart], .004, "#F23A5E", "soft", (0, -.006, 0), r=.002), crayon([(-.43, -.27), (-.25, -.275), (.10, -.300), (.43, -.27)], "#4FB04A", .012, 15)])


def bread(w):
    ink, crust = "#6B330A", "#D9801F"
    loaf = [(.36 * math.cos(q), -.01 + (.20 if math.sin(q) > 0 else .15) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 44)]
    fill, up = [], 1
    for q in np.arange(-.335, .336, .025):
        h = math.sqrt(max(0, 1 - (q / .36) ** 2)); fill += [(q - .006, -.01 - up * (.15 if up > 0 else .20) * h * .93), (q + .006, -.01 + up * (.20 if up > 0 else .15) * h * .93)]; up = -up
    cuts = [crayon([(d - .035, .060), (d + .035, .150)], "#FFF0CC", .028, 20 + i) for i, d in enumerate((-.16, 0, .16))]
    steam = [crayon([(d, .225), (d + .018, .250), (d, .275), (d + .018, .300)], "#9AA6B8", .009, 30) for d in (-.10, .10)]
    foot = [crayon([(.40, -.285), (.40 + dx, -.225)], "#E8508A", .009, 31) for dx in (-.035, 0, .035)]              # signed by the artist
    return page(w, [plate(loaf, .002, crust, "soft", (0, -.001, 0), r=.001), crayon(fill, crust, .022, 21), crayon(loaf, ink, .014, 22, closed=True), *cuts, *steam, *foot, *[ball((s * .09, -.022, -.025), (.022, .009, .030), ink) for s in (-1, 1)], smile(0, -.055, .070, ink, .016)])


# ------------------------------------------------------------------ props

def tablet():
    """Otto's big phone. Two drawings fit on its screen; `show_page` picks one."""
    e = holder("tablet", [box((0, .010, 0), (.440, .022, .310), "#2A2340", "shiny", r=.010), cyl((0, .024, 0), .050, .006, "#8E5BE0", "shiny", rot=(90, 0, 0)), *[ball((s * .018, .028, .010), (.008, .004, .012), "#FFFFFF", "soft") for s in (-1, 1)]])
    pages = [otto_coin(.405), pip_coin(.405)]
    for p in pages:
        p.parent = e; p.location = (0, -.006, 0)
    return e, pages


def purse():
    """A red purse with a golden clasp, wide open. Its opening points up at rest."""
    gold = "#F2B52A"
    e = holder("purse", [lathe((0, 0, 0), [(.01, -.118), (.05, -.112), (.085, -.094), (.110, -.064), (.120, -.030), (.114, .005), (.098, .032), (.080, .050), (.070, .050), (.095, .010), (.060, -.05), (.01, -.06)], "#C2143F", "velvet"), tube([(.078 * math.cos(q), .078 * math.sin(q), .052) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .015, gold, "metal", closed=True), cyl((0, -.118, -.030), .040, .016, "#FFC21F", "shiny", rot=(90, 0, 0)), cyl((0, -.124, -.030), .028, .016, "#FFDE6B", "shiny", rot=(90, 0, 0)),
                         *[ball((s * .024, -.090, .078), .026, gold, "metal") for s in (-1, 1)]])
    return e


def moth():
    w = []
    for s in (-1, 1):
        o = holder("wing", [plate([(0, .01), (s * .050, .060), (s * .090, .050), (s * .085, .0), (s * .045, -.045), (0, -.02)], .003, "#F2DDB0", "soft", r=.002), ball((s * .055, -.004, .020), (.012, .004, .012), "#A9743A")])
        w.append(o)
    e = holder("moth", [*w, ball((0, 0, 0), (.011, .012, .036), "#8A5A2E"), *[tube([(0, 0, .03), (s * .018, -.005, .062)], .003, "#8A5A2E") for s in (-1, 1)]])
    return e, w


def wax():
    """Pip's yellow crayon, its tip up."""
    y = "#FFC812"
    return holder("crayon", [cyl((0, 0, 0), .024, .17, y, "matt"), cyl((0, 0, -.005), .0255, .105, "#2459D6", "matt", bevel=.002), lathe((0, 0, .085), [(.018, 0), (.006, .038), (.001, .041)], y)])


def empty_account():
    """What Pip's own phone says: a zero and a dashed place where a coin would be."""
    e = holder("zero", [box((0, 0, 0), (.0765, .002, .1565), "#FFFFFF", "soft", r=.006), box((0, -.001, .060), (.0765, .002, .036), "#1F9E8F", "soft", r=.004)])
    for o in (tube([(.0185 * math.cos(q), -.0035, -.012 + .027 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .0058, "#1B2A4A", closed=True),):
        o.parent = e
    return e


def spark():
    return holder("spark", [ball((0, 0, 0), .042, "#FFD23A", "glow"), ball((.060, 0, -.035), .027, "#FFC020", "glow"), ball((.110, 0, -.070), .016, "#FFB010", "glow"), ball((.150, 0, -.10), .009, "#FFB010", "glow")])


def leaves():
    return [holder("leaf", [plate([(0, .030), (.016, .008), (.006, -.020), (0, -.032), (-.006, -.020), (-.016, .008)], .002, c, "matt", r=.001)]) for c in ("#F29A2E", "#F4C33A", "#E8662E", "#F2B03A", "#E87F2E", "#F4C33A")]


# ------------------------------------------------------------------ the pigeon

def pigeon(hat=False):
    """Stands at the origin and looks at us, about .36 high. It thinks a lot and says nothing."""
    grey, dark, pink = "#93A3BE", "#4B5878", "#F0708A"
    body = holder("body", [ball((0, .035, .150), (.092, .135, .090), grey, "fabric", rot=(-16, 0, 0)), ball((0, -.045, .185), (.074, .072, .082), "#7F9BB8", "fabric"), plate([(-.040, 0), (.040, 0), (.055, -.13), (-.055, -.13)], .016, dark, "fabric", (0, .150, .135), (-62, 0, 0), r=.006)])
    wings = []
    for s in (-1, 1):
        w = holder("wing", [ball((s * .010, .045, -.045), (.026, .115, .066), "#A9B7CE", "fabric", rot=(-14, 0, 0)), *[box((s * .034, .060 + i * .038, -.050 - .010 * i), (.008, .015, .080 - .012 * i), dark, "fabric", r=.004, rot=(-14, 0, 0)) for i in (0, 1)]])
        w.location = (s * .080, .0, .195); w.parent = body; wings.append(w)
    neck = holder("neck", [lathe((0, 0, -.085), [(.064, 0), (.056, .022), (.050, .042)], "#3DB48E", "shiny"), lathe((0, 0, -.050), [(.052, 0), (.046, .020), (.040, .040)], "#8E62C8", "shiny")])
    head = holder("head", [ball((0, 0, .020), (.056, .058, .056), "#8496B4", "fabric"), ball((0, -.055, .016), (.018, .014, .010), "#FFFFFF"), ball((0, -.072, .002), (.013, .030, .011), "#3A3F52", "shiny")])
    jaw = holder("jaw", [ball((0, -.018, 0), (.010, .024, .006), "#3A3F52", "shiny")]); jaw.location = (0, -.050, -.010); jaw.parent = head
    lids, pupils = [], []
    for s in (-1, 1):
        ball((s * .032, -.034, .036), .0245, "#FF9A2E", "shiny").parent = head
        p = ball((s * .034, -.055, .036), (.0105, .006, .0125), "#16161D", "shiny"); p.parent = head; pupils.append(p)
        q = lathe((0, 0, 0), [(.0268 * math.cos(a), .0268 * math.sin(a)) for a in np.linspace(0, 1.55, 10)], "#71829F", "fabric")
        lid = holder("lid", [q]); lid.location = (s * .032, -.034, .036); lid.parent = head; lids.append(lid)
    if hat:                                                                # a baker's paper hat
        for o in (cyl((0, .004, .078), .038, .030, "#FFFFFF", "soft"), *[ball((.024 * math.cos(q), .004 + .020 * math.sin(q), .108), .026, "#FFFFFF", "soft") for q in np.arange(5) * 1.257]):
            o.parent = head
    legs = []
    for s in (-1, 1):
        legs += [cyl((s * .034, .020, .035), .008, .08, pink, bevel=0), *[tube([(s * .034, .015, .006), (s * .034 + d, -.030, .006)], .0065, pink) for d in (-.020, 0, .020)], tube([(s * .034, .015, .006), (s * .034, .045, .006)], .006, pink)]
    e = holder("pigeon", [body, neck, head, *legs])
    return dict(e=e, body=body, wings=wings, neck=neck, head=head, jaw=jaw, lids=lids, pupils=pupils)


def bird(p, at, turn=0.0, yaw=0.0, tilt=0.0, nod=0.0, lid=.35, fly=0.0, jaw=0.0, t=0.0, size=1.25):
    """lid 0 is wide open, 1 shut. fly 1 is wings up and beating."""
    bits.put(p["e"], at, (0, 0, turn), size)
    breathe = .004 * math.sin(t * 3.1)
    p["body"].location.z, p["body"].rotation_euler = breathe, (math.radians(-10 * fly), 0, 0)
    for s, w in zip((-1, 1), p["wings"]):
        w.rotation_euler = (0, math.radians(-s * fly * (70 + 50 * math.sin(t * 40))), math.radians(s * 20 * fly))
    fwd = -.030 * abs(math.sin(math.radians(nod)))
    p["neck"].location, p["neck"].rotation_euler = (0, -.060 + fwd * .5, .300 + breathe), (math.radians(nod * .25 + 8), 0, math.radians(yaw * .3))
    p["head"].location, p["head"].rotation_euler = (0, -.068 + fwd, .305 + breathe - .0011 * abs(nod)), [math.radians(a) for a in (nod, tilt, yaw)]
    p["jaw"].rotation_euler = (math.radians(32 * jaw), 0, 0)
    shut = max(lid, next((1 - abs(t - b) / .09 for b in np.arange(1.7, 60, 2.9) if abs(t - b) < .09), 0))
    for o in p["lids"]:
        o.rotation_euler = (math.radians(-25 + 125 * shut), 0, 0)


def jerk(keys, t, n=.11):
    """A bird's way to move: still, then there. keys: [(time, (values))]."""
    v = np.array(keys[0][1], float)
    for a, w in keys[1:]:
        if t > a:
            v = v + (np.array(w, float) - v) * ease((t - a) / n)
    return v


def shop():
    """A bakery for one pigeon."""
    red, cream, wood = "#E8483F", "#FFF6E4", "#C98B50"
    parts = [box((0, 0, .25), (.74, .34, .50), "#2FA59A", "matt", r=.012), *[box((-.30 + i * .12, -.174, .25), (.10, .010, .42), "#38B9AC", r=.006) for i in range(6)], box((0, -.02, .515), (.84, .44, .035), wood, "woodx", r=.010),
             *[cyl((s * .375, y, .90), .016, .78, cream, "shiny") for s in (-1, 1) for y in (-.15, .15)]]
    for i in range(8):                                                     # striped roof with a wavy edge
        c, x = (red, cream)[i % 2], -.42 + .06 + i * .103
        parts += [box((x, -.04, 1.335), (.103, .52, .022), c, r=.004, rot=(22, 0, 0)), ball((x, -.285, 1.222), (.0515, .016, .050), c)]
    loaf = lambda x, y, z, a, b, c="#D98B3A": [ball((x, y, z), (a, b, b * .75), c, "leafy"), *[box((x + d * a, y - b * .45, z + b * .60), (.012, b * .9, .012), "#FBE3B4", r=.004, rot=(-25, 0, 24)) for d in (-.45, 0, .45)]]  # noqa: E731
    parts += loaf(.235, -.13, .565, .105, .062) + loaf(.245, .02, .565, .10, .060, "#C8742C") + loaf(.235, -.05, .640, .095, .058, "#E39A45")
    parts += [ball((0, -.05, 1.555), (.17, .06, .085), "#D98B3A", "leafy"), *[box((d, -.105, 1.585), (.020, .020, .085), "#FBE3B4", r=.006, rot=(0, 28, 0)) for d in (-.08, 0, .08)], cyl((0, -.05, 1.46), .012, .12, cream)]      # the sign
    return holder("shop", parts)


def things():
    def park_():
        t, pages = tablet(); m, w = moth()
        return dict(tablet=t, pages=pages, purse=purse(), moth=m, moth_w=w, wax=wax(), zero=empty_account(), spark=spark(), leaves=leaves(), bird=pigeon(), gold=light((PARK, 0, -5), 0, "#FFC93A", .05))

    def stall():
        t, pages = tablet()
        return dict(tablet2=t, pages2=pages, shop=shop(), bird2=pigeon(True), card=bread(.40), leaves2=leaves(), crumb=ball((0, 0, -9), (.040, .028, .022), "#D98B3A", "leafy"))
    return {"park": park_, "stall": stall}


# ------------------------------------------------------------------ what moves

def spline(p):
    return rig.spline([np.array(q, float) for q in p], 24)


def show_page(pages, i):
    for j, p in enumerate(pages):
        for o in p.children_recursive:
            o.hide_render = j != i


def grip(x, thing, half, k=1.0, arms=("arm1", "arm6"), olds=None):
    """Otto's two front arms hold a flat thing by its left and right edge."""
    bpy.context.view_layer.update()
    M = x.arm.matrix_basis.inverted() @ thing.matrix_basis
    c = M.to_translation()
    for arm in arms:
        s = 1 if arm == "arm1" else -1
        ends = sorted((M @ Vector((h * half, .030, 0)) for h in (-1, 1)), key=lambda v: -s * v.x)
        e = ends[0]                                                        # the edge on this arm's side
        out = Vector((s * .08, .03, -.06))
        tip = e + (c - e) * .22
        q = spline([(s * .12, -.05, .44), (s * .34, -.14, .26), tuple(e + out), tuple(e + Vector((s * .020, .012, .02))), (tip.x, tip.y + .004, tip.z + .035)])
        if olds is not None and k < 1:
            q = np.asarray(olds[arm]) * (1 - k) + np.asarray(q) * k
        x.tip[arm] = x.reach(arm, q, under=((0, 0, -1), (0, -1, 0)))


def drift(th, X, t):
    for i, o in enumerate(th):
        u = (t * .24 + i * .47) % 2.4
        bits.put(o, (X - 1.5 + i * .62 + .22 * math.sin(t * 1.3 + i * 2), .95 + .22 * (i % 3), 2.3 - u), (40 * math.sin(t * 2.1 + i), 60 * math.sin(t * 1.3 + i), 50 * t + i * 60), 1.5)


def act(t, c, show):
    G = type("G", (), CUT)
    (park_scene if show.place == "park" else stall_scene)(t, G, show)


def park_scene(t, G, show):
    th, otto, pip = show.th, show.x["otto"], show.x["pip"]
    X = Vector((PARK, 0, 0))
    drift(th["leaves"], PARK, t)
    olds = {"arm1": show.a["otto"].get("front", t), "arm6": show.a["otto"].get("side", t)}
    th["pip_phone"].scale = (1.2,) * 3
    bits.away(th["purse"], th["moth"], th["wax"], th["spark"], th["tablet"], th["zero"])
    th["gold"].data.energy = 0
    me = lambda x, p: x.arm.matrix_basis @ Vector(p)  # noqa: E731
    # ---------------------------------------- the pigeon
    look = [(0, (-35, 0, 0, .25)), (.45, (-30, 12, -8, .05)), (1.12, (-20, 0, 6, .55)), (1.5, (0, -8, 0, .5)),
            (G.SEND, (-40, 0, 0, .35)), (G.SEND + .55, (35, 10, 0, .3)), (G.SEND + 1.15, (-40, -12, 0, .3)), (G.SEND + 1.8, (0, 8, 0, .55)),
            (G.NONE, (-30, 15, 10, .1)), (G.NONE + .7, (-30, -15, 14, .1)), (G.NONE + 1.4, (0, 0, 0, .5)),
            (G.LOOK, (-35, -10, 10, .2)), (G.LOOK + .9, (-25, 20, 16, .0)), (G.LOOK + 1.7, (0, 0, 0, .55)),
            (G.NICE, (-45, 20, 14, .1)), (G.NICE + .7, (-35, -20, 14, .1)), (G.NICE + 1.3, (-20, 0, 24, .4)), (G.NICE + 1.6, (-20, 0, -4, .4)), (G.NICE + 1.85, (-20, 0, 20, .4)),
            (G.BACK, (-30, 0, 0, .3)),
            (G.DRAW, (0, 0, 34, .25)), (G.DRAW + .45, (-14, 16, 38, .05)), (G.DRAW + .8, (14, -14, 38, .0)), (G.DRAW + 1.1, (0, 0, 0, .0)), (G.DRAW + 2.1, (0, 14, 0, .0)), (G.SENT + .05, (-40, 0, -14, .0)),
            (G.EYE, (0, 0, 0, .3)), (G.GOT, (-30, 0, 0, .1)), (G.GOT + .8, (-30, 16, 0, .1)), (G.GOT + 1.5, (0, 0, 0, .5)), (G.TURN, (-40, 10, 0, .3)), (G.SHOW, (-30, -12, 10, .2)), (G.SHOW + 1.2, (0, 0, 0, .55)),
            (G.SAME, (-25, 0, 10, .2)), (G.SAME + .7, (-25, 18, 0, .2)), (G.SAME + 1.2, (0, 0, 24, .4)), (G.SAME + 1.45, (0, 0, -6, .4)), (G.WINK, (30, 10, 0, .4))]
    yaw, tilt, nod, lid = jerk(look, t)
    back = lambda x: X + Vector((x, .745, RAIL))  # noqa: E731
    at, size, fly, jaw = back(-.30), 1.45, 0.0, 0.0
    if t < G.SEND:
        snap = pop(t, G.SHUT - .22, .18) * (1 - ease((t - G.SHUT) / .08))
        at, size, jaw = back(-.27) + Vector((0, 0, .03 * abs(math.sin(t * 20)) * (G.SHUT < t < G.SHUT + .4))), 1.45, snap
    elif t < G.NONE:
        at = back(-.37)
    elif t < G.LOOK:
        at = back(.38)
    elif t < G.NICE:
        at = back(-.32)
    elif t < G.BACK:
        at = back(-.34)
    elif G.DRAW <= t < G.EYE:                                              # the best seat in the park
        at = bits.on(pip, "head", (0, .03, 1.045)); size = 1.3
    elif G.SAME <= t < G.WINK:
        at = back(.52)
    elif t >= G.WINK or G.EYE <= t < G.GOT:
        at = back(.42)
    bird(th["bird"], at, 0, yaw, tilt, nod, lid, fly, jaw, t, size)
    if G.EYE + .2 < t < G.GOT:                                             # she has seen a lot, but not this
        show.x["miso"].face(lids=2 + 32 * pop(t, G.EYE + .22, .22))
    # ---------------------------------------- an empty purse, and who lived there
    if t < G.SEND:
        k = .018 * math.sin(t * 24) * (t < .8)
        otto.tip["arm1"] = otto.reach("arm1", spline([(.12, -.05, .44), (.34, -.16, .30), (.54, -.30, .48), (.57, -.36, .72 + k), (.52, -.38, .83 + k), (.46, -.40, .80 + k)]), under=((0, 0, -1), (0, -1, 0)))
        tip = Vector(otto.tip["arm1"][-1])
        p = me(otto, (tip.x - .03, tip.y - .05, tip.z - .06))
        bits.put(th["purse"], p, (8 * math.sin(t * 24) * (t < .8), 180 + 10 * math.sin(t * 17) * (t < .8), 0), 1.35)
        k = ease(t / G.SHUT)
        if t < G.SHUT + .02:
            a, b = p + Vector((-.03, -.24, -.16)), me_bird(th["bird"])
            m = a.lerp(b, k) + Vector((.05 * math.sin(t * 9) - .05 * math.sin(math.pi * k), -.40 * math.sin(math.pi * k), .05 * math.sin(t * 13) * (1 - k)))          # in front of the purse, so we see it go
            bits.put(th["moth"], m, (0, 20 * math.sin(t * 11), 0), 1.25 * (1 - .55 * ease((t - G.SHUT + .12) / .12)))
            for s, w in zip((-1, 1), th["moth_w"]):
                w.rotation_euler = (0, 0, math.radians(s * 62 * math.sin(t * 31)))
    # ---------------------------------------- very busy: what it makes there, only the pigeon can see
    if G.DRAW <= t < G.EYE:
        busy = 1 - ease((t - G.SAID) / .15)
        L, R = [np.array([(h * .262, -.015, .625), (h * .275, -.235, .500), (h * .085, -.395, .455)]) for h in (1, -1)]
        L = L + np.array([[0], [.35], [1]]) * np.array((.035 * math.sin(t * 27), -.02, .05 + .050 * math.sin(t * 19)))
        pip.tip["R"] = pip.reach("wing.R", R, under=(1, 0, 0))
        pip.tip["L"] = pip.reach("wing.L", L * busy + np.asarray(show.a["pip"].get("L", t)) * (1 - busy), under=(-1, .2, 0))
        bits.put(th["pip_phone"], me(pip, (-.005, -.400, .490)), (14, 3 * math.sin(t * 23) * busy, 176), 1.9)
    # ---------------------------------------- Pip's own account
    if G.NONE <= t < G.LOOK:
        th["pip_phone"].scale = (1.9,) * 3
        show_on(th["zero"], th["pip_phone"])
    # ---------------------------------------- Otto's big phone
    tb = th["tablet"]
    show_page(th["pages"], 0 if t < G.GOT else 1)
    O = Vector(otto.arm.location)
    if G.LOOK <= t < G.NICE:
        up = pop(t, G.LOOK + .06, .32)
        bits.put(tb, O + Vector((0, -.60, .362 + .038 * (t >= G.SEE) - .55 * (1 - up) + .008 * math.sin(t * 5))), (-6, 3 * math.sin(t * 3.2), 0))
        grip(otto, tb, .22)
    elif G.NICE <= t < G.BACK:
        bits.put(tb, X + Vector((-.36, -.62, .58 + .012 * math.sin(t * 4))), (-6, 3 * math.sin(t * 3), 20))
        grip(otto, tb, .22, arms=("arm6", "arm1"))
    elif G.GOT <= t < G.SAME:
        if t < G.TURN:
            hug = ease((t - G.GOT - .42) / .25)
            sway = math.sin((t - G.GOT) * 6) * hug
            bits.put(tb, O + Vector((.035 * sway, -.60 + .10 * hug, .31 + .04 * hug + .012 * abs(sway))), (14 - 10 * hug, 7 * sway, 180))
        elif t < G.SHOW:
            over = ease((t - G.TURN - .50) / .35)                          # the other way up it is still a picture
            bits.put(tb, O + Vector((0, -.60, .37 + .05 * math.sin(math.pi * over))), (16, 180 * over, 180))
        else:
            k = ease((t - G.SHOW) / .28)
            bits.put(tb, O + Vector((.007 * math.sin(t * 40) * (t < G.SHOW + 1.0), -.60, .362 + .038 * (t >= G.SEE2))), (-6, 2.5 * math.sin(t * 3.4), 180 * (1 - k)))
        grip(otto, tb, .22)
        if t < G.SHOW:
            g = ease((t - G.GOT - .18) / .12) * (1 - .55 * ease((t - G.TURN) / .8))
            th["gold"].location = tb.location + Vector((0, .03 if t < G.TURN else .02, .22)); th["gold"].data.energy = 3.2 * g * (1 + .15 * math.sin(t * 21))
    tb.scale = (1.25 if G.SEE <= t < G.BACK or t >= G.SEE2 else 1.1,) * 3
    # ---------------------------------------- what flies over, and what it was made with
    if G.SENT <= t < G.EYE:
        k = (t - G.SENT) / .50
        g = Vector(th["pip_phone"].location) + Vector((0, -.08, .10))
        bits.put(th["spark"], g + Vector((-1.25 * k, 0, .42 * math.sin(k * 1.9))), (0, -20 + 40 * k, 0), 1.4 * min(1, .3 + 3 * k))
    elif G.GOT <= t < G.GOT + .24:
        k = (t - G.GOT) / .22
        bits.put(th["spark"], (O + Vector((.75, -.55, 1.25))).lerp(tb.location + Vector((0, .0, .15)), k), (0, -75, 0), 1.3 * (1 - .5 * k))
    if G.SAME <= t < G.WINK:
        tip = me(pip, pip.tip["L"][-1])
        bits.put(th["wax"], tip + Vector((-.005, -.05, .065)), (0, 14 + 7 * math.sin(t * 6), 0), 1.45)


def me_bird(p):
    bpy.context.view_layer.update()
    return p["head"].matrix_world @ Vector((0, -.10, -.008))


def show_on(screen, phone):
    """A picture on a phone's glass."""
    bpy.context.view_layer.update()
    screen.rotation_mode, screen.scale = "QUATERNION", phone.scale
    screen.location, screen.rotation_quaternion = phone.matrix_basis @ Vector((0, -.0135, 0)), phone.matrix_basis.to_quaternion()


def stall_scene(t, G, show):
    th, x = show.th, show.x["otto"]
    X = Vector((STALL, 0, 0))
    drift(th["leaves2"], STALL, t)
    back = .22 if t < G.CARD else .50                                        # room for his arm, which curls in front of the counter
    bits.put(th["shop"], X + Vector((.60, back, 0)))
    bits.away(th["tablet2"], th["card"], th["crumb"])
    show_page(th["pages2"], 0)
    # ---------------------------------------- first one eye, then the other, then a long thought
    look = [(G.SHOP, (-40, 0, 0, .35)), (G.SHOP + .6, (-50, 0, 12, .2)), (G.SHOP + 1.3, (-25, 24, 14, .1)), (G.SHOP + 2.0, (-62, -20, 14, .1)), (G.DUCK - .55, (0, 0, 0, .6)), (G.UP, (-25, 0, 0, .3)), (G.UP + .6, (-25, 0, -6, .5)),
            (G.CARD, (-42, 0, 0, .35)), (G.CARD + .9, (-42, 16, 8, .3)), (G.CARD + 1.6, (0, 0, 0, .55)), (G.CARD + 2.5, (10, 0, 46, .5)), (G.CARD + 2.75, (10, 0, 0, .5)), (G.CARD + 3.5, (0, -12, 0, .6))]
    yaw, tilt, nod, lid = jerk(look, t, .13)
    down = ease((t - G.DUCK) / .22) * (1 - pop(t, G.UP, .26))
    bird(th["bird2"], X + Vector((.45, back + .10 * down, .50 - .52 * down)), -8, yaw, tilt, nod, lid, 0, 0, t, 1.45)
    O = Vector(x.arm.location)
    if t < G.CARD:
        bits.put(th["tablet2"], O + Vector((.16, -.56, .46 + .010 * math.sin(t * 4))), (-5, 2.5 * math.sin(t * 3), 24))
        grip(x, th["tablet2"], .22)
        if t >= G.UP:                                                       # what it has found under the counter
            b = me_bird(th["bird2"])
            bits.put(th["card"], b + Vector((-.02, -.03, -.165)), (-4, 3 * math.sin(t * 7), -10), .44)
    else:
        nib = ease((t - G.CARD - 9) / .3)
        bits.put(th["card"], O + Vector((0, -.60, .360 + .010 * math.sin(t * 2.6) + 0 * nib)), (-6, 2.5 * math.sin(t * 2.2), 0), .47)
        grip(x, th["card"], .5)
        if t > G.CARD + 2.75:                                               # the baker has real bread
            b = me_bird(th["bird2"])
            bits.put(th["crumb"], b + Vector((0, -.012, 0)), (0, 12 * math.sin(t * 9), 0), max(.01, 1 - ease((t - G.CARD - 4.2) / .3)))


_ = lin, circle
