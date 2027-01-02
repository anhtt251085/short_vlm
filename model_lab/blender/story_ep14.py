"""Season 1, episode 14, "The Money Tree": Otto sells a tree that grows money. Pip asks one simple question.

How the trick comes out: the tree is splendid from afar, and plastic, paper, and tape from near. Its leaves are play money with a smiling
octopus on them; behind his back Otto sticks them on again with three arms. Nobody explains that the cat sits in a flower pot, or that
the sign FOR SALE still hangs on the bare tree. Every leaf is where a function of time puts it, see `Crown`. Run it with show.py.
"""

import math

import bits
import brand
import bpy
import locations
import numpy as np
import rig
import stage
import wardrobe
from kit import add, box, circle, cyl, gradient, lathe, light, lin, paint, plate, sheet, tube
from locations import LIGHT
from mathutils import Matrix, Quaternion, Vector
from stage import ball, hold, holder, pop
from trio import empty, put, ring_path

PAUSES = {"a1": 1.30, "b1": .55, "c1": .45, "c2": .22, "d1": .80, "e1": .60, "f1": .50, "g1": .42, "h1": .62, "i1": 2.35, "j1": .50, "k1": .62, "l1": 2.30}
X = 200.0
OZ, BACK, TREE, WUB, POT = (-.66, -.05, 6), (-.50, -.20, 0), Vector((.34, .32, 0)), (1.04, -.20, -4), (1.80, .50, .300, -6)
CROWN, SIZE = Vector((.34, .30, 1.44)), Vector((.50, .34, .42))             # its middle, and its three radii
CUT = {}
O = Vector((X, 0, 0))

LIGHT["ep14"] = {"garden": [(66, "#FFE0B8"), (24, "#9FC0FF"), (74, "#FFC27E"), (50, "#8FB4FF")], "sky": {"garden": ("#7F97CC", .26)}}


def script(S, E):
    W = lambda k, q: S(k) + q * (E(k) - S(k))  # noqa: E731               # inside a line: 0 is its start, 1 its end
    c = CUT
    c |= dict(WOW=S("b1", -.36), PITCH=S("c1", -.30), SEAL=S("c2", -.12), NEAR=S("d1", -.62), ORGANIC=S("e1", -.34), THINK=S("f1", -.30), RAIN=S("g1", -.24), WHY=S("h1", -.40), HUSH=E("h1", .12), LOST=S("i1", -.36),
              WARN=S("j1", -.32), REAL=S("k1", -.42), BARE=S("l1", -1.95), LAST=S("l1", -.28))
    c.update(LEAF=c["HUSH"] + .30, LAND=c["HUSH"] + 1.48, SIGN=W("g1", .62), SPROUT=W("e1", .30), ALL=c["BARE"] + .55, STICK=c["LAST"] - .12, PUFF=E("l1", .75), TURN=W("k1", .30))
    G, END = type("G", (), c), E("l1", 2.45)
    up = (-26, -18, 11)                                                    # where Pip sees the crown
    return dict(
        end=END, wear="gardener", light="ep14", cast={"garden": ("pip", "otto", "miso")},
        shots=[
            (0, ("garden", (-.16, -4.15, 1.02), (-.14, -3.80, 1.04), (-.15, 0, .98), (-.14, 0, 1.00), 42, 4.0)),          # a magician waters his tree
            (G.WOW, ("garden", (.92, -3.05, .78), (.90, -2.85, .78), (.80, 0, 1.00), (.80, 0, 1.03), 42, 3.2)),
            (G.PITCH, ("garden", (-.10, -3.62, .92), (-.08, -3.48, .94), (-.11, 0, .93), (-.10, 0, .94), 42, 4.5)),       # the front of him smiles
            (G.SEAL, ("garden", (-.42, -2.95, .98), (-.38, -2.72, .98), (-.24, 0, .93), (-.25, 0, .93), 42, 3.8)),
            (G.NEAR, ("garden", (.78, -2.55, .86), (.82, -2.30, .86), (.90, 0, .88), (.91, 0, .88), 46, 3.0)),              # and from near
            (G.ORGANIC, ("garden", (-.48, -2.78, .96), (-.46, -2.58, .97), (-.48, 0, .94), (-.47, 0, .94), 46, 2.8)),
            (G.THINK, ("garden", (1.36, -3.25, .90), (1.38, -3.05, .90), (1.38, 0, .80), (1.39, 0, .80), 42, 4.0)),
            (G.RAIN, ("garden", (-.10, -4.05, .82), (-.10, -3.82, .84), (-.13, 0, .98), (-.13, 0, .98), 42, 4.5)),
            (G.WHY, ("garden", (.76, -2.95, .80), (.80, -2.62, .80), (.78, 0, .84), (.82, 0, .84), 44, 3.2)),
            (G.HUSH, ("garden", (.14, -4.95, .96), (.14, -4.85, .96), (.14, 0, .92), (.14, 0, .90), 42, 6.0)),              # nobody says a word
            (G.LOST, ("garden", (-.74, -2.12, 1.00), (-.72, -1.94, 1.00), (-.68, 0, .93), (-.67, 0, .93), 46, 2.6)),
            (G.WARN, ("garden", (1.64, -1.50, 1.02), (1.66, -1.30, 1.02), (1.80, .3, .97), (1.80, .3, .98), 48, 2.6)),
            (G.REAL, ("garden", (2.88, -2.55, .84), (2.86, -2.32, .85), (2.85, 0, .80), (2.85, 0, .81), 46, 2.8)),
            (G.BARE, ("garden", (-.06, -4.25, 1.10), (-.06, -4.10, 1.10), (-.10, 0, .94), (-.10, 0, .92), 42, 5.0)),        # autumn
            (G.LAST, ("garden", (-.16, -3.75, .98), (-.20, -3.42, .99), (-.18, 0, .94), (-.21, 0, .94), 42, 3.6)),
        ],
        otto=[
            (0, dict(at=OZ, mood="proud", to=(18, 18, 2), front="give", side="up", phone=0, back=0, tilt=6, nod=2)), (.50, dict(tilt=-3, nod=-3, to=(16, 16, 10))), (S("a1", -.10), dict(mood="greedy", to="us", side="up", front="up", nod=-8, tilt=-4, hop=True)), (W("a1", .40), dict(side="wave", nod=3, tilt=7)), (W("a1", .62), dict(mood="proud", to=(18, 18, 8), side="give", tilt=10)), (E("a1", .05), dict(to="us", nod=6, tilt=4)),
            (G.WOW, dict(at=(-1.3, -.05, 6))),
            (G.PITCH, dict(at=BACK, mood="sweet", to="us", front="give", side="floor", nod=0, tilt=5)), (W("c1", .28), dict(tilt=-5, nod=5, front="point")), (W("c1", .58), dict(mood="greedy", tilt=6, nod=-3, front="give")), (E("c1", -.05), dict(mood="sweet", tilt=-3, nod=4)),
            (G.SEAL, dict(mood="proud", side="box", front="up", nod=-6, tilt=-5)), (W("c2", .45), dict(nod=5, tilt=5, hop=True)), (W("c2", .75), dict(mood="smug", tilt=-4, nod=-2, front="point")), (E("c2", .06), dict(nod=3)),
            (G.NEAR, dict(at=(-1.3, -.05, 6))),
            (G.ORGANIC, dict(at=OZ, mood="sweet", to=(14, 16, -2), front="give", side="chin", tilt=8, nod=3)), (G.SPROUT - .05, dict(mood="smug", to=(12, 14, 4), tilt=-5, nod=-3)), (W("e1", .62), dict(to="us", mood="proud", tilt=5, nod=2)), (E("e1"), dict(mood="smug", nod=-4, tilt=-3)),
            (G.THINK, dict(at=(-1.3, -.05, 6))),
            (G.RAIN, dict(at=OZ, mood="greedy", to=(16, 16, 2), front="up", side="up", back=1, tilt=6, nod=-4, hop=True)), (W("g1", .32), dict(tilt=-7, nod=3, to="us")), (G.SIGN - .08, dict(tilt=8, to=(18, 18, -6), front="give", side="wave", hop=True)), (E("g1"), dict(mood="proud", to="us", tilt=-4, nod=4, back=0)),
            (G.WHY, dict(at=(-1.3, -.05, 6))),
            (G.HUSH, dict(at=OZ, mood="sweet", to="us", front="give", side="up", back=0, tilt=4, nod=0)), (G.LEAF + .25, dict(mood="think", to=(16, 20, 4), nod=2, tilt=2, speed=.6)), (G.LEAF + .80, dict(to=(16, 20, -10), nod=6, speed=.6)), (G.LAND + .22, dict(mood="sulk", to=(0, 0, 0), nod=2, side="floor", tilt=0)),
            (G.LOST, dict(mood="think", to=(-6, -16, 10), front="chin", side="floor", tilt=-7, nod=-2)), (W("i1", .30), dict(to=(8, 14, 8), tilt=6, nod=3)), (W("i1", .66), dict(mood="sad", to="us", tilt=-5, nod=-3)), (E("i1"), dict(mood="plead", nod=5, tilt=3)),
            (G.WARN, dict(at=(-1.3, -.05, 6))),
            (G.BARE, dict(at=OZ, mood="smug", to=(18, 18, 6), front="give", side="up", tilt=7, nod=0)), (G.ALL + .10, dict(mood="shock", nod=-6, tilt=-4, front="up", hop=True)), (G.ALL + .62, dict(mood="panic", to=(16, 18, -12), nod=7, tilt=3, front="give", side="give")), (G.ALL + 1.05, dict(mood="sad", to=(16, 18, 6), nod=1)),
            (G.LAST, dict(mood="sad", to=(12, 14, 4), front="floor", side="floor", tilt=5, nod=0)), (S("l1", .02), dict(mood="plead", to="us", tilt=-5, nod=-3)), (W("l1", .55), dict(mood="sad", tilt=5, nod=4, front="give")), (E("l1", .05), dict(mood="sweet", tilt=-3, nod=0)), (E("l1", .45), dict(mood="think", to=(0, 0, 16), nod=-3, front="floor")), (G.PUFF, dict(nod=-8, mood="shock")), (G.PUFF + .42, dict(nod=3, mood="sulk", to=(0, 0, 14))), (G.PUFF + .95, dict(mood="sad", to="us", nod=6, tilt=5)),
        ],
        pip=[
            (0, dict(at=(1.6, -.20, -4), R="down", L="down", phone=0, mood="joy", to=up)),
            (G.WOW, dict(at=WUB, mood="joy", to=up, nod=-7, tilt=-4, L="chest", R="high", hop=True)), (W("b1", .28), dict(tilt=5, to=(-20, -14, 14))), (W("b1", .62), dict(tilt=-6, L="up", to=(-26, -18, 12), nod=-3)), (E("b1"), dict(tilt=4, nod=-8, mood="joy")),
            (G.PITCH, dict(at=(1.6, -.20, -4))),
            (G.NEAR, dict(at=(1.10, -.22, -4), mood="calm", to=(-26, -18, 2), L="down", R="beak", nod=3, tilt=-4)), (G.NEAR + .22, dict(mood="unsure", to=(-26, -20, -3), tilt=-9, nod=6)), (S("d1", .05), dict(mood="doubt", tilt=5, nod=1, R="look")), (W("d1", .55), dict(mood="unsure", to="us", tilt=-5, nod=4)), (E("d1"), dict(mood="doubt", to=(-22, -18, 0), nod=0, tilt=4)),
            (G.ORGANIC, dict(at=(1.9, -.9, -4))),
            (G.THINK, dict(at=WUB, mood="calm", to=(-10, -10, 12), R="beak", L="hip", tilt=-7, nod=-3)), (W("f1", .30), dict(to=(8, 10, 12), tilt=6, nod=2)), (W("f1", .62), dict(mood="happy", to=(-16, -14, 6), tilt=-5, L="out", nod=-2)), (E("f1"), dict(mood="calm", nod=5, tilt=3)),
            (G.RAIN, dict(at=(1.6, -.20, -4))),
            (G.WHY, dict(at=WUB, mood="calm", to=(-26, -20, -6), R="down", L="hip", tilt=-5, nod=4)), (S("h1", .02), dict(mood="unsure", to=(-16, -16, 2), R="chest", tilt=6, nod=-2)), (W("h1", .48), dict(mood="calm", to="us", tilt=-6, nod=3)), (E("h1", -.05), dict(mood="happy", tilt=3, nod=-2)),
            (G.HUSH, dict(mood="calm", to=(-28, -18, 2), R="down", tilt=3, nod=0)), (G.LEAF + .35, dict(to=(-26, -18, 0), tilt=-3)), (G.LEAF + .80, dict(to=(-24, -18, -14), nod=7)), (G.LAND + .28, dict(to=(-30, -20, 2), nod=-2, tilt=-5)),
            (G.LOST, dict(at=(1.05, 1.0, 0))),
            (G.REAL, dict(at=(2.86, -.05, 0), mood="happy", to=(0, 0, -14), R="hug", L="hug", nod=9, tilt=-5)), (S("k1", .02), dict(mood="happy", to="us", nod=-2, tilt=5)), (W("k1", .40), dict(tilt=-4, nod=3)), (W("k1", .66), dict(mood="joy", to=(0, 0, 8), nod=-9, tilt=3)), (E("k1", .05), dict(mood="happy", to=(4, 2, -14), nod=9, tilt=7)),
            (G.BARE, dict(at=(3.6, -.20, 0))),
        ],
        miso=[
            (0, dict(mood="bored", to=(-20, -12, 2), at=POT, tilt=3)), (G.THINK, dict(mood="bored", to=(8, 6, -2), tilt=5)), (W("f1", .45), dict(mood="dry", to="pip", tilt=-5)), (E("f1"), dict(mood="bored", to="us", nod=3)),
            (G.HUSH, dict(mood="dry", to=(-30, -12, 0), nod=0)),
            (G.WARN, dict(mood="bored", to=(-20, -12, 2), tilt=-4, nod=0)), (S("j1", -.04), dict(mood="calm", to="us", tilt=4)), (W("j1", .45), dict(mood="dry", tilt=-4, nod=4)), (W("j1", .80), dict(mood="calm", nod=-1, tilt=3)), (E("j1", .06), dict(mood="bored", nod=3)),
            (G.REAL, dict(at=(1.55, .9, .30, -6))), (G.BARE, dict(at=POT)),
        ],
        tips=[(S("j1", -.02), E("j1", .30), "Clue: big profit, zero risk"), (S("k1", .25), E("k1", .35), "Guaranteed profit? Walk away")],
        cues=[(.12, "pop"), (.34, "pop"), (.52, "pop"), (.68, "pop"), (.82, "pop"), (.94, "pop"), (S("a1", -.10), "tada"), (G.WOW, "cut"), (G.PITCH, "cut"), (G.SEAL + .02, "pop"), (G.NEAR, "cut"), (G.NEAR + .30, "creak", .5), (G.ORGANIC, "cut"), (G.SPROUT, "pop"),
              (G.THINK, "cut"), (G.RAIN, "joy"), (G.SIGN, "boing", .7), (G.WHY, "cut"), (G.LAND, "knock", .45), (G.LOST, "sad", .6), (G.WARN, "cut"), (G.REAL, "joy", .7), (G.TURN, "squeak", .4), (G.ALL - .12, "creak", .8), (G.ALL + .05, "rush"), (G.ALL + .62, "tap"), (G.STICK + .02, "splat", .5), (G.PUFF, "rush", .45), (G.PUFF + .50, "pop", .6)],
        moods=[(0, 2), (G.PITCH, 0), (G.NEAR, 1), (G.ORGANIC, 0), (G.THINK, 1), (G.RAIN, 2), (G.WHY, 1), (G.LOST, 0), (G.WARN, 1), (G.REAL, 2), (G.BARE, 0)],
        silent=[(G.HUSH - .05, G.LOST), (G.ALL, G.LAST)],
    )


# ------------------------------------------------------------------ a banker who gardens

def gardener(root, body):
    """A banker's dark jacket and tie, a striped garden apron over it, and a straw hat."""
    navy, straw = "#27345E", "#EBC565"
    wardrobe.collar(root, "#F7FAFC", .030)
    for s in (-1, 1):                                                      # lapels
        y = body(s * .08, .44) - .024
        put(plate([(s * q, z) for q, z in ((.008, .02), (.145, .045), (.190, -.030), (.170, -.110), (.100, -.120), (.030, -.07))], .018, navy, "fabric", (0, y, .462), (14, 0, 0), r=.006), root, "body")
    y = ring_path(wardrobe.HEAD, (0, .16), .515)[67][1] - .034
    put(box((0, y, .474), (.060, .040, .046), "#F2B824", "fabric", r=.014), root, "body")
    z = np.linspace(.455, .175, 12)                                        # the apron lies on the body; seven stripes
    lie = np.minimum.accumulate(np.array([body(0, v) for v in z])) - .036
    for i in range(7):
        a, b = -.5 + i / 7, -.5 + (i + 1) / 7
        put(sheet(lambda u, v, a=a, b=b: ((a + (b - a) * u) * (.20 + .13 * v ** .7), np.interp(v, np.linspace(0, 1, 12), lie) + .30 * ((a + (b - a) * u) * (.20 + .13 * v)) ** 2 * 4, .425 - .250 * v), 4, 12, "#FFF7E6" if i % 2 else "#3FA66B", "fabric", thick=.014), root, "body")
    put(box((0, float(np.interp(.30, z[::-1], lie[::-1])) - .020, .285), (.150, .016, .085), "#2F8A57", "fabric", r=.012), root, "body")
    h = empty("strawhat", (0, .085, 1.120), root); h["bone"] = "bulb"
    h.rotation_euler = (math.radians(-9), math.radians(-8), 0)
    put(lathe((0, 0, 0), [(.20, -.010), (.30, -.022), (.40, -.030), (.475, -.018), (.480, -.008), (.40, -.014), (.262, .004), (.250, .060), (.225, .130), (.170, .172), (.01, .186)], straw, "linen", n=72), h)
    for r, z_ in ((.300, -.008), (.345, -.010), (.390, -.011), (.435, -.008), (.478, -.012)):                                                                # woven rings
        put(tube([(a, b, z_) for a, b in circle(r, 60)], .007, "#D9A941", "fabric", closed=True), h)
    for r, z_ in ((.238, .100), (.205, .150), (.130, .182)):
        put(tube([(a, b, z_) for a, b in circle(r, 50)], .006, "#D9A941", "fabric", closed=True), h)
    put(tube([(a, b, .032) for a, b in circle(.256, 60)], .020, "#E0382F", "fabric", closed=True), h)


wardrobe.COSTUME["gardener"] = gardener


# ------------------------------------------------------------------ the winter garden

def frond(at, n, long, high, colour, seed, wide=.05, lean=0.0):
    """Long leaves from one root, bending down at their ends."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a, l, h = 2 * math.pi * i / n + r.uniform(-.3, .3), long * r.uniform(.75, 1.1), high * r.uniform(.8, 1.15)
        d = np.array((math.cos(a), .55 * math.sin(a), 0))
        p = [np.array(at), np.array(at) + d * l * .25 + (lean * .3, 0, h * .62), np.array(at) + d * l * .62 + (lean * .7, 0, h), np.array(at) + d * l + (lean, 0, h * .72)]
        tube(p, wide, colour, "leafy", taper=(.25, .7, 1.1, .8, .05)).scale = (1, 1, 1)


def broad(at, high, colour, seed, n=6, size=.20):
    """A plant with big round leaves that look at us."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = math.pi * (.06 + .88 * (i + .5) / n)
        l = high * r.uniform(.62, 1.05)
        tip = np.array(at) + (math.cos(a) * l * .75, -.05 - .10 * r.random(), math.sin(a) * l)
        tube([at, (np.array(at) + tip) / 2 + (0, 0, .06), tip], .012, "#2F7A4C", "leafy")
        s = size * r.uniform(.8, 1.15)
        w = [(s * .62 * math.sin(q) * (1 + .25 * math.cos(q)), s * math.cos(q) * .95) for q in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
        t = 90 - math.degrees(a) + r.uniform(-14, 14)
        plate(w, .006, colour, "leafy", tuple(tip), (r.uniform(-25, 5), t, r.uniform(-20, 20)), r=.004)
        k = math.radians(t)
        tube([tuple(tip + np.array((math.sin(k) * q * s, -.012, math.cos(k) * q * s))) for q in (-.8, .8)], .005, "#A9DDA0", "matt", smooth=False)


def pot(at, r, h, colour="#C2613F"):
    lathe(at, [(r * .70, 0), (r * .95, h * .78), (r * 1.06, h * .78), (r * 1.08, h), (r * .95, h), (r * .92, h * .88), (.01, h * .88)], colour, "matt", n=44)


def garden():
    """A glass house in the evening: snow outside, lamps and green plants inside."""
    white, green = "#EAF1E6", "#2C6B58"
    sky = box((X + .8, 2.60, 1.9), (12, .02, 4.2), "#FFFFFF", r=0); sky.data.materials[0] = gradient("#86A6E8", "#16246A")
    for x, w, h, c in ((-2.4, 2.0, .9, "#B9CDEB"), (.4, 2.6, 1.15, "#9FB9E2"), (3.2, 2.4, .95, "#B9CDEB"), (5.4, 2.0, 1.2, "#9FB9E2")):
        plate([(-w, -1), *[(w * q, h * (1 - abs(q) ** 1.7)) for q in np.linspace(-1, 1, 24)], (w, -1)], .01, c, "soft", (X + x, 2.50 - .02 * h, .15))
    ball((X + 1.55, 2.55, 2.55), (.17, .01, .17), "#FFF6DA", "glow")
    r = np.random.default_rng(8)
    for x, s in ((-1.9, .5), (-1.3, .36), (1.9, .44), (2.9, .5), (3.6, .38), (-.3, .33)):                                              # fir trees in the snow
        for k in range(3):
            plate([(-s * (.5 - .12 * k), 0), (0, s * .7), (s * (.5 - .12 * k), 0)], .01, "#3D6A86", "matt", (X + x, 2.30, .78 + s * .42 * k), r=.004)
    # the glass wall: wood below, white iron above
    y = 1.72
    box((X + .8, y, .33), (9, .08, .66), green, "woodx", r=.004)
    for i in range(20):
        box((X - 3.2 + i * .42, y - .045, .32), (.36, .012, .46), "#347B66", "woodx", r=.006)
    box((X + .8, y - .05, .69), (9, .22, .05), white, "matt", r=.012)
    wide = 1.05
    for i in range(-3, 5):
        x = X + i * wide + .26
        box((x, y, 1.75), (.060, .07, 2.15), white, "matt", r=.010)
        box((x + wide / 2, y, 1.55), (.026, .04, 1.75), white, "matt", r=.006)
        tube([(x + wide / 2 - wide / 2 * math.cos(a), y, 2.02 + .50 * math.sin(a)) for a in np.linspace(0, math.pi, 24)], .024, white, "matt", smooth=False)
        for z in (1.25, 1.80):
            box((x + wide / 2, y, z), (wide, .035, .024), white, "matt", r=.006)
        ball((x + wide / 2, y - .03, .735), (.40, .05, .030), "#FFFFFF", "soft")
    # the floor: old tiles
    for i in range(-7, 11):
        for j in range(-8, 5):
            box((X + i * .42, j * .42, -.02), (.412, .412, .04), "#E9DCC2" if (i + j) % 2 else "#B9795A", "stone", r=.006)
    # green everywhere, but darker than the tree
    for x, y_, rr, h, c in ((-1.55, 1.15, .24, .36, "#B5573A"), (-2.1, .75, .26, .40, "#4A7A8C"), (1.18, 1.30, .22, .32, "#4A7A8C"), (2.20, 1.25, .22, .34, "#B5573A"), (3.72, 1.05, .25, .38, "#B5573A"), (-.55, 1.35, .20, .30, "#B5573A")):
        pot((X + x, y_, 0), rr, h, c)
    frond((X - 1.55, 1.15, .32), 11, .85, 1.15, "#2F7D4F", 1, .045); frond((X + 1.18, 1.30, .28), 9, .60, .80, "#2A7350", 2, .040); frond((X + 3.72, 1.05, .33), 11, .80, 1.20, "#2F7D4F", 3, .045)
    broad((X - 2.1, .75, .35), .85, "#2B7A55", 4, 7, .24); broad((X + 2.20, 1.25, .30), .80, "#2B7A55", 5, 7, .20); broad((X - .55, 1.35, .26), .62, "#35895A", 6, 6, .17)
    # a shelf with small living plants, behind the place where Pip shows his own
    for z in (.62, 1.02):
        box((X + 2.95, 1.38, z), (1.15, .26, .035), "#9A6238", "woodx", r=.008)
    for s in (-1, 1):
        box((X + 2.95 + s * .52, 1.42, .52), (.040, .18, 1.04), "#7A4B2A", "wood", r=.006)
    for i, (x, z, c) in enumerate(((2.55, .64, "#D9523F"), (2.84, .64, "#F1C24B"), (3.16, .64, "#4A7A8C"), (2.62, 1.04, "#F1C24B"), (2.95, 1.04, "#D9523F"), (3.28, 1.04, "#F6F1E6"))):
        pot((X + x, 1.34, z), .075, .12, c)
        if i % 3 == 1:                                                     # a cactus with a flower
            ball((X + x, 1.34, z + .17), (.055, .055, .090), "#4C9A5E", "leafy"); ball((X + x, 1.33, z + .265), .022, "#FF7FA6")
        else:
            broad((X + x, 1.34, z + .10), .17, "#4FA56B", 20 + i, 5, .055)
    # hanging baskets, and bulbs on a wire
    for x, z in ((-1.15, 2.15), (2.42, 2.12)):
        tube([(X + x, 1.1, z + .05), (X + x, 1.1, 3.2)], .006, "#3A3F4C"); lathe((X + x, 1.1, z - .10), [(.04, 0), (.15, .08), (.18, .16), (.01, .16)], "#9A6238", "linen")
        frond((X + x, 1.1, z + .04), 10, .36, .10, "#3C9160", int(x * 10) + 40, .024)
    p = [(X - 2.8 + i * .40, .95 - .05 * math.sin(i), 2.66 - .15 * math.sin(math.pi * ((i * .40) % 1.2) / 1.2)) for i in range(19)]
    tube(p, .007, "#22303A")
    for q in p[1:-1]:
        ball((q[0], q[1], q[2] - .055), .036, "#FFC46B", "glow")
    for x in (-1.3, .5, 2.6):
        light((X + x, .9, 2.45), 7, "#FFB45E", .2)
    # the pot that somebody has made her own, with a picture of what grows in it
    pot((X + POT[0], POT[1], 0), .345, .335, "#C2613F")
    lathe((X + POT[0], POT[1], .285), [(.325, 0), (.30, .010), (.01, .014)], "#4B3222", "stone")
    s = X + POT[0] - .25
    box((s, POT[1] - .27, .42), (.022, .010, .30), "#E8C98F", "woody", r=.003); box((s, POT[1] - .275, .56), (.150, .014, .120), "#FFF6E0", "matt", r=.008)
    face = [(-.036, -.030), (-.040, .010), (-.036, .046), (-.014, .024), (.014, .024), (.036, .046), (.040, .010), (.036, -.030), (.018, -.042), (-.018, -.042)]
    plate(face, .006, "#26222B", "matt", (s, POT[1] - .287, .555), r=.002)
    return {"normal": [light((X - 1.7, -2.7, 2.6), 66, "#FFE0B8", 1.2, aim=(X + .2, 0, .9)), light((X + 2.9, -2.5, 1.6), 24, "#9FC0FF", 1.6, aim=(X + .6, 0, .8)),
                       light((X + 1.9, 1.2, 2.7), 74, "#FFC27E", .6, aim=(X + .4, 0, .9)), light((X - 1.6, 1.2, 2.4), 50, "#8FB4FF", .6, aim=(X + .1, 0, .9))]}


locations.SETS["garden"] = (X, garden)


# ------------------------------------------------------------------ play money

def printed(name, ground, ink):
    """The picture on a leaf: a smiling octopus in an oval, and nothing else that looks like real money."""
    from PIL import Image, ImageDraw
    w, h = 768, 400
    im = Image.new("RGB", (w, h), "#FFF9E2"); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, w - 12, h - 12), 34, fill=ground, outline=ink, width=10)
    for x in (118, w - 118):                                               # a big star on both sides
        q = [(x + (58 if i % 2 == 0 else 25) * math.sin(i * math.pi / 5), h / 2 - (58 if i % 2 == 0 else 25) * math.cos(i * math.pi / 5)) for i in range(10)]
        d.polygon(q, fill="#FFF9E2")
    d.ellipse((232, 34, 536, 366), fill="#FFF9E2", outline=ink, width=8)
    cx, v = 384, "#6E3FC4"
    for i in range(6):                                                     # arms, then the head, then the face
        x = cx - 92 + i * 37
        d.line([(cx - 40 + i * 16, 240), (x, 290), (x + (-16 if i < 3 else 16), 312)], fill=v, width=24, joint="curve"); d.ellipse((x + (-16 if i < 3 else 16) - 14, 298, x + (-16 if i < 3 else 16) + 14, 326), fill=v)
    d.ellipse((cx - 82, 66, cx + 82, 262), fill=v)
    for s in (-1, 1):
        d.ellipse((cx + s * 38 - 29, 142, cx + s * 38 + 29, 200), fill="white"); d.ellipse((cx + s * 36 - 14, 156, cx + s * 36 + 14, 188), fill="#1B1B22")
    d.arc((cx - 40, 178, cx + 40, 236), 20, 160, fill="#1B1B22", width=9)
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA"), np.float32) / 255
    img = bpy.data.images.new(name, w, h); img.pixels.foreach_set(a.ravel()); img.pack()
    m = paint(ground, "matt").copy(); m.name = name
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeTexImage"); t.image = img
    l.new(t.outputs["Color"], b.inputs["Base Color"]); l.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .10
    return m


LONG, WIDE = .215, .112                                                    # one leaf


def tape_paint():
    m = paint("#EFE3B4", "shiny").copy(); m.name = "tape"
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Alpha"].default_value = .80
    return m


def leaf_mesh(mat, side, seed):
    """A bill that hangs from one of its short ends, bent a little, with a piece of tape there. `side` 1: it grows to the right."""
    nx, nz, r = 9, 4, np.random.default_rng(seed)
    bend, twist = r.uniform(.10, .22), r.uniform(-.05, .05)
    v, f, uv, m = [], [], [], []

    def strip(x0, x1, w, lift, mat_, n, k):
        i0 = len(v)
        for a in range(n + 1):
            for b in range(k + 1):
                u, q = a / n, b / k
                x = x0 + (x1 - x0) * u
                s = min(1, max(0, x / LONG))
                v.append((side * x, LONG * bend * (s * s * 1.2 - .1 * math.sin(s * 9)) + twist * (q - .5) * s * WIDE - lift, (q - .5) * w))
        for a in range(n):
            for b in range(k):
                p = [i0 + a * (k + 1) + b, i0 + (a + 1) * (k + 1) + b, i0 + (a + 1) * (k + 1) + b + 1, i0 + a * (k + 1) + b + 1]
                c = [(a / n, b / k), ((a + 1) / n, b / k), ((a + 1) / n, (b + 1) / k), (a / n, (b + 1) / k)]
                f.append(p if side > 0 else p[::-1]); m.append(mat_)
                uv.extend([(x if side > 0 else 1 - x, y) for x, y in (c if side > 0 else c[::-1])])
    strip(0, LONG, WIDE, 0, 0, nx, nz)
    strip(-.030, .045, .050, .004, 1, 3, 1)
    me = bpy.data.meshes.new("leaf"); me.from_pydata(v, [], f)
    me.materials.append(mat); me.materials.append(tape_paint() if "tape" not in bpy.data.materials else bpy.data.materials["tape"])
    me.polygons.foreach_set("material_index", m); me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.uv_layers.new(name="uv").data.foreach_set("uv", np.array(uv, np.float32).ravel())
    return me


def facing(along, normal, side):
    """A turn that lays a leaf along this direction, its picture towards `normal`."""
    a = Vector(along).normalized()
    n = (Vector(normal) - a * Vector(normal).dot(a)).normalized()
    ex, ey = a * side, -n
    ez = ex.cross(ey)
    return Matrix((ex, ey, ez)).transposed().to_quaternion()


class Crown:
    """All the leaves: where each one hangs, and where it lies once it has fallen."""

    def __init__(self, n=168):
        r = np.random.default_rng(14)
        mats = printed("bill_green", "#4CC272", "#12693D"), printed("bill_gold", "#FFB60A", "#A65C00")
        kinds = [(leaf_mesh(m, s, i * 2 + (s > 0)), s) for i, m in enumerate((mats[0], mats[0], mats[1])) for s in (-1, 1)]
        self.rows, self.extra = [], []
        for i in range(n):
            a = i * 2.39996
            q = math.sqrt((i + .5) / n)                                    # an even spiral over the front of the crown
            dx, dz = q * math.cos(a), q * math.sin(a)
            deep = math.sqrt(max(0, 1 - q * q))
            at = CROWN + Vector((dx * SIZE.x, -deep * SIZE.y * r.uniform(.35, 1.0), dz * SIZE.z))
            s = 1 if dx + r.uniform(-.38, .38) > 0 else -1
            if q < .45:                                                    # in the middle they lie across it, so nobody looks inside
                at = at - Vector((s * LONG * .5, .05 * r.random(), -.03))
            along = Vector((dx * 1.0 + s * .35 if q > .45 else s, -.10, dz * .75 - .18 + r.uniform(-.2, .2)))
            normal = Vector((dx * .5 + r.uniform(-.35, .35), -1, dz * .45 + r.uniform(-.25, .35)))
            kind = [k for k in kinds if k[1] == s][int(r.integers(3))]
            o = self.make(kind)
            rest = self.ground(r)
            self.rows.append(dict(o=o, at=at, q=facing(along, normal, s), side=s, rest=rest[0], lie=rest[1], late=r.uniform(0, .26) + .16 * (1 - (dz + 1) / 2), phase=r.uniform(0, 6.28), born=None, r2=r.uniform(.9, 1.12)))
        for j, i in enumerate(sorted(range(n), key=lambda i: -self.rows[i]["at"].z + .35 * abs(self.rows[i]["at"].x - CROWN.x))[:54][::1]):
            self.rows[i]["born"] = .05 + 1.00 * ((j * 37) % 54) / 54       # these pop out while he waters
        for k in range(9):
            self.extra.append(self.make(kinds[4 + k % 2]))                     # golden ones for the moments that matter

    def make(self, kind):
        o = bpy.data.objects.new("leaf", kind[0]); bpy.context.scene.collection.objects.link(o)
        o.rotation_mode = "QUATERNION"; o["side"] = kind[1]
        return o

    def ground(self, r):
        while True:
            p = Vector((TREE.x + r.normal(0, .46), TREE.y - .22 + r.normal(0, .30), .012 + r.uniform(0, .05)))
            if math.hypot(p.x - TREE.x, p.y - TREE.y) > .27 and math.hypot(p.x - OZ[0], p.y - OZ[1]) > .44 and -1.3 < p.x < 1.5 and -.95 < p.y < 1.1:
                break
        yaw = r.uniform(0, 2 * math.pi)
        return p, facing((math.cos(yaw), math.sin(yaw), r.uniform(-.05, .10)), (r.uniform(-.2, .2), -.45, 1), 1)

    def hide(self, o):
        o.location = (0, 0, -9)

    def drift(self, o, s, a, qa, b, qb, sway=.10, turns=1.5, phase=0.0, size=1.0):
        """One leaf on its way down, rocking like paper: s from 0 to 1."""
        s = min(1, max(0, s))
        h, env = s ** 1.35, math.sin(math.pi * s)
        p = Vector(a).lerp(b, s); p.z = a[2] + (b[2] - a[2]) * h
        w = math.sin(turns * 2 * math.pi * s + phase)
        p.x += sway * env * w; p.z += .035 * env * abs(w)
        o.location = O + p
        o.rotation_quaternion = Quaternion((0, 1, 0), .55 * env * w) @ qa.slerp(qb, h * h * (3 - 2 * h))
        o.scale = (size,) * 3


# ------------------------------------------------------------------ the tree and the other things

def tree():
    """Trunk and branches of plastic: shiny pieces stuck into each other, and too much tape."""
    brown, dark, tape = "#9A5B2E", "#6F3E1D", bpy.data.materials.get("tape") or tape_paint()
    e, c = [], lambda z: TREE + Vector((.030 * math.sin(z * 6), 0, z))  # noqa: E731
    z = .30
    for i in range(8):                                                     # like the pieces of a drainpipe
        r0 = .078 - .005 * i
        e.append(lathe(tuple(O + c(z)), [(r0 * .86, 0), (r0, .012), (r0 * .94, .100), (r0 * 1.16, .106), (r0 * 1.16, .128), (r0 * .8, .132)], brown if i % 2 else "#A9683A", "shiny", rot=(0, 9 * math.cos(z * 6), 0), n=28))
        z += .118
    top = c(z)
    r = np.random.default_rng(3)
    ends = []
    for i in range(13):
        a = math.pi * (-.12 + 1.24 * i / 12)
        q = Vector((CROWN.x + math.cos(a) * SIZE.x * r.uniform(.70, .95), CROWN.y + r.uniform(-.22, .05), CROWN.z - .05 + math.sin(a) * SIZE.z * r.uniform(.75, .98)))
        root = c(.82 + .42 * (i % 4) / 4)
        m = root.lerp(q, .5) + Vector((0, 0, .07))
        e.append(tube([tuple(O + root), tuple(O + m), tuple(O + q)], .017, dark, "shiny", taper=(1.3, 1, .6)))
        ends.append(q)
        for s in (-1, 1):                                                  # twigs
            w = m.lerp(q, .5); u = w + Vector((s * .09, -.02, .08))
            e.append(tube([tuple(O + w), tuple(O + u)], .009, dark, "shiny")); ends.append(u)
    strips = []
    for q in ends:                                                         # what stays behind when the leaves are gone
        b = box(tuple(O + q), (.060, .004, .034), "#EFE3B4", "shiny", r=0, rot=(r.uniform(-20, 20), r.uniform(-60, 60), r.uniform(-20, 20))); b.data.materials[0] = tape; strips.append(b)
    for z_, a in ((.44, 24), (.66, -30), (.90, 18)):                        # bandages round the trunk
        p = c(z_ + .03)
        b = lathe(tuple(O + p), [(.088, -.030), (.090, -.028), (.090, .028), (.088, .030)], "#EFE3B4", "shiny", rot=(8, a * .5, 0), n=28); b.data.materials[0] = tape; strips.append(b)
    g = lathe(tuple(O + TREE), [(.165, 0), (.20, .03), (.235, .26), (.262, .26), (.266, .325), (.235, .325), (.228, .29), (.01, .29)], "#E9B23E", "shiny", n=48)          # a golden pot ...
    for s in (-1, 1):                                                       # ... with handles
        e.append(tube([(X + TREE.x + s * .245, TREE.y, .25), (X + TREE.x + s * .33, TREE.y, .22), (X + TREE.x + s * .32, TREE.y, .12), (X + TREE.x + s * .215, TREE.y, .10)], .016, "#E9B23E", "shiny"))
    soil = lathe(tuple(O + TREE + Vector((0, 0, .29))), [(.23, 0), (.16, .025), (.01, .035)], "#4B3222", "stone")
    return e + strips + [g, soil]


def star(r=.05, colour="#FFF3B0"):
    q = [((r if i % 2 == 0 else r * .22) * math.sin(i * math.pi / 4), (r if i % 2 == 0 else r * .22) * math.cos(i * math.pi / 4)) for i in range(8)]
    return plate(q, .003, colour, "glow", r=.001)


def can():
    """A watering can. Its origin is the handle, its spout points to the right."""
    red, rim = "#E8483F", "#A62B26"
    return holder("can", [lathe((.02, 0, -.24), [(.105, 0), (.110, .010), (.100, .165), (.085, .180), (.01, .180)], red, "shiny", n=40), tube([(.02 + a, b, -.225) for a, b in circle(.109, 40)], .008, rim, "shiny", closed=True),
                          tube([(.10, 0, -.20), (.20, 0, -.13), (.285, 0, -.02)], .018, red, "shiny"), lathe((.285, 0, -.02), [(.018, 0), (.050, .045), (.046, .052), (.01, .056)], "#F1C24B", "shiny", rot=(0, 46, 0), n=28),
                          tube([(-.055, 0, -.07), (-.03, 0, .0), (.06, 0, .005), (.085, 0, -.07)], .012, rim, "shiny"), ball((.02, -.100, -.15), (.030, .012, .030), "#FFDE6B", "shiny")])


def roll():
    """A roll of tape that hangs like a fruit: stem on top, its free end hanging down. Returns it and the small green leaf."""
    tape = "#F0DC96"
    ring = lathe((0, 0, 0), [(.062, -.040), (.105, -.040), (.108, -.036), (.108, .036), (.105, .040), (.062, .040), (.062, -.040)], tape, "shiny", rot=(90, 0, 14), n=56)
    core = lathe((0, 0, 0), [(.054, -.043), (.064, -.043), (.064, .043), (.054, .043), (.054, -.043)], "#C98F4F", "matt", rot=(90, 0, 14), n=48)
    end = sheet(lambda u, v: (.106 + .012 * np.sin(v * 5), (u - .5) * .074 - .026, -.01 - .20 * v), 3, 12, tape, "shiny", thick=.003)
    leaf = holder("sprout", [plate([(0, 0), (.030, .034), (.078, .046), (.118, .030), (.082, .004), (.036, -.006)], .006, "#49B45A", "leafy", r=.004), tube([(0, 0, 0), (.06, -.008, .022), (.108, -.008, .028)], .0035, "#BFEBAF")])
    e = holder("roll", [ring, core, end, tube([(0, 0, .10), (.004, 0, .135), (-.006, 0, .175)], .009, "#6F3E1D", "shiny"), leaf])
    leaf.location = (.002, -.006, .135)
    return e, leaf


def medal():
    """Guaranteed by him: a rosette with his own face."""
    r, parts = .105, []
    for s in (-1, 1):
        parts.append(plate([(s * .012, -.05), (s * .070, -.05), (s * .092, -.215), (s * .055, -.190), (s * .024, -.220)], .008, "#C2271F", "fabric", (0, .010, 0), r=.003))
    edge = [((r + .020 * (i % 2)) * math.sin(i * math.pi / 14), (r + .020 * (i % 2)) * math.cos(i * math.pi / 14)) for i in range(28)]
    parts += [plate(edge, .016, "#E8392F", "fabric", r=.004), cyl((0, -.014, 0), .080, .014, "#FFD34D", "shiny", rot=(90, 0, 0))]
    v = "#6E3FC4"
    parts += [ball((0, -.024, .014), (.038, .010, .046), v, "shiny"), *[tube([(i * .009, -.024, -.018), (i * .019, -.026, -.040), (i * .025, -.026, -.050)], .0075, v, "shiny") for i in (-2, -.7, .7, 2)],
              *[ball((s * .016, -.034, .014), (.011, .005, .013), "#FFFFFF", "shiny") for s in (-1, 1)], *[ball((s * .015, -.039, .013), (.005, .003, .007), "#1B1B22", "shiny") for s in (-1, 1)]]
    return holder("medal", parts)


def price():
    """FOR SALE, on a big red label with a string."""
    red, parts = "#E0322A", []
    parts.append(plate([(-.215, -.160), (.215, -.160), (.215, .110), (.120, .185), (-.120, .185), (-.215, .110)], .018, red, "shiny", r=.010))
    parts.append(plate([(-.195, -.142), (.195, -.142), (.195, .100), (.112, .168), (-.112, .168), (-.195, .100)], .006, "#FF5A4D", "matt", (0, -.014, 0), r=.004))
    for t, w, z in (("FOR", .20, .058), ("SALE", .32, -.066)):
        o = brand.word(t, w, "#FFFFFF", gap=.10); o.location = (0, -.024, z); parts.append(o)
    parts.append(cyl((0, -.016, .145), .017, .012, "#FFE9B8", "metal", rot=(90, 0, 0)))
    parts.append(tube([(0, -.020, .145), (-.012, 0, .24), (.006, .03, .36)], .006, "#F4E6C8", "fabric"))
    return holder("price", parts)


def sapling():
    """Pip's own tree: small, a little crooked, and alive. Returns it and the leaf that turns towards him."""
    g, d = "#5CC065", "#3A8A48"
    shape = [(0, 0), (.022, .030), (.026, .062), (.012, .098), (0, .112), (-.012, .098), (-.026, .062), (-.022, .030)]
    parts = [lathe((0, 0, 0), [(.058, 0), (.080, .085), (.090, .085), (.092, .112), (.078, .112), (.074, .100), (.01, .102)], "#D9694A", "matt", n=40), ball((0, 0, .100), (.072, .072, .014), "#4B3222", "stone"),
             tube([(0, 0, .10), (.014, 0, .17), (-.006, 0, .24), (.004, 0, .30)], .008, "#8A5A34", "matt")]
    hearts = [(-.022, .050), (.022, .050)]
    for x, z, a, s in ((.010, .185, 62, .95), (-.002, .225, -58, 1.0), (.002, .262, 48, .9), (.004, .298, -14, .95)):
        q = plate([(u * s, w * s) for u, w in shape], .004, g, "leafy", (x, -.004, z), (0, a, 0), r=.003); parts.append(q)
    for x, z in hearts:
        parts.append(ball((x * .55, -.083, z + .008), (.015, .006, .015), "#FFE2D0", "matt"))
    parts.append(plate([(-.021, .004), (0, -.024), (.021, .004)], .006, "#FFE2D0", "matt", (0, -.083, .054), r=.003))
    me = holder("loving", [plate([(u * 1.15, w * 1.15) for u, w in shape], .004, "#7BD87A", "leafy", r=.003), tube([(0, -.005, .01), (0, -.005, .10)], .003, d)])
    parts.append(me); me.location = (.004, -.006, .290)
    return holder("sapling", parts), me


def things():
    def at_the_tree():
        crown = Crown()
        tree()
        bare = can()
        tape, sprout = roll()
        plant, loving = sapling()
        drops = [ball((0, 0, -9), .011, c, "soft") for c in ["#FFB51E", "#FFD04A", "#FF9F0A"] * 11]
        shine = [star(s) for s in (.060, .045, .070, .050, .060, .040, .055)]
        loose = bits.Ribbon(.05, 20)
        loose.o.hide_render = True
        return dict(crown=crown, can=bare, roll=tape, sprout=sprout, plant=plant, loving=loving, drops=drops, sparks=shine, medal=medal(), price=price(), love=light((X + 2.35, -1.7, 1.9), 0, "#FFD9A0", .5, aim=(X + 2.86, 0, .6)), glow=light((X + TREE.x - .5, -1.7, 2.45), 0, "#FFE2A0", .35, aim=(X + CROWN.x, CROWN.y, CROWN.z)),
                    brow=crown.make((crown.rows[2]["o"].data, crown.rows[2]["side"])))
    return {"garden": at_the_tree}


# ------------------------------------------------------------------ what moves

def steer(x, arm, pts, k=1.0, under=((0, 0, -1), (0, -1, 0))):
    """Lay one of Otto's arms along a path of this episode; k 0 leaves it where show.py put it."""
    if k <= .001:
        return
    p = rig.resample(pts, rig.CH)
    if k < 1:
        old = x.tip.get(arm)
        p = (rig.resample(rig.curl(int(arm[3])), rig.CH) if old is None else old) * (1 - k) + p * k
    x.tip[arm] = x.reach(arm, p, under=under)


def ease(t, a, b):
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


STEMS = [(Vector((.06, -.12, 1.13)), "arm1", .45), (Vector((.62, -.10, 1.10)), "arm2", .42), (Vector((.30, -.16, 1.40)), "arm3", .50)]           # leaves that will not stay, who puts them back, and how far they get
BEAT = 1.10


def stuck_back(t, t0, G, th, x):
    """Three leaves fall again and again, and three arms catch them and stick them back while he smiles."""
    for i, (stem, arm, deep) in enumerate(STEMS):
        o = th["crown"].extra[i]; side = o["side"]
        k = ((t - t0) / BEAT + (.10, .76, .43)[i]) % 1
        q = facing((side * .9, -.2, -.45), (.1 * side, -1, .1), side)
        low = stem + Vector((.03, -.24, -deep)); mid = Quaternion((0, 1, 0), side * .9) @ q
        mid_leaf = Vector((side * LONG * .6, 0, -.05))                     # he holds it in the middle
        if k < .45:                                                        # it falls, and he is already below it
            s = k / .45
            th["crown"].drift(o, s, stem, q, low, mid, .05, 1, i, 1.35)
            at = low.lerp(stem, max(0, 1 - s * 1.5) ** 1.5) + Vector((0, .05, -.05))
        elif k < .74:                                                      # up again
            s = ease(k, .45, .74)
            p = low.lerp(stem, s) + Vector((-.06 * math.sin(math.pi * s), -.03 * math.sin(math.pi * s), 0))
            o.location, o.rotation_quaternion, o.scale = O + p, mid.slerp(q, s), (1.35,) * 3; at = p + mid_leaf * s + Vector((0, .05 - .10 * s, -.05 * (1 - s)))
        else:                                                              # two pats, so that it holds
            s = (k - .74) / .26
            o.location, o.rotation_quaternion, o.scale = O + stem, q, (1.35,) * 3; at = stem + mid_leaf * (1 - s) + Vector((0, -.05 - .07 * abs(math.sin(s * 2 * math.pi)) * (s < .98), 0))
        p = Vector(at) - (x.arm.location - O)                              # in his own space
        root = {"arm1": (.12, -.05, .44), "arm2": (.13, .03, .44), "arm3": (.07, .10, .44)}[arm]
        back = {"arm1": -.14, "arm2": .0, "arm3": .10}[arm]
        steer(x, arm, [root, (.34, back, .30), (.34 + (p.x - .34) * .55, back + (p.y - back) * .4, .32 + (p.z - .32) * .30), (p.x + .05, p.y + .03, p.z - .20), tuple(p)], min(1, ease(t, t0 - .5, t0 - .1)), ((0, 0, -1), (-.3, -1, 0)))


def act(t, c, show):
    G, th, x, pip = type("G", (), CUT), show.th, show.x["otto"], show.x["pip"]
    crown = th["crown"]
    bare = t >= G.ALL
    # ---------------------------------------- every leaf on the tree
    shiver = (t < G.ALL) * ease(t, G.ALL - .40, G.ALL) * .16
    for i, r in enumerate(crown.rows):
        o = r["o"]
        if not bare:
            k = 1.0 if r["born"] is None or t > G.WOW else pop(t, r["born"], .26)
            sway = (.045 + .05 * math.exp(-max(0, t - G.RAIN) * 2.2) * (t >= G.RAIN)) * math.sin(t * 2.1 + r["phase"]) + shiver * math.sin(t * 44 + r["phase"])
            o.location = O + r["at"]; o.rotation_quaternion = Quaternion((0, 1, 0), sway) @ r["q"]; o.scale = (max(.001, k * r["r2"]),) * 3
        else:
            s = (t - G.ALL - r["late"]) / (.62 + .10 * math.sin(r["phase"]))
            crown.drift(o, s, r["at"], r["q"], r["rest"], r["lie"], .09, 1.2, r["phase"], r["r2"])
    for o in (*crown.extra, th["brow"]):
        crown.hide(o)
    # ---------------------------------------- first sight: gold light and sparkles
    fine = 1.0 if t < G.PITCH else .55 if t < G.NEAR else .25 if t < G.RAIN else .45 if t < G.WHY else .3 if t < G.BARE else max(0, .8 * (1 - ease(t, G.ALL, G.ALL + .5)))
    th["glow"].data.energy = 105 * fine; th["love"].data.energy = 34 * (G.REAL <= t < G.BARE)
    for i, o in enumerate(th["sparks"]):
        k = 1.5 * max(0, math.sin(t * 3.1 + i * 2.1)) ** 2 * (fine > .7 or G.RAIN <= t < G.WHY)
        a = i * 2.4 + math.floor((t * 3.1 + i * 2.1) / (2 * math.pi)) * 1.3
        bits.put(o, O + CROWN + Vector((.55 * math.cos(a) * (.5 + .1 * (i % 5)), -.44, .46 * math.sin(a))), (90, 20 * t + i * 30, 0), max(.001, k))
    # ---------------------------------------- the watering can
    if t < G.WOW:
        lift = ease(t, S_(show, "a1", -.22), S_(show, "a1", .10))
        tip = Vector((.50, -.34, 1.02 + .03 * math.sin(t * 5))).lerp(Vector((.44, -.30, 1.30)), lift)
        steer(x, "arm1", [(.12, -.05, .44), (.34, -.20, .46), (.45, -.32, .72), (.40, -.36, .96), tuple(tip)])
        pour = 1 - lift
        hold(th["can"], x, tip + Vector((0, -.03, -.005)), (0, 40 * pour - 14 * lift + 5 * math.sin(t * 7) * pour, -6))
        bpy.context.view_layer.update()
        nose = th["can"].matrix_world @ Vector((.32, 0, .03))
        for i, o in enumerate(th["drops"]):                                # golden water
            born = ((i * .0182) % .60); u = (t - born) % .60; t0 = t - u
            if t0 > S_(show, "a1", -.12):
                o.location = (0, 0, -9); continue
            r = np.random.default_rng(i)
            goal = O + TREE + Vector((r.uniform(-.14, .14), -.10 + r.uniform(-.06, .06), .33))
            s = u / .60
            p = Vector(nose).lerp(goal, s); p.z = nose.z + (goal.z - nose.z) * s ** 1.8 + .10 * math.sin(math.pi * s) * (1 - s)
            o.location, o.scale = p, (2.1 * (1 - .4 * s) * (.7 + .6 * r.random()),) * 3
    else:
        bits.put(th["can"], O + Vector((-1.22, .25, .24)), (0, 0, 20))
        bits.away(*th["drops"])
    # ---------------------------------------- one leaf comes down in front of Pip
    if G.WOW <= t < G.PITCH:
        q = facing((.6, -.3, -.6), (0, -1, .2), crown.extra[4]["side"])
        crown.drift(crown.extra[4], (t - G.WOW - .30) / 1.7, (.76, -.26, 1.66), q, Vector((.56, -.42, .10)), facing((1, 0, 0), (0, -.5, 1), 1), .10, 1.6, .4, 1.15)
    # ---------------------------------------- behind his back
    if G.PITCH <= t < G.NEAR:
        stuck_back(t, G.PITCH, G, th, x)
    if G.SEAL <= t < G.NEAR:
        k = pop(t, G.SEAL + .02, .30)
        bits.on(x, "body", (-.155, -.300, .400), (-10, 6, -6), th["medal"], max(.01, k))
    else:
        bits.away(th["medal"])
    # ---------------------------------------- the fruit of this tree
    swing = 5 * math.sin(t * 2.4)
    if G.ORGANIC <= t < G.THINK:
        tip = np.array((.42, -.40, .72 + .012 * math.sin(t * 3)))
        steer(x, "arm1", [(.12, -.05, .44), (.36, -.20, .34), (.50, -.38, .44), (.48, -.44, .58), (.40, -.42, .66)])
        hold(th["roll"], x, tip, (0, swing * .6, -4))
        th["roll"].scale = (1.12,) * 3
        k = pop(t, G.SPROUT, .25)
        reach = ease(t, G.ORGANIC, G.SPROUT) * (1 - ease(t, G.SPROUT + .10, G.SPROUT + .50))                                            # another arm plants the leaf
        steer(x, "arm2", [(.13, .03, .44), (.48, .02, .44), (.72, -.16, .70), (.66, -.34, .97), (.43, -.44, .915)], reach)
    else:
        near = G.NEAR <= t < G.ORGANIC
        k = 1.0 if t >= G.THINK else 0.0
        pull = .10 * math.exp(-max(0, t - G.NEAR - .30) * 4) * math.sin((t - G.NEAR - .30) * 20) * (near and t > G.NEAR + .30)
        bits.put(th["roll"], O + Vector((.61, -.30, .88 + pull) if near else (.78, -.12, 1.02)), (0, swing, -6), 1.25 if near else 1.0)
        th["roll"].hide_render = False
    th["sprout"].scale = (max(.001, k),) * 3
    if t >= G.BARE:
        bits.put(th["roll"], O + Vector((.78, -.05, 1.00)), (0, swing, -6), 1.0)
    # ---------------------------------------- it rains money, and it is for sale
    if G.RAIN <= t < G.WHY:
        for j in range(3, 9):
            o, r = crown.extra[j], np.random.default_rng(j)
            x0 = (-1.14, -.14, -.02, .12, -1.08, .84)[j - 3]
            q = facing((r.uniform(-1, 1), -.2, .3), (0, -1, .3), o["side"])
            crown.drift(o, (t - G.RAIN + .25 - .16 * (j % 4)) / 1.55, (x0, -.38 - .05 * (j % 3), 1.95), q, Vector((x0 + .05, -.55, .02)), facing((1, r.uniform(-1, 1), 0), (0, -.4, 1), 1), .10, 1.5, j, 1.05)
    if t >= G.SIGN:
        k = pop(t, G.SIGN, .32)
        turn = 30 * math.exp(-(t - G.SIGN) * 2.6) * math.cos((t - G.SIGN) * 9) + 2.0 * math.sin(t * 1.9)
        knot = Vector((.40, -.16, 1.04) if not G.WHY <= t < G.HUSH else (.47, -.16, 1.04))
        a = math.radians(turn)
        bits.put(th["price"], O + knot + Vector((-.36 * math.sin(a), 0, -.36 * math.cos(a))), (0, turn, 0), max(.01, k))
    else:
        bits.away(th["price"])
    # ---------------------------------------- the longest second of his life
    if G.HUSH <= t < G.LOST:
        o = crown.extra[5]
        q = facing((.4 * o["side"], -.2, -.7), (0, -1, .1), o["side"])
        crown.drift(o, (t - G.LEAF) / (G.LAND - G.LEAF), (.10, -.14, 1.30), q, Vector((-.02, -1.20, .030)), facing((1, .20, 0), (0, -.85, 1), o["side"]), .17, 1.75, 0, 1.45)
    # ---------------------------------------- something that is really alive
    if G.REAL <= t < G.BARE:
        hold(th["plant"], pip, (-.01, -.415, .265 + .006 * math.sin(t * 2.4)), (0, 2 * math.sin(t * 1.7), 0)); th["plant"].scale = (1.2,) * 3
        for n, side in (("wing.L", 1), ("wing.R", -1)):                     # both wings round the pot
            pip.reach(n, np.array([(side * .262, -.015, .625), (side * .350, -.230, .455), (side * .095 - .01, -.440, .345)]), under=(-side, .2, 0))
        k = pop(t, G.TURN, .75)
        th["loving"].rotation_euler = (math.radians(46 * k), math.radians(64 * (1 - k) + 7 * math.sin(t * 3.2) * k), 0); th["loving"].scale = (1 + .45 * k,) * 3
    else:
        bits.away(th["plant"])
    # ---------------------------------------- and one leaf stays
    if t >= G.STICK - .55:
        o, side = th["brow"], th["brow"]["side"]
        seat = Vector((.012, -.300, .985))
        flap = ease(t, G.PUFF, G.PUFF + .14) * (1 - ease(t, G.PUFF + .30, G.PUFF + .52)) + .10 * math.exp(-max(0, t - G.PUFF - .52) * 7) * math.cos((t - G.PUFF - .5) * 22) * (t > G.PUFF + .52)
        q = facing((.10, -.10 - 1.1 * flap, -1 + 1.25 * flap), (0, -1, -.18 - 1.2 * flap), side)
        m = x.arm.matrix_basis @ x.b["head"].matrix @ x.rest["head"].inverted()
        at, turn = (m @ Matrix.Translation(seat)).to_translation(), m.to_quaternion() @ q
        s = (t - G.STICK + .55) / .55
        if s < 1:
            high = at + Vector((.34, -.15, .95))
            o.location = high.lerp(at, s) + Vector((.12 * math.sin(s * 9) * (1 - s), 0, 0)); o.rotation_quaternion = Quaternion((0, 1, 0), 1.2 * math.sin(s * 9) * (1 - s)) @ turn
        else:
            o.location, o.rotation_quaternion = at, turn
        o.scale = (1.3,) * 3


def S_(show, k, d=0.0):
    return show.S(k, d)


_ = add, lin, stage
