"""Season 1, episode 8, "The Apartment with One Tiny Problem": Otto sells a flat by the sea that nobody may visit.

How the trick comes out: one camera move. The flat is a real little doll's house with real little furniture, so the camera can glide through
it like a commercial, and then back out of its window until Otto stands there with the whole flat in his arms. Inside, everything is
measured in the flat's own meters, K of them to one of ours; `r` and `Place` turn one into the other. The purple sofa is the tip of his arm
from the first picture on. Run it with show.py.
"""

import math

import bits
import bpy
import numpy as np
import rig
import stage
import wardrobe
from kit import ball, box, cyl, gradient, lathe, light, plate, sheet, text, tube
from mathutils import Matrix, Vector
from stage import DEN, holder, pop
from trio import put as hang
from trio import ring_path

PAUSES = {"a1": .55, "a2": .30, "b1": .40, "c1": .35, "d1": .45, "e1": .40, "f1": 1.35, "g1": 2.80, "h1": 3.0, "i1": .55, "j1": .55, "k1": 1.60}
CUT = {}
K = .1                                                                     # one meter inside the flat
FLAT = Vector((0, -.56, .525))                                             # where its floor is while he holds it up to his eye
OTTO, PIP, MISO = (.095, .05, 0), (-.69, -.20, 10), (.92, .10, .285, -14)
OUT, GONE = (-2.6, .2, 0), (3.4, .6, 0)                                     # Pip and Otto wait here while they are not in the picture


def r(x, y, z):
    """A point inside the flat (right, towards the sea, up), as a place in the den."""
    return (FLAT.x + x * K, FLAT.y + y * K, FLAT.z + z * K)


def ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def script(S, E):
    c = CUT
    c |= dict(SEA=S("a2", -.12), WOW=S("b1", -.24), NO=S("c1", -.20), WHAT=S("d1", -.28), SOFA=S("e1", -.20), HELLO=E("e1", .12), WAVES=S("f1", -.22), EYE=E("f1", .14), WINK=S("g1", -.42), MOVE=E("g1", -.16), LOWER=S("h1", -.34),
              TINY=S("i1", -.34), VISIT=S("j1", -.30), HAT=S("k1", -1.30))
    c |= dict(PEEK=c["EYE"] + .55, COIN=S("j1") * .45 + E("j1") * .55, LIT=E("k1", .62))
    G, END = type("G", (), c), E("k1", 2.5)
    return dict(
        end=END, wear="agent", cast={"den": ("pip", "otto", "miso")},
        shots=[
            (0, ("den", r(1.00, -2.05, 1.20), r(.50, -1.60, 1.40), r(-.25, 2.3, 1.55), r(.25, 2.3, 1.55), 22, 24)),      # a commercial, apparently
            (G.SEA, ("den", r(-1.10, -1.90, .70), r(-.60, -.10, 1.45), r(-.35, 2.3, 1.75), r(-.55, 2.3, 1.70), 24, 24)),
            (G.WOW, ("den", (-.76, -2.62, .90), (-.75, -2.42, .90), (-.76, 0, .84), (-.75, 0, .85), 50, 2.4)),
            (G.NO, ("den", (.16, -2.50, .78), (.12, -2.20, .82), (.06, 0, .82), (.05, 0, .84), 46, 2.2)),
            (G.WHAT, ("den", (-.66, -2.05, .74), (-.66, -1.88, .76), (-.68, 0, .84), (-.68, 0, .85), 50, 2.4)),
            (G.SOFA, ("den", r(.10, -1.20, 1.15), r(.55, -.95, 1.05), r(1.25, 1.5, .95), r(1.25, 1.5, .98), 26, 20)),          # by a famous designer
            (G.WAVES, ("den", (-.72, -2.75, .84), (-.72, -2.60, .85), (-.66, 0, .82), (-.66, 0, .82), 50, 2.8)),
            (G.EYE, ("den", r(.42, -1.95, 1.50), r(.20, -1.85, 1.60), r(.05, 2.3, 1.62), r(-.10, 2.3, 1.70), 22, 24)),          # somebody looks in
            (G.WINK, ("den", (1.00, -2.25, .98), (1.00, -2.08, .98), (1.00, 0, .88), (1.00, 0, .88), 50, 2.6)),
            (G.MOVE, ("den", r(.20, -1.85, 1.60), (.04, -3.6, 1.0), r(-.10, 2.3, 1.70), (.04, 0, .7), 22, 24)),                # see `pull`
            (G.TINY, ("den", r(.25, 2.20, 2.75), r(-.05, 2.05, 2.65), r(-.10, -3.0, 1.45), r(-.10, -3.0, 1.50), 20, 18)),          # from inside, the other way round
            (G.VISIT, ("den", (-.60, -2.40, .84), (-.60, -2.20, .86), (-.60, 0, .82), (-.60, 0, .83), 50, 2.6)),
            (G.HAT, ("den", (-.20, -3.95, 1.06), (-.22, -3.78, 1.04), (-.20, 0, .84), (-.22, 0, .86), 50, 3.6)),                      # every room is taken
        ],
        otto=[
            (0, dict(at=OTTO, mood="sneaky", to="left", phone=0)), (G.WOW, dict(at=GONE)),
            (G.NO, dict(at=(.02, 0, 0), mood="sweet", to=(-10, -14, 0), front="wave", tilt=-8, nod=2, hop=True)), (S("c1", .50), dict(front="up", mood="sweet", to="us", tilt=6, nod=-4, back=1)), (S("c1", 1.0), dict(front="give", mood="greedy", tilt=-5, nod=6)), (E("c1", -.05), dict(mood="sweet", tilt=3, nod=0)),
            (G.WHAT, dict(at=GONE, mood="sneaky", back=0, front="floor", to=(0, -10, 0), tilt=0, nod=0)), (G.SOFA, dict(at=OTTO)), (G.WAVES, dict(at=GONE)),
            (G.EYE, dict(at=(.095, .09, 0), mood="calm", to=(0, 16, 0))), (G.PEEK, dict(at=(.095, .0, 0), mood="think")), (G.PEEK + .45, dict(to=(0, -24, -6))), (G.PEEK + .95, dict(to=(0, 24, -12))), (G.PEEK + 1.35, dict(mood="shock", to=(0, 0, 0))),
            (G.WINK, dict(at=GONE)), (G.MOVE, dict(at=(.095, .0, 0), mood="shock", to=(0, 0, 0))), (G.LOWER, dict(at=(.01, .0, 0), side="chin", mood="panic", to="us", nod=0, tilt=4)), (S("h1", .05), dict(mood="sad", to=(-10, -14, -4), nod=6, tilt=-7)), (S("h1", .8), dict(mood="plead", to="us", tilt=7, nod=2)), (E("h1"), dict(mood="sweet", tilt=-3, nod=8)),
            (G.VISIT, dict(at=GONE)), (G.HAT, dict(at=(.04, 0, 0), mood="bossy", to="us", nod=-4, tilt=0, hop=True)), (G.HAT + .34, dict(mood="shock", nod=8, tilt=5)), (G.HAT + .72, dict(mood="panic", nod=-2, tilt=-6)), (S("k1", -.05), dict(mood="sulk", to=(12, 14, 2), nod=4, tilt=5)),
            (S("k1", .55), dict(mood="proud", to="us", tilt=-5, nod=0)), (E("k1", .10), dict(mood="sweet", tilt=3, nod=3)), (G.LIT, dict(mood="shock", to=(0, 0, 14), nod=-4)), (G.LIT + .55, dict(mood="sulk", to="us", nod=6, tilt=-5)), (G.LIT + 1.1, dict(mood="sweet", tilt=4, nod=2)),
        ],
        pip=[
            (0, dict(at=OUT, mood="joy", R="high", screen=1, L="chest", to="screen")),
            (G.WOW, dict(at=PIP, mood="joy", to="screen", R="high", screen=1, L="up", nod=-3, tilt=-6, hop=True)), (S("b1", .45), dict(to="us", tilt=6, nod=3)), (S("b1", .9), dict(to="screen", L="chest", tilt=-5)), (E("b1"), dict(mood="happy", tilt=3, nod=5)),
            (G.NO, dict(at=OUT)),
            (G.WHAT, dict(at=PIP, mood="calm", to="screen", nod=8, tilt=-9, L="chest")), (S("d1", .1), dict(mood="unsure", L="look", nod=4, tilt=7)), (S("d1", .8), dict(tilt=-5, to=(-16, -16, -8))), (E("d1"), dict(mood="unsure", nod=7)),
            (G.SOFA, dict(at=OUT)),
            (G.WAVES, dict(at=PIP, mood="happy", to="screen", L="high", tilt=-6, nod=2)), (S("f1", .45), dict(mood="doubt", to="us", L="up", tilt=5, nod=0)), (S("f1", .22), dict(L="up")), (S("f1", .70), dict(L="high")), (S("f1", .95), dict(L="up")), (S("f1", 1.18), dict(L="high")), (E("f1", .05), dict(mood="unsure", to="screen", L="up", tilt=-4)),
            (G.EYE, dict(at=OUT)), (G.WINK, dict(at=PIP, mood="calm", to="screen", nod=6, L="chest", tilt=-4)), (G.LOWER - .5, dict(mood="shock", to=(24, 16, -4), nod=0, tilt=5, hop=True)),
            (S("h1", .2), dict(mood="doubt", to=(24, 18, -12), nod=8, tilt=-6)), (S("h1", .9), dict(tilt=6, nod=12)), (E("h1"), dict(mood="unsure", tilt=-3)),
            (G.TINY, dict(at=(-.03, -1.26, 180), mood="happy", to=(0, 0, -6), nod=6, tilt=-5, L="down", R="down", phone=0)), (S("i1", .05), dict(to=(-16, -18, -6), tilt=6)), (S("i1", .7), dict(to=(3, 16, -8), tilt=-5, mood="calm")), (E("i1"), dict(to=(0, 0, 0), nod=2, mood="sly")),
            (G.VISIT, dict(at=(-.60, -.10, 4), mood="brave", to="us", L="talk", R="low", nod=4, tilt=-5)), (S("j1", .4), dict(tilt=5, nod=-2)), (G.COIN - .1, dict(mood="sly", L="chest", tilt=-6, nod=4)), (E("j1"), dict(mood="happy", nod=0, tilt=4, hop=True)),
            (G.HAT, dict(at=OUT)),
        ],
        miso=[
            (0, dict(at=(2.9, .1, .285, 0), to="us")), (G.WINK, dict(at=MISO, mood="bored", to=(-20, -14, 0), nod=3, tilt=-3)), (G.WINK + .30, dict(mood="dry", to="us", tilt=4, nod=0)), (S("g1", .2), dict(tilt=-4, nod=4)), (E("g1", -.08), dict(mood="kind", paw="out", tilt=3, nod=0)),
            (G.MOVE, dict(at=(2.9, .1, .285, 0), mood="dry", paw="rest", tilt=0)),
            (G.HAT, dict(at=(-.72, -.30, .285, 6), mood="bored", to=(22, 16, 4), paw="rest", nod=0)), (S("k1", .3), dict(mood="dry", to="us", tilt=-4)), (G.LIT - .30, dict(to=(24, 16, 10), paw="out", tilt=3)), (G.LIT + .5, dict(mood="kind", to="us", paw="rest", tilt=-3)),
        ],
        tips=[(S("c1", .1), E("c1", .30), "Clue: pay before you can visit"), (E("k1", .45), END, "See it first. Then pay")],
        cues=[(0, "ting"), (G.SEA, "cut"), (G.WOW, "pop"), (G.NO, "cut"), (S("c1", 1.0), "coin", .5), (G.WHAT, "cut"), (G.SOFA, "ting", .5), (G.HELLO + .1, "squeak", .6), (G.WAVES, "cut"), (G.PEEK - .25, "slide", .6), (G.PEEK + .1, "shock"), (G.WINK, "pop"), (G.MOVE - .12, "creak", .7), (G.LOWER, "boing", .6),
              (S("h1", -.1), "sad", .6), (G.TINY, "cut"), (G.VISIT, "cut"), (G.COIN, "coin", .6), (G.HAT + .30, "splat"), (G.HAT + .72, "squeak"), (G.LIT, "tick"), (G.LIT + .05, "ting", .7)],
        moods=[(0, 1), (G.WOW, 2), (G.NO, 0), (G.WHAT, 2), (G.SOFA, 1), (G.EYE, 0), (G.MOVE, 1), (G.LOWER, 0), (G.VISIT, 2), (G.HAT, 1)],
        silent=[(G.EYE, G.MOVE), (G.HAT, S("k1", -.1))],
        places=[(0, G.WOW, "beach", False), (G.SOFA, G.WAVES, "beach", False), (G.EYE, G.PEEK - .2, "beach", False)],
    )


# ------------------------------------------------------------------ costume

def agent(root, body):
    """White collar and a huge golden key on a red ribbon: an estate agent, more or less."""
    wardrobe.collar(root, "#F7FAFC", .032)
    y = min(body(0, z) for z in (.42, .36, .30, .25)) - .030
    hang(tube([(s * q, yy, z) for s in (-1, 1) for q, yy, z in (((.120, body(.12, .47) - .030, .485), (.05, y + .004, .440)) if s < 0 else ((.05, y + .004, .440), (.120, body(.12, .47) - .030, .485)))], .013, "#E0304A", "fabric", smooth=False), root, "body")
    hang(tube([(.050 * math.cos(a), y, .385 + .050 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)], .017, "#FFC21F", "shiny", closed=True), root, "body")
    hang(cyl((0, y, .262), .0165, .165, "#FFC21F", "shiny"), root, "body")
    for z, w in ((.190, .070), (.228, .052)):
        hang(box((w / 2, y, z), (w, .026, .024), "#FFC21F", "shiny", r=.005), root, "body")


wardrobe.COSTUME["agent"] = agent


# ------------------------------------------------------------------ the flat, in its own meters

WIN = (-1.85, .75, .14, 2.78)                                              # the window to the sea: left, right, bottom, top
DOOR_ = (1.80, 3.10)                                                       # the opening in front: half its width, and its top


def wall(x0, x1, y0, y1, z0, z1, colour, finish="matt"):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), colour, finish, r=.01)


def flat():
    """Real small furniture in a house as big as a shoebox. Returns the house and the parts that change."""
    cream, pink, trim, teal, brass = "#F6EBDD", "#FF8FA6", "#FFFFFF", "#1F9E8F", "#C99A3B"
    shell, room, tidy = [], [], []
    # walls: cream inside, pink outside, with the two openings
    l, rr, b, t = WIN
    for y0, y1, colour, f in ((2.30, 2.34, cream, "plaster"), (2.34, 2.40, pink, "matt")):
        shell += [wall(-2.6, l, y0, y1, 0, 3.9, colour, f), wall(rr, 2.6, y0, y1, 0, 3.9, colour, f), wall(l, rr, y0, y1, t, 3.9, colour, f), wall(l, rr, y0, y1, 0, b, colour, f)]
    w, h = DOOR_
    for y0, y1, colour, f in ((-2.34, -2.30, cream, "plaster"), (-2.40, -2.34, pink, "matt")):
        shell += [wall(-2.6, -w, y0, y1, 0, 3.9, colour, f), wall(w, 2.6, y0, y1, 0, 3.9, colour, f), wall(-w, w, y0, y1, h, 3.9, colour, f)]
    for s in (-1, 1):
        shell += [box((s * 2.58, 0, 1.95), (.04, 4.68, 3.9), cream, "plaster", r=.005), box((s * 2.63, 0, 1.95), (.06, 4.80, 3.9), pink, r=.01)]
    shell += [box((0, 0, 3.93), (5.2, 4.7, .05), "#FFFFFF", r=.005), box((0, 0, -.10), (5.30, 4.80, .10), "#8A5A2B", r=.01), box((0, -.10, -.22), (6.0, 5.5, .16), "#62B84F", "fabric", r=.06)]
    # frames round both openings
    for x0, x1, z0, z1, y in ((l, rr, b, t, 2.28), (-w, w, .04, h, -2.42)):
        shell += [box((x, y, (z0 + z1) / 2), (.11, .16, z1 - z0 + .2), trim, r=.02) for x in (x0, x1)] + [box(((x0 + x1) / 2, y, z), (x1 - x0 + .11, .16, .11), trim, r=.02) for z in ((z0, z1) if y > 0 else (z1,))]
    # in front: shutters, flowers, a roof, a chimney, and the sticker that nobody took off
    for s in (-1, 1):
        shell += [box((s * 2.22, -2.46, 1.72), (.56, .07, 2.55), teal, r=.02), *[box((s * 2.22, -2.51, .66 + i * .235), (.44, .05, .12), "#27B8A6", r=.02, rot=(28, 0, 0)) for i in range(10)]]
        shell += [box((s * 2.20, -2.62, .12), (.86, .28, .26), "#9A6238", r=.03)]
        shell += [ball((s * (1.88 + i * .16), -2.64 - .05 * (i % 2), .34 + .06 * (i % 2)), .10, ("#FFD21F", "#FF5470", "#FFFFFF")[i % 3]) for i in range(5)]
    ridge, half = 1.75, 2.66
    for y in (-2.37, 2.37):
        shell.append(plate([(-half, 0), (half, 0), (0, ridge)], .05, pink, "matt", (0, y, 3.9), r=.005))
    a = math.degrees(math.atan2(ridge, half)); long = math.hypot(ridge, half) + .42
    for s in (-1, 1):
        for i in range(6):                                                 # rows of tiles
            q = (i + .5) / 6 * long - .02
            x, z = s * q * math.cos(math.radians(a)), 3.9 + ridge + .07 - q * math.sin(math.radians(a))
            shell.append(box((x, 0, z + .03), (long / 6 + .10, 5.35, .11), ("#E8483F", "#F2604F")[i % 2], r=.04, rot=(0, s * (a - 3), 0)))
    shell += [tube([(0, -2.70, 5.78), (0, 2.70, 5.78)], .12, "#C9302B"), box((1.45, .2, 5.55), (.62, .62, 1.25), "#F7E4CF", r=.03), box((1.45, .2, 6.20), (.78, .78, .14), "#C9302B", r=.03)]
    star = [((.62 if i % 2 else .74) * math.cos(i * math.pi / 14), (.62 if i % 2 else .74) * math.sin(i * math.pi / 14)) for i in range(28)]
    shell += [plate(star, .03, "#FFE03A", "soft", (0, -2.50, 4.58), r=.005), text("3+", (0, -2.54, 4.56), .78, "#D5202B", depth=.01)]
    # the room
    room += [box((-2.43 + i * .347, 0, -.025), (.340, 4.66, .05), "#D9A871", "woody", r=.006) for i in range(15)]
    room += [cyl((-.35, .55, .012), 1.42, .024, "#FFFDF6", "fabric", bevel=.01), cyl((-.35, .55, .016), 1.22, .024, "#EFE2CB", "fabric", bevel=.01)]
    room += [cyl((-.45, .55, .40), .55, .05, "#F4F1EC", "marble"), cyl((-.45, .55, .36), .50, .03, brass, "brass"), cyl((-.45, .55, .19), .07, .36, brass, "brass"), cyl((-.45, .55, .04), .30, .04, brass, "brass")]
    room += [lathe((-.45, .55, .425), [(.10, 0), (.20, .06), (.24, .13), (.22, .13), (.10, .04), (.01, .03)], "#3D7FC4", "shiny"), *[ball((-.45 + .10 * math.cos(k * 2.1), .55 + .09 * math.sin(k * 2.1), .55 + .03 * (k == 3)), .075, "#FF9A2E") for k in range(4)]]
    # a cream armchair, so that the purple one looks like a choice
    c = holder("chair", [box((0, 0, .36), (.86, .84, .20), "#FFFFFF", "linen", r=.08), box((0, .36, .70), (.86, .20, .66), "#FFFFFF", "linen", r=.08, rot=(-8, 0, 0)), *[box((s * .44, .0, .50), (.16, .84, .36), "#F1E8DC", "linen", r=.07) for s in (-1, 1)],
                         *[cyl((x * .34, y * .32, .13), .025, .26, brass, "brass") for x in (-1, 1) for y in (-1, 1)], box((.05, .20, .62), (.44, .14, .40), teal, "velvet", r=.06, rot=(-18, 8, 0))])
    c.location, c.rotation_euler = (-1.72, .95, 0), (0, 0, math.radians(52))
    room.append(c)
    # a palm, taller than a guest
    room.append(lathe((-2.12, 1.50, 0), [(.20, 0), (.28, .42), (.30, .46), (.26, .46), (.01, .42)], "#FFFFFF", "shiny"))
    for i in range(11):
        q, up = i * 2.4, .25 * (i % 3)
        room.append(tube([(-2.12, 1.50, .44), (-2.12 + .10 * math.cos(q), 1.48 + .07 * math.sin(q), 1.35 + up), (-2.12 + .42 * math.cos(q), 1.44 + .22 * math.sin(q), 1.95 + up), (-2.12 + .80 * math.cos(q) * (.45 if math.cos(q) < 0 else 1), 1.40 + .34 * math.sin(q), 1.62 + up)], .060, "#3F9E5A", "leafy", taper=(.3, .6, 1.5, .1)))
    # a picture above the sofa
    room += [box((1.66, 2.26, 2.50), (1.15, .06, 1.05), brass, "brass", r=.02), box((1.66, 2.225, 2.50), (1.02, .02, .92), "#FFF6E4", r=.005), cyl((1.48, 2.21, 2.58), .25, .012, "#FF7A5C", rot=(90, 0, 0)), cyl((1.82, 2.20, 2.36), .18, .012, "#2C5FA8", rot=(90, 0, 0)), box((1.66, 2.20, 2.16), (.80, .012, .05), "#FFC21F", r=.005)]
    # thin curtains that move
    for s, x in ((-1, l - .12), (1, rr + .12)):
        room.append(sheet(lambda u, v, x=x: (x + (u - .5) * .62, 2.16 + .055 * np.sin(u * 30), 3.05 - v * 3.0), 40, 3, "#FFFFFF", "fabric", thick=.012))
    room += [cyl((-.55, 2.16, 3.07), .025, 3.9, brass, "brass", rot=(0, 90, 0))]
    # the balcony's rail
    room += [box(((l + rr) / 2, 2.50, 1.02), (rr - l, .06, .05), "#FFFFFF", r=.01), *[cyl((l + .10 + i * .24, 2.50, .55), .014, .92, "#FFFFFF", bevel=0) for i in range(11)]]
    # a lamp of glass globes
    room += [cyl((-.45, .55, 3.60), .010, .70, brass, "brass"), cyl((-.45, .55, 3.89), .14, .04, brass, "brass"), tube([(-.45 + .34 * math.cos(q), .55 + .34 * math.sin(q), 3.26) for q in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .018, brass, "brass", closed=True),
             *[ball((-.45 + .34 * math.cos(q), .55 + .34 * math.sin(q), 3.15), .10, "#FFF3D6", "lamp") for q in np.arange(5) * 2 * math.pi / 5], *[tube([(-.45, .55, 3.27), (-.45 + .34 * math.cos(q), .55 + .34 * math.sin(q), 3.26)], .012, brass, "brass") for q in np.arange(5) * 2 * math.pi / 5]]
    # what makes an arm a sofa
    tidy += [cyl((x, y, .07), .035, .14, brass, "brass") for x in (1.15, 2.35) for y in (1.25, 1.72)]
    cushions = []
    for x, a_, colour in ((2.10, 10, "#FFC21F"), (1.62, -14, "#FF7A5C")):
        o = holder("cushion", [box((0, 0, 0), (.50, .17, .46), colour, "velvet", r=.075)])
        o.location, o.rotation_euler = (x, 1.76, .88), (math.radians(-14), math.radians(a_), 0)
        cushions.append(o)
    inside = holder("inside", room + tidy + cushions)
    e = holder("flat", shell + [inside])
    hole = [tube([(2.68, 1.45 + .50 * math.cos(q) * (1 + .09 * math.sin(7 * q)), .46 + .48 * math.sin(q) * (1 + .09 * math.cos(5 * q))) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .05, "#C98F58", closed=True)]
    for o in hole:
        o.parent = e
    lamp = holder("lamp", [ball((.0, 0, 0), .40, "#FFE08A", "glow"), cyl((0, 0, .42), .11, .14, brass, "brass")])
    dark = holder("dark", [ball((.0, 0, 0), .40, "#8C8678", "shiny"), cyl((0, 0, .42), .11, .14, brass, "brass")])
    cord = holder("cord", [cyl((0, 0, -1.3), .030, 2.6, "#FFF6E4", bevel=0), ball((0, 0, -2.7), .20, "#FFC21F", "shiny")])
    for o in (lamp, dark, cord):
        o.parent = e
    return dict(flat=e, inside=inside, cushions=cushions, hole=hole, lamp=lamp, dark=dark, cord=cord)


def postcard():
    """The ocean view, as big as the window and not one bit bigger than it must be."""
    w, h = 4.1, 3.5
    sky = box((0, 0, .45), (w - .2, .02, h - 1.1), "#FFFFFF", r=0); sky.data.materials[0] = gradient("#BFE9FF", "#1E8FF0")
    sea = box((0, -.01, -1.05), (w - .2, .02, 1.30), "#FFFFFF", r=0); sea.data.materials[0] = gradient("#0F7FB5", "#4FD0DC")
    boat = holder("boat", [plate([(-.20, 0), (.20, 0), (.13, -.09), (-.13, -.09)], .01, "#E8483F", "soft", r=.002), plate([(.01, .03), (.01, .42), (.17, .03)], .01, "#FFFFFF", "soft", r=.002), plate([(-.02, .03), (-.02, .34), (-.13, .03)], .01, "#FFF3D6", "soft", r=.002)])
    foam = [box((x, -.03, z), (.24, .01, .016), "#FFFFFF", "soft", r=.004) for x, z in ((-1.1, -.62), (-.2, -.80), (.9, -.66), (.35, -1.02), (-.75, -1.06), (1.35, -.95), (-1.5, -.86))]
    parts = [box((0, .03, 0), (w, .04, h), "#FFFFFF", r=.01), sky, sea, cyl((.75, -.015, .62), .24, .01, "#FFF7D0", "glow", rot=(90, 0, 0), bevel=0), boat, *foam, *[box((s * (w / 2 - .2), -.03, h / 2 - .1), (.75, .01, .26), "#E6DCC0", r=.002, rot=(0, s * 40, 0)) for s in (-1, 1)]]
    return dict(card=holder("card", parts), boat=boat, foam=foam)


def movie_camera():
    """The camera of this film. It looks at us, and a crank pulls it back."""
    dark, steel = "#3C5C96", "#D5DEE8"
    crank = holder("crank", [cyl((0, 0, .0), .022, .03, steel, "metal", rot=(90, 0, 0)), box((.045, .02, 0), (.10, .014, .020), steel, "metal", r=.004), cyl((.09, .045, 0), .016, .05, "#E8483F", "shiny", rot=(90, 0, 0))])
    crank.location, crank.rotation_euler = (.03, .085, 0), (0, 0, 0)
    parts = [box((0, 0, 0), (.26, .15, .18), dark, "shiny", r=.02), cyl((-.165, 0, -.01), .052, .09, "#15161C", "shiny", rot=(0, 90, 0)), cyl((-.215, 0, -.01), .066, .03, steel, "metal", rot=(0, 90, 0)), cyl((-.228, 0, -.01), .050, .012, "#14304F", "shiny", rot=(0, 90, 0)), ball((-.234, -.018, .010), (.004, .012, .012), "#FFFFFF", "glow"), crank, ball((.09, -.078, .055), .012, "#FF3B30", "glow")]
    reels = [holder("reel", [cyl((0, 0, 0), .088, .035, dark, "shiny", rot=(90, 0, 0)), cyl((0, -.016, 0), .070, .012, steel, "metal", rot=(90, 0, 0)), *[cyl((.040 * math.cos(q), -.024, .040 * math.sin(q)), .016, .006, dark, rot=(90, 0, 0), bevel=0) for q in np.arange(5) * 2 * math.pi / 5]]) for _ in range(2)]
    for o, x in zip(reels, (-.075, .085)):
        o.location = (x, 0, .165)
    legs = [tube([(0, 0, -.09), (.20 * math.cos(q), .20 * math.sin(q), -.70)], .014, "#B98A4E", "wood") for q in (-.5, 1.6, 3.6)]
    return dict(movie=holder("movie", parts + reels + legs), crank=crank, reels=reels)


def things():
    def den():
        th = flat() | postcard() | movie_camera()
        th["sun"] = light((DEN, 0, 0), 0, "#FFF1DA", .30, aim=(DEN, 0, -1))              # from the sea side
        th["top"] = light((DEN, 0, 0), 0, "#FFE9CC", .26, aim=(DEN, 0, -1))              # from the ceiling
        th["glow"] = light((DEN, 0, 0), 0, "#FFC46B", .03)
        th["coin"], th["seat"] = stage.coin(), holder("seat", [box((0, 0, .14), (.50, .44, .28), "#C98F58", r=.012), box((0, -.222, .14), (.10, .004, .28), "#EBD3A8", r=.001), box((0, 0, .282), (.10, .44, .004), "#EBD3A8", r=.001)])
        th["behind"] = box((DEN, -4.9, 1.5), (9, .1, 5), "#FFFFFF", r=0)         # what stands behind the camera, for the one view that looks back
        th["behind"].data.materials[0] = gradient("#C98A6A", "#7FA6C9")
        return th
    return {"den": den}


# ------------------------------------------------------------------ what moves

def spline(p):
    return rig.spline([np.array(q, float) for q in p], 24)


SOFA = [(1.75, 1.47, .42), (1.25, 1.45, .40), (.86, 1.43, .42), (.62, 1.41, .66), (.70, 1.39, .92), (.94, 1.38, .92), (.98, 1.37, .72)]     # it lies along the wall, its tip rolled up like an armrest
WAVE = [(1.85, 1.45, .42), (1.50, 1.40, .48), (1.24, 1.33, .80), (1.10, 1.26, 1.22), (1.02, 1.20, 1.62), (1.00, 1.15, 1.95), (1.04, 1.12, 2.20)]


def sofa(t, G):
    """The part of the arm inside the flat, in the flat's meters, and how much of it waves."""
    up = 0.0
    for a, b, much in ((.45, 1.15, .30), (G.HELLO - .05, G.PEEK + .30, 1.0), (G.LOWER + .5, G.LOWER + 1.3, .6)):
        up = max(up, much * ease((t - a) / .35) * ease((b - t) / .35 + 1 if b > t else 1 - (t - b) / .30))
    n = np.linspace(0, 1, len(SOFA))[:, None] ** 1.6
    p = np.array(SOFA) * (1 - up) + np.array(WAVE) * up
    return p + n * np.array((.42 * math.sin(t * 9.5) * max(0, up - .3) / .7, 0, .02 * math.sin(t * 2.3))), up


def act(t, c, show):
    th, G, x, pip, cat = show.th, type("G", (), CUT), show.x["otto"], show.x["pip"], show.x["miso"]
    off = Vector((DEN, 0, 0))
    inside = t < G.WOW or G.SOFA <= t < G.WAVES or G.EYE <= t < G.WINK or G.MOVE <= t < G.MOVE + 1.2 or G.TINY <= t < G.VISIT
    show.cam.data.clip_start = .004 if inside else .05
    # ---------------------------------------- where the flat is
    at, rot, hat, low_ = Vector(FLAT), (0, 0, 0), t >= G.HAT, 0.0
    if G.WOW <= t < G.SOFA or G.WAVES <= t < G.EYE or G.WINK <= t < G.MOVE:
        at = Vector((0, 0, -9))                                            # not in this picture; nobody may know yet
    elif G.LOWER <= t < G.TINY:
        k = ease((t - G.LOWER - .06) / .50)
        side = rig_spring(t - G.LOWER, 11)                                       # first aside, then down, so it passes his legs
        at = Vector((.40 * side, -.56 - .12 * side, .525 - .48 * k)); at.z = max(.045, at.z); rot = (0, 0, -5 * k); low_ = ease((t - G.LOWER) / .45)
    elif G.TINY <= t < G.VISIT:
        at = at + Vector((0, 0, .16))
    elif G.VISIT <= t < G.HAT:
        at = Vector((0, 0, -9))
    for o in (th["inside"], *th["inside"].children_recursive, *th["hole"]):
        o.hide_render = hat
    for o, on in ((th["lamp"], hat and t >= G.LIT), (th["dark"], hat and t < G.LIT), (th["cord"], hat)):
        for q in o.children:
            q.hide_render = not on
    e = th["flat"]
    if not hat:
        bits.put(e, at + off, rot, K)
    else:
        down = pop(t, G.HAT + .06, .26)
        tug = sum(math.sin(math.pi * min(1, max(0, (t - a) / .30))) for a in (G.HAT + .62, G.HAT + .98))
        bits.on(x, "bulb", (0, .055, .865 + .34 * (1 - down) + .045 * tug), (4, -4 + 3 * math.sin(t * 2.2) + 7 * tug, 0), e, K)
        cord = ease((t - G.LIT + .12) / .10) * (1 - ease((t - G.LIT - .05) / .2))
        th["lamp"].location = th["dark"].location = (.95, -2.15, 2.45)
        th["cord"].location = (-3.02, -2.62, 3.72 - .45 * cord)
        grab = show.a["miso"].share("paw", "out", t)                       # Miso has found the cord of the light
        th["cord"].rotation_euler = (0, math.radians(6 * math.sin(t * 2.7) * (1 - grab) + 9 * grab), 0)
        bpy.context.view_layer.update()
        if grab > .01:
            me = cat.arm.matrix_basis.inverted() @ (th["cord"].matrix_world @ Vector((-.1, -.25, -2.75)))
            old = np.asarray(show.a["miso"].get("paw", t))
            new = np.array([(.090, -.115, .42), (.20, -.24, .44), (me.x - .09, me.y - .06, me.z - .10), tuple(me)])
            cat.reach("leg.L", rig.resample(old, 12) * (1 - grab) + rig.resample(rig.spline(list(new), 24), 12) * grab, under=((0, 1, 0), (.9 * grab, 1 - grab, .5 * grab)))
    M = Matrix.Translation(at + off) @ Matrix.Diagonal((K, K, K, 1))
    # ---------------------------------------- light inside
    low = 1 - .35 * ease((t - G.MOVE - 1.0) / 1.5) * (t < G.TINY)
    for o, p, aim, power in ((th["sun"], (-.55, 2.05, 2.55), (-.2, -1.2, 0), 1.9), (th["top"], (.1, -.4, 3.80), (.1, .2, 0), 2.3)):
        o.location = M @ Vector(p); o.rotation_euler = (M @ Vector(aim) - o.location).to_track_quat("-Z", "Y").to_euler()
        o.data.energy = power * low * (at.z > 0 and not hat)
    th["glow"].data.energy = 6 * (hat and t >= G.LIT) * pop(t, G.LIT, .12)
    th["glow"].location = bits.on(x, "bulb", (.10, -.235, 1.12))
    bits.put(th["behind"], (DEN, -4.9 if G.TINY <= t < G.VISIT else -40, 1.5))
    # ---------------------------------------- his arms: one is the sofa, one carries the flat, one keeps the sea in place
    me = Vector(x.arm.location)
    own = lambda p: tuple(Vector(p) + off - me)  # noqa: E731
    if at.z > 0 and not hat:
        H = Matrix.Translation(at) @ Matrix.Diagonal((K, K, K, 1)) @ Matrix.Rotation(math.radians(rot[2]), 4, "Z")
        room, up = sofa(t, G)
        ins = [own(H @ Vector(p)) for p in room]
        x.reach("arm1", spline([(.12, -.05, .44), (.34, -.10, at.z - .08), own(H @ Vector((4.4, 2.2, .1))), own(H @ Vector((3.9, 1.5, .42))), own(H @ Vector((2.8, 1.47, .44))), *ins]), under=((0, 0, -1), (0, 0, -1)))
        for i, o in enumerate(th["cushions"]):
            o.location.z = .88 + .05 * up * abs(math.sin(t * 9.5)) - .1 * up
        z = at.z - .030 - .045
        free = np.asarray(rig.resample(show.a["otto"].get("side", t), 23))                                      # and when it stands on the floor, this arm is free
        x.reach("arm6", free * low_ + (1 - low_) * np.asarray(rig.resample(spline([(-.12, -.05, .44), (-.38, -.14, max(.12, z - .10)), own((at.x - .44, at.y + .12, z - .02)), own((at.x - .22, at.y - .02, z)), own((at.x + .02, at.y - .04, z)), own((at.x + .20, at.y, z + .005))]), 23)), under=((0, 0, -1), (-.5 * low_, -.5 * low_, 1 - low_)))
    elif hat:
        for arm, s in (("arm1", 1), ("arm6", -1)):
            q = [(s * .12, -.05, .44), (s * .40, -.14, .40), (s * .56, -.16, .62), (s * .47, -.16, .88)]
            hold_ = e.matrix_basis.to_translation() - me
            x.reach(arm, spline([*q, (hold_.x + s * .30, -.12, hold_.z + .12), (hold_.x + s * .285, -.16, hold_.z + .22 + .01 * math.sin(t * 5))]), under=((0, 0, -1), (-s, 0, 0)))
    # ---------------------------------------- the ocean view
    k = ease((t - G.PEEK + .30) / .55)
    card = Vector(r(-.55, 2.78, 1.62)).lerp(Vector((.62, -.16, .96 + .10 * low_)), k)
    if at.z < 0 or hat or G.TINY <= t < G.VISIT or G.WOW <= t < G.SOFA or G.WAVES <= t < G.EYE or G.WINK <= t < G.MOVE:
        card = Vector((0, 0, -9))
    bits.put(th["card"], card + off, (0, 7 * k + 2 * math.sin(t * 2.4) * k, 0), K)
    th["boat"].location = (-.95 + .13 * min(t, G.PEEK), -.04, -.38 + .02 * math.sin(t * 2.2)); th["boat"].rotation_euler = (0, math.radians(4 * math.sin(t * 1.9)), 0)
    for i, o in enumerate(th["foam"]):
        o.scale = (.6 + .5 * math.sin(t * 1.6 + i * 1.9), 1, 1)
    if card.z > 0 and t >= G.PEEK - .30:
        q = own(card + Vector((.03, .02, -.16)))
        x.reach("arm2", spline([(.13, .03, .44), (.36, .10, .40), (.60, .08, .56), (q[0] + .02, q[1] + .04, q[2] - .12), (q[0], q[1] + .02, q[2] + .04), (q[0] - .03, q[1] + .01, q[2] + .14)]), under=((0, 0, -1), (0, -1, 0)))
    # ---------------------------------------- Miso's camera, Pip's coin
    bits.put(th["movie"], (DEN + 1.28, -.24, .82) if G.WINK <= t < G.MOVE else (0, 0, -9), (0, 0, 66), 1.2)
    th["crank"].rotation_euler = (0, math.radians(360 * max(0, t - G.MOVE + .25)), 0)
    for o in th["reels"]:
        o.rotation_euler = (0, math.radians(-200 * t), 0)
    if G.VISIT <= t < G.HAT:
        tip = pip.arm.matrix_basis @ Vector(pip.tip["L"][-1])
        bits.put(th["coin"], tip + Vector((.0, -.05, .07)), (0, 0, 25 * math.sin(t * 3)), 1.7)
    else:
        bits.away(th["coin"])
    if G.MOVE <= t < G.TINY:
        pull(show, (t - G.MOVE) / (G.LOWER - .10 - G.MOVE), ease((t - G.LOWER) / (G.TINY - G.LOWER)))
    p = cat.arm.location
    bits.put(th["seat"], (p.x, p.y, 0), (0, 0, math.degrees(cat.arm.rotation_euler.z)))


def rig_spring(dt, w):
    return 0.0 if dt <= 0 else 1 - math.exp(-w * dt) * (math.cos(w * dt) + math.sin(w * dt))


def pull(show, k, near):
    """The one long move. The distance grows by the same factor in every moment, so a room and a house go by at the same pace.
    `near`: afterwards it creeps towards him a little, while he explains himself."""
    k, q = min(1.0, max(0.0, k)), .30                                      # a soft start, an even pace, a soft stop
    s = (k * k / (2 * q) if k < q else k - q / 2 if k < 1 - q else 1 - q - (1 - k) ** 2 / (2 * q)) / (1 - q)
    off = Vector((DEN, 0, 0))
    a, look_a = Vector(r(.20, -1.85, 1.60)), Vector(r(-.10, 2.3, 1.70))
    b, look_b = Vector((-.01, -3.72, .98)), Vector((-.01, -.33, .76))
    da, db = (a - look_a), (b - look_b)
    far = da.length * (db.length / da.length) ** s * (1 - .10 * near)
    way = (da.normalized() * (1 - s) + db.normalized() * s).normalized()
    look = look_a.lerp(look_b, ease(s * 1.2)) + Vector((.07 * ease(near * 2.5), 0, -.08 * near))
    cam = show.cam
    cam.location = look + way * far + off
    cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 22 + 22 * ease(s)
    cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = far, 24 * (3.2 / 24) ** s


_ = bpy
