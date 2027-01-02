"""Season 1, episode 20, "The Day Miso Took a Nap": the cat sleeps, Otto sees his chance, and Pip needs no help any more.

How the trick comes out: Pip counts on three feathers. Nobody stops time; Otto stands still all by himself. Run it with show.py.
"""

import math

import bits
import locations
import numpy as np
import rig
import stage
import wardrobe
from bits import away, on, put
from kit import sheet, text
from locations import DOOR
from mathutils import Matrix, Vector
from stage import ball, box, cyl, holder, lathe, plate, pop, tube

PAUSES = {"a1": .45, "b1": 1.30, "c1": .62, "d1": .36, "e1": .46, "f1": .12, "g1": .34, "g2": .30, "h1": .70, "h2": .34, "i1": 3.0, "j1": .70, "k1": 3.0, "l1": 1.45, "m1": .62}
MOVES = ("pip_phone", "otto_phone")                                        # Pip is in two sets here, so the phones are this file's own (see `spare`)
CUT = {}
NAP = (.72, .42, .285, -6)                                                 # Miso's pouf
CAP, BANK = {"courier": ("cap",)}, {"courier": ("cap",), "banker": ()}     # every new costume goes on top of the last one
ALL = {"courier": ("cap",), "banker": (), "boss": ("moustache", "box")}
TABLE = (-1.02, .22, .40)
TOUCH = Vector((.43, .00, .80))                                            # where the wing and the paw meet


def script(S, E):
    c = CUT
    c |= dict(PEEK=S("b1", -1.00), HAT=E("b1", .06), DOOR=S("c1", -.24), ZERO=S("d1", -.20), RING=S("e1", -.34), MINE=S("f1", -.10), BOSS=S("g1", -.28), FLIP=E("g1", .03), COUNT=S("h1", -.34), ALONE=E("h2", .72), WAKE=S("i1", -.72), DONE=S("j1", -.36),
              WARM=E("j1", .16), TOAST=S("k1", -1.14), CLOSE=S("k1", -.18), TIRED=S("l1", -.42), YES=S("m1", -.36), SWAP=S("m1", .34), SLEEP=E("m1", .42))
    c |= dict(F1=S("h1", -.02), F2=S("h1") * .46 + E("h1") * .54, F3=S("h2", -.02), LEAP=c["TOAST"] + .30, LAND=c["TOAST"] + .80, PECK=S("k1", .52), CHOMP=E("k1", .46))
    c |= dict(CAPS=c["ALONE"] + .26, WIG=c["ALONE"] + .50, LIP=c["ALONE"] + .76, END=E("m1", 3.3))
    G = type("G", (), c)
    gone = dict(act="gone")                                                # Otto is not in this picture
    return dict(
        end=G.END, light="night", cast={"home": ("pip", "otto", "miso"), "den": ("otto",), "door": ("pip", "otto")},
        shots=[
            (0, ("home", (.60, -1.30, .96), (.62, -1.16, .96), (.71, .2, .96), (.71, .2, .94), 50, 2.6, gone)),      # wide awake, or is it?
            (G.PEEK, ("home", (.26, -2.95, .94), (.30, -2.70, .94), (.37, .2, .86), (.38, .2, .87), 45, 3.0)),
            (G.DOOR, ("door", (.34, -2.55, .84), (.36, -2.25, .86), (.44, 0, .90), (.44, 0, .92), 46, 2.6, dict(wear=CAP))),        # try one
            (G.ZERO, ("door", (.00, -3.55, .90), (-.02, -3.38, .90), (-.02, 0, .88), (-.04, 0, .88), 42, 4.0, dict(wear=CAP))),
            (G.RING, ("den", (.06, -1.75, .90), (.02, -1.55, .90), (.00, 0, .82), (.00, 0, .82), 50, 3.0, dict(wear=BANK)), ("home", (-.44, -1.75, .92), (-.45, -1.65, .92), (-.50, 0, .86), (-.50, 0, .86), 50, 2.6, gone)),      # try two
            (G.MINE, ("home", (-.50, -2.45, .88), (-.49, -2.35, .88), (-.46, 0, .84), (-.46, 0, .84), 50, 2.4, gone)),
            (G.BOSS, ("home", (-.16, -3.05, .96), (-.16, -3.00, .96), (-.17, 0, .93), (-.17, 0, .93), 42, 4.5, dict(wear=ALL))),      # try three; the camera stands as still as Pip
            (G.COUNT, ("home", (-.02, -3.15, .54), (-.05, -2.92, .58), (-.405, 0, .95), (-.405, 0, .97), 50, 2.4, gone)),      # the picture of the season
            (G.ALONE, ("home", (-.17, -2.60, .98), (-.15, -2.45, .96), (-.12, 0, .80), (-.12, 0, .76), 46, 3.4, dict(wear=ALL))),
            (G.WAKE, ("home", (.32, -2.70, .96), (.34, -2.55, .97), (.38, .2, .87), (.39, .2, .88), 44, 3.0, gone)),
            (G.DONE, ("home", (1.05, -2.34, 1.02), (.97, -2.22, 1.00), (.385, .1, .87), (.385, .1, .87), 42, 2.8, gone)),
            (G.TOAST, ("home", (-.50, -2.85, .92), (-.52, -2.70, .94), (-.68, 0, .88), (-.68, 0, .89), 46, 3.6, gone)),
            (G.CLOSE, ("home", (-.50, -2.45, .92), (-.52, -2.22, .94), (-.58, 0, .89), (-.59, 0, .90), 50, 2.4, gone)),
            (G.TIRED, ("home", (-.16, -2.35, 1.32), (-.17, -2.10, 1.28), (-.20, 0, .76), (-.20, 0, .77), 46, 2.6)),
            (G.YES, ("home", (.34, -2.60, 1.00), (.35, -2.48, 1.00), (.38, .2, .85), (.38, .2, .85), 44, 3.0)),
            (G.SLEEP, ("home", (.10, -3.25, .98), (.10, -3.50, 1.00), (.11, 0, .67), (.11, 0, .69), 42, 5.0)),      # everybody
        ],
        otto=[
            (0, dict(mood="sneaky", to="right", front="floor", side="floor", phone=0, at=(-.75, .22, 10))), (G.PEEK, dict(at=(-.55, .22, 10), tilt=8)), (G.PEEK + .04, dict(at=(.05, .20, 10), to=(28, 18, 4), nod=5)), (S("b1", -.12), dict(mood="greedy", to="us", nod=-3, tilt=-6, side="chin")), (S("b1", .45), dict(tilt=6, nod=5, mood="sneaky")),
            (G.HAT, dict(hop=True, mood="proud")),
            (G.DOOR, dict(mood="panic", to="us", front="up", side="up", at=(.46, -.02, -6), nod=2, tilt=-5, shake=1.5)), (S("c1"), dict(hop=True, tilt=5)), (S("c1", .5), dict(tilt=-4)),
            (G.ZERO, dict(mood="greedy", to="left", nod=0, tilt=4, at=(.44, .02, -16))), (S("d1", .55), dict(mood="shock", to=(-24, -18, 0))), (S("e1", -1.18), dict(mood="shock", to=(-10, -6, -14), front="floor", side="floor", nod=4)), (S("e1", -.72), dict(mood="sad", nod=9, tilt=-7)),
            (G.RING, dict(mood="sweet", to="us", at=(0, 0, 0), front="wave", side="phone", nod=3, tilt=-9)), (S("e1"), dict(mood="panic", hop=True, tilt=7, nod=-3, back=1)), (S("e1", .55), dict(tilt=-8)),
            (G.BOSS, dict(mood="panic", to="us", at=(.20, -.02, 0), front="up", side="wave", back=1, tilt=0, nod=0)), (G.BOSS + .3, dict(mood="bossy", tilt=-6)), (S("g1", .5), dict(tilt=6)), (G.FLIP + .25, dict(mood="panic", front="chin", side="up", to="left", tilt=-4)), (S("g2"), dict(mood="sneaky", nod=5)), (S("g2", .5), dict(tilt=5)),
            (G.ALONE, dict(mood="shock", to="us", at=(-.12, -.05, 0), front="chin", side="floor", back=0, tilt=0, nod=-2)), (G.CAPS, dict(to=(0, 0, 14))), (G.WIG, dict(to=(10, 20, -6))), (G.LIP, dict(to=(0, 0, -16), mood="panic")), (G.LIP + .30, dict(mood="sad", front="floor", nod=10, small=.7, tilt=-5)),
            (G.TIRED, dict(mood="sad", to="us", at=(-.20, -.05, 0), small=.9, front="hug", side="hug", nod=9, tilt=-7)), (S("l1", .1), dict(mood="plead", nod=-2)), (S("l1", 1.1), dict(tilt=8)), (E("l1", -.2), dict(nod=6, tilt=3)),
            (G.YES, dict(mood="plead", to=(26, 16, 10), at=(.10, .14, 8), small=.8, nod=-6, tilt=6)), (G.SWAP + .16, dict(mood="sweet", to=(0, 0, 0), nod=4, tilt=8, hop=True)),
            (G.SLEEP, dict(mood="sweet", to=(4, 0, 0), at=(.19, .08, 0), small=1, front="hug", side="hug", nod=8, tilt=9)),
        ],
        more=dict(gone=[(0, dict(at=(0, 8, 0), phone=0))]),
        pip=[
            (0, dict(at=(-2.2, .3, 0), R="down", L="down", phone=0, mood="calm")),
            (G.ZERO, dict(at=(-.44, -.05, 14), R="look", L="hip", mood="calm", to=(-12, -14, 6), nod=3, tilt=-5)), (S("d1"), dict(to=(22, 16, 0), tilt=4)), (S("d1", .6), dict(nod=8, mood="sly")), (S("d1", .95), dict(nod=0, tilt=-4)),
            (G.RING, dict(at=(-.50, -.05, 4), R="ear", L="down", mood="calm", to=(-6, -14, -2), tilt=-3, nod=0)), (S("e1", .3), dict(mood="doubt", to=(0, -16, 4))),
            (G.MINE, dict(at=(-.48, -.05, 2), R="low", L="look", mood="calm", to=(6, 8, -12), nod=5, tilt=3)), (S("f1", .25), dict(to="us", nod=0)), (S("f1", .9), dict(tilt=-3, nod=4)), (E("f1"), dict(mood="sly", nod=0)),
            (G.BOSS, dict(at=(-.50, -.05, 6), R="look", L="down", mood="calm", to="us", nod=0, tilt=0)), (S("g1", .12), dict(to=(3, 17, 12))), (S("g2"), dict(to=(3, 19, 0), mood="sly")), (E("g2"), dict(to="us")),
            (G.COUNT, dict(at=(-.48, -.05, 8), R="hip", L="up", mood="calm", to=(8, 14, 10), nod=-2, tilt=-4)), (G.F2 - .05, dict(to=(12, 17, 13), tilt=3)), (G.F3 - .05, dict(to="us", mood="brave", nod=4, tilt=0)), (E("h2", -.05), dict(nod=0, mood="happy", tilt=-3)),
            (G.ALONE, dict(at=(-2.2, .3, 0), L="down", R="down")),
            (G.WAKE, dict(at=(-.02, .12, 12), mood="calm", to=(24, 16, 0), R="hip", tilt=3, nod=0)), (S("i1", .2), dict(to=(30, 18, 4), mood="happy", tilt=-3)),
            (G.DONE, dict(at=(-.02, .12, 20), mood="happy", to=(20, 14, 4), nod=0, tilt=-4)), (S("j1", .1), dict(nod=5, tilt=4)), (S("j1", .75), dict(nod=-2)), (G.WARM + .5, dict(mood="happy", nod=3, tilt=7)), (G.WARM + 1.0, dict(tilt=5)),
            (G.TOAST, dict(at=(-.40, -.02, -4), mood="calm", to="us", R="down", L="down", nod=0, tilt=0)), (G.LEAP, dict(mood="shock", to=(-24, -18, 6), hop=True, L="up", R="high", tilt=6, nod=-4)), (G.LAND, dict(mood="brave", nod=2, tilt=-3, L="hip")),
            (G.CLOSE, dict(mood="doubt", to=(-30, -18, 2), nod=3, tilt=-8, L="hip")), (G.PECK - .10, dict(to=(-36, -14, 2), nod=12, tilt=-14, speed=1.6)), (G.PECK + .10, dict(nod=-2, tilt=-2, to=(-26, -16, 2), mood="calm")), (G.PECK + .45, dict(to="us", mood="happy", tilt=5)), (E("k1", .08), dict(R="look", nod=4, to=(-6, -4, -10))), (G.CHOMP + .12, dict(mood="joy", nod=0, tilt=-5)),
            (G.TIRED, dict(at=(-2.2, .3, 0), R="down", L="down", mood="calm")),
            (G.SLEEP, dict(at=(-.37, .02, 8), mood="calm", to=(12, 0, 0), nod=12, tilt=13, L="down", R="hug")),
        ],
        miso=[
            (0, dict(at=NAP, mood="calm", to=(0, 0, 0), nod=-9, tilt=-4)), (S("a1", .45), dict(nod=2, tilt=4)), (E("a1", .02), dict(mood="asleep", nod=17, tilt=7, speed=.7)),
            (G.BOSS, dict(at=(1.6, *NAP[1:]))), (G.WAKE, dict(at=NAP)),      # half a cat at the edge of a picture is no cat
            (G.WAKE + .30, dict(mood="bored", nod=3, tilt=-3, to=(-16, -8, 0), speed=.8)), (S("i1", -.02), dict(mood="calm", to="pip", tilt=4)), (S("i1", .5), dict(nod=4)), (E("i1", .05), dict(nod=0)),
            (G.DONE, dict(mood="calm", to=(-30, -16, 0))), (E("j1", .02), dict(mood="kind", nod=5, tilt=-5)), (G.WARM + .9, dict(nod=8, tilt=-7)),
            (G.TOAST, dict(mood="asleep", nod=14, to=(0, 0, 0))), (G.YES, dict(mood="kind", to=(-34, -14, -8), nod=4, tilt=-4)), (S("m1", .1), dict(nod=10, tilt=3)), (E("m1", .05), dict(nod=3, mood="calm")),
            (G.SLEEP, dict(mood="bored", to=(-20, -10, -4), nod=8, tilt=-6)), (G.SLEEP + .55, dict(mood="asleep", nod=17, tilt=-9, to=(-8, 0, 0), speed=.6)),
        ],
        tips=[(G.F3, E("h2", .68), "Hurry + secret + no proof = stop"), (E("m1", 1.3), G.END, "Pause. Check. Verify. Then nap.")],
        cues=[(E("a1", .05), "purr"), (G.PEEK, "tap"), (G.HAT, "pop"), (G.DOOR, "shock"), (G.ZERO + .05, "pop"), (S("e1", -1.18), "boing"), (G.RING, "ring"), (G.RING + .16, "pop"), (G.MINE, "beep"), (G.BOSS, "boing"), (G.FLIP, "go"), (G.COUNT, "cut"), (G.F1, "tick"), (G.F2, "lock"), (G.F3, "pop"),
              (G.CAPS, "pop"), (G.WIG, "pop"), (G.LIP, "squeak"), (G.WAKE + .12, "pop"), (G.WARM + .32, "coin"), (G.LEAP, "boing"), (G.LEAP + .04, "shock"), (G.PECK, "pop"), (G.CHOMP, "chomp"), (G.TIRED, "sad"), (G.SWAP + .16, "pop"), (G.SLEEP + .25, "purr"), (E("m1", 1.3), "end"), (E("m1", 1.9), "purr")],
        moods=[(0, 1), (G.PEEK, 0), (G.DOOR, 2), (G.COUNT, 1), (G.TOAST, 0), (G.PECK, 2), (G.TIRED, 1)],
        silent=[(G.ALONE, G.WAKE)],
    )


# ------------------------------------------------------------------ things

def mask(half, tall, bend, eye, strap):
    """A sleep mask with two wide open eyes painted on it. Its middle is the origin; `strap` is the path from its right end round the head."""
    y = lambda x: bend * x * x  # noqa: E731
    edge = lambda x: tall * max(0, 1 - abs(x / half) ** 3.2) ** .5  # noqa: E731
    low = lambda x: -edge(x) + .42 * tall * math.exp(-(x / (half * .20)) ** 2)  # noqa: E731
    u = np.linspace(-half, half, 41)
    hi, lo = np.array([edge(a) for a in u]), np.array([low(a) for a in u])
    f = lambda p, q: (half * (2 * p - 1), bend * (half * (2 * p - 1)) ** 2, np.interp(half * (2 * p - 1), u, lo) * (1 - q) + np.interp(half * (2 * p - 1), u, hi) * q)  # noqa: E731
    parts = [sheet(f, 41, 7, "#3548B8", "fabric", thick=.014), tube([(a, y(a) - .004, b) for a, b in [*zip(u, hi), *list(zip(u, lo))[::-1]]], .010, "#FFD45C", "shiny", closed=True), tube(strap, .012, "#FFD45C", "fabric")]
    for s, (gx, gz) in ((-1, (.16, .10)), (1, (-.10, .16))):                # not quite looking the same way
        r, turn = tall * .74, math.degrees(math.atan(2 * bend * eye)) * s
        e = holder("eye", [cyl((0, 0, 0), r, .012, "#FFFFFF", "soft", rot=(90, 0, 0), bevel=.004), cyl((gx * r, -.008, gz * r), r * .66, .010, "#3FA845", "soft", rot=(90, 0, 0), bevel=.003), cyl((gx * r, -.014, gz * r), r * .36, .010, "#15151C", "matt", rot=(90, 0, 0), bevel=.002),
                           ball((gx * r + r * .20, -.021, gz * r + r * .22), r * .13, "#FFFFFF", "glow"), *[tube([(r * .98 * math.sin(a), -.002, r * .98 * math.cos(a)), (r * 1.36 * math.sin(a * 1.1), -.012, r * 1.36 * math.cos(a * 1.1))], .005, "#15151C") for a in (-.62, -.2, .2, .62)]])
        e.location, e.rotation_euler = (s * eye, y(eye) - .018, -.02 * tall), (0, 0, math.radians(turn))
        parts.append(e)
    return holder("mask", parts)


def bread(size=1.0, bites=()):
    """The outline of a slice of toast, standing on its lower edge."""
    p = [(-.095, 0), (.095, 0), (.098, .12), *[(.122 * math.cos(a), .160 + .062 * math.sin(a)) for a in np.linspace(-.25, math.pi + .25, 30)], (-.098, .12)]
    out, mid = [], np.array((0, .105))
    for a, b in zip(p, p[1:] + p[:1]):
        for k in np.linspace(0, 1, 5, endpoint=False):
            q = (np.array(a) * (1 - k) + np.array(b) * k - mid) * size
            while any(math.hypot(q[0] + mid[0] - x, q[1] + mid[1] - z) < r for x, z, r in bites):    # inwards, until the beak did not reach
                q = q * .98
            out.append(tuple(mid + q))
    return out


def toast():
    """A slice of toast: the holder, the whole slice, the bitten slice."""
    faces = []
    for bites in ((), ((.118, .206, .060), (.058, .246, .050), (.146, .140, .052))):
        faces.append([plate(bread(k, [(x, z, r - .006 + .010 * (1 - k)) for x, z, r in bites]), d, colour, "matt", r=.004) for k, d, colour in ((1, .024, "#A8622B"), (.86, .031, "#F0BF77"), (.60, .035, "#DB9A4C"))])
    return holder("toast", [q for f in faces for q in f]), faces


def disguise():
    """Round glasses and a moustache for somebody very flat."""
    ring = lambda s: [(s * .050 + .041 * math.cos(a), -.030, .155 + .041 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)]  # noqa: E731
    return holder("disguise", [*[tube(ring(s), .0070, "#15151C", "shiny", closed=True) for s in (-1, 1)], *[cyl((s * .050, -.029, .155), .037, .003, "#E8F4FF", "soft", rot=(90, 0, 0), bevel=0) for s in (-1, 1)], *[ball((s * .050 - .010, -.033, .152), (.014, .004, .016), "#15151C", "shiny") for s in (-1, 1)],
                               tube([(-.011, -.030, .160), (0, -.032, .165), (.011, -.030, .160)], .006, "#15151C", "shiny"), *[tube([(0, -.032, .083), (s * .030, -.036, .090), (s * .062, -.034, .076), (s * .086, -.030, .092)], .015, "#2B1B16", "fabric", taper=(.8, 1.1, .8, .15)) for s in (-1, 1)]])


def toaster():
    red, steel = "#D9402F", "#D5DCE6"
    return holder("toaster", [box((0, 0, .115), (.36, .20, .200), red, "shiny", r=.055), box((0, 0, .222), (.27, .050, .006), "#1B1B22", r=.002), box((0, -.101, .115), (.22, .006, .10), steel, "metal", r=.003), box((.185, 0, .15), (.030, .050, .020), "#1B1B22", "shiny", r=.006),
                              *[cyl((x, y, .012), .020, .026, "#1B1B22") for x in (-.12, .12) for y in (-.06, .06)]])


def clock():
    """Big hurry."""
    red = "#F0402F"
    return holder("clock", [cyl((0, 0, 0), .088, .040, red, "shiny", rot=(90, 0, 0)), cyl((0, -.020, 0), .070, .010, "#FFFFFF", "soft", rot=(90, 0, 0), bevel=.002), box((0, -.028, .022), (.011, .006, .052), "#15151C", r=.002), box((.018, -.028, .006), (.042, .006, .011), "#15151C", r=.002, rot=(0, 20, 0)),
                            *[ball((s * .060, 0, .088), (.036, .030, .028), red, "shiny", rot=(0, s * 38, 0)) for s in (-1, 1)], *[cyl((s * .050, 0, -.090), .010, .040, red, "shiny", rot=(0, -s * 28, 0)) for s in (-1, 1)], tube([(-.022, 0, .100), (0, 0, .122), (.022, 0, .100)], .007, "#D5DCE6", "metal")])


def hush():
    """Big secret: a speech bubble with a lock on it."""
    o = [(.115 * math.cos(a), .078 * math.sin(a)) for a in np.linspace(-1.9, 2 * math.pi - 2.35, 40)]
    return holder("hush", [plate([*o, (-.085, -.125)], .024, "#FFFFFF", "soft", r=.008), box((0, -.024, -.016), (.084, .022, .066), "#FFB92E", "shiny", r=.014), tube([(-.026, -.024, .012), (-.026, -.024, .034), (0, -.024, .056), (.026, -.024, .034), (.026, -.024, .012)], .009, "#8A93A6", "metal"), ball((0, -.037, -.012), (.010, .005, .010), "#2A1B10"), box((0, -.037, -.026), (.008, .006, .020), "#2A1B10", r=.002)])


def paper():
    """No proof: a letter that says nothing."""
    return holder("paper", [box((0, 0, 0), (.160, .014, .205), "#FFFFFF", "soft", r=.006), *[box((-.018 * (i % 2), -.009, .075 - i * .022), (.120 - .036 * (i % 2), .004, .009), "#9AA3B5", r=.001) for i in range(3)], text("?", (0, -.012, -.036), .135, "#E0382F", depth=.004)])


def feather():
    """One finger of a wing, pointing up from the origin."""
    side = [(.000, 0), (.020, .020), (.030, .075), (.024, .130), (0, .165)]
    o = [*side, *[(-x, z) for x, z in side[-2:0:-1]]]
    return holder("feather", [plate(o, .014, "#4A5AA6", "fabric", r=.006), tube([(0, -.014, .01), (0, -.014, .135)], .0035, "#C4D2FF", "matt")])


def mug():
    c = "#F2B632"
    return holder("mug", [lathe((0, 0, 0), [(.052, 0), (.060, .010), (.062, .125), (.054, .128), (.052, .105), (.01, .104)], c, "shiny"), tube([(.056, 0, .098), (.098, 0, .092), (.100, 0, .046), (.056, 0, .030)], .011, c, "shiny"), cyl((0, 0, .108), .052, .006, "#6B3F22", "shiny", bevel=.001), box((0, -.0615, .066), (.030, .004, .030), "#FFFFFF", r=.001, rot=(0, 45, 0))])


def card():
    """Pip's own bank card; the number on it is a picture of a telephone."""
    return holder("card", [box((0, 0, 0), (.215, .012, .138), "#1F8F8A", "shiny", r=.014), box((-.062, -.008, .026), (.042, .005, .032), "#FFD45C", "metal", r=.004), *[box((-.060 + i * .040, -.008, -.036), (.030, .004, .012), "#FFFFFF", "soft", r=.002) for i in range(4)],
                           tube([(.036, -.010, .046), (.040, -.011, .018), (.066, -.011, .010), (.078, -.010, .010)], .007, "#FFFFFF", "soft"), ball((.036, -.010, .046), (.012, .007, .010), "#FFFFFF", "soft"), ball((.080, -.010, .010), (.010, .007, .012), "#FFFFFF", "soft")])


def pillow():
    side = lambda s: sheet(lambda u, v: ((a := 2 * u - 1) * (.245 - .030 * (1 - (b := 2 * v - 1) ** 2)), s * .100 * (np.clip(1 - a ** 4, 0, 1) * np.clip(1 - b ** 4, 0, 1)) ** .5, b * (.170 - .024 * (1 - a ** 2))), 25, 21, "#F4F7FB", "linen", thick=.004)  # noqa: E731
    band = lambda x: tube([(x * (.97 + .03 * b * b), -.101 * ((1 - (x / .24) ** 4) * (1 - b ** 4)) ** .5 - .001, b * (.147 + .02 * (x / .24) ** 2)) for b in np.linspace(-.97, .97, 15)], .009, "#5E95F2", "fabric")  # noqa: E731
    return holder("pillow", [side(1), side(-1), *[band(x) for x in (-.15, -.05, .05, .15)]])


def things():
    def home():
        t, m = bits.table(.56, .44, TABLE[2]), toaster()
        put(t, (TABLE[0], TABLE[1], 0)); put(m, TABLE, (0, 0, 6))
        slice_, faces = toast()
        bubble = holder("bubble", [ball((0, 0, 0), 1, "#6FC8FF", "glass"), ball((-.42, -.80, .42), (.16, .08, .20), "#FFFFFF", "glow")])
        next(n for n in bubble.children[0].data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .55
        return dict(tel_home=stage.phone("#E8483F", "#8FD9FF", 1.2), nap=mask(.245, .088, 1.15, .118, [(.240, .066, 0), (.272, .18, 0), (.292, .285, 0), (.240, .43, .01), (0, .535, .02), (-.240, .43, .01), (-.292, .285, 0), (-.272, .18, 0), (-.240, .066, 0)]),
                    nap2=mask(.305, .112, 1.55, .150, [(.305, .144, 0), (.338, .28, 0), (.290, .52, .01), (0, .650, .02), (-.290, .52, .01), (-.338, .28, 0), (-.305, .144, 0)]),
                    bubble=bubble, toast=slice_, faces=faces, fake=disguise(), toaster=m, mug=mug(), card=card(), pillow=pillow(), feathers=[feather() for _ in range(3)], signs=[clock(), hush(), paper()])

    def door():
        b, l = bits.crate(.34, "#D2A06A")
        return dict(crate=b, lids=l, app=bits.basket(), tel_door=stage.phone("#E8483F", "#8FD9FF", 1.2))
    return {"home": home, "door": door, "den": lambda: dict(tel_den=stage.phone("#23252E", "#8FD9FF", 1.3))}


# ------------------------------------------------------------------ acting

def world(x, p):
    return x.arm.matrix_basis @ Vector(p)


def smooth(t, a, b):
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def spare(show):
    """Once: put the engine's phones away, and make loose copies of the cap, the wig and the moustache that can fall off."""
    if hasattr(show, "loose"):
        return
    own = [show.th[k] for k in ("tel_home", "tel_door", "tel_den")]
    away(*[o for cols in show.show.values() for o in cols[1].objects if o.name.startswith("phone") and o not in own])
    show.loose, home = {}, show.show["home"][1]

    def copy(o, parent, rest):
        c = o.copy(); home.objects.link(c)
        c.parent, c.parent_type, c.matrix_parent_inverse, c.matrix_basis = parent, "OBJECT", Matrix() if rest else o.matrix_parent_inverse, o.matrix_basis
        c.hide_render = c.hide_viewport = False
        for q in o.children:
            copy(q, c, False)
    for o in show.x["otto"].arm.children:
        name = {"courier": "cap", "banker": "wig", "boss": "lip"}.get(o.get("costume"))
        if name and (name == "wig" or o.name.startswith(("cap", "moustache"))):
            if name not in show.loose:
                show.loose[name] = holder(name, []); home.objects.link(show.loose[name])
                for c in show.loose[name].users_collection:
                    if c != home:
                        c.objects.unlink(show.loose[name])
            copy(o, show.loose[name], True)


def drop(thing, x, middle, shift, rot):
    """A loose copy: where it was on Otto, moved by `shift` and turned about its own middle."""
    c = Vector(middle)
    m = x.arm.matrix_basis @ Matrix.Translation(c + Vector(shift)) @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ Matrix.Rotation(math.radians(rot[0]), 4, "X") @ Matrix.Translation(-c)
    thing.rotation_mode = "QUATERNION"
    thing.location, thing.rotation_quaternion = m.to_translation(), m.to_quaternion()


def steady(show, t):
    """At a cut Pip stands at a new place without having walked there."""
    x, a, off = show.x["pip"], show.a["pip"], show.off[show.place]
    if any(abs(t - c) < .06 for c in show.cuts):
        p = a.get("at", t)
        x.place((off + p[0], p[1], 0), p[2]); x.turn("body", 0, 1.5 * math.sin(t * 1.7), 0)
        x.turn("foot.L"); x.turn("foot.R"); x.turn("bag")


def telephone(o, x, a, t):
    """Pip's phone in the right wing: at the ear, or in front."""
    p, ear = x.tip["R"], a.share("R", "ear", t)
    stage.hold(o, x, p[-1] * .6 + p[-2] * .4 + np.array((.022, -.105, .045 + .02 * ear)), (-12 * (1 - ear), 10 * ear, 125 * ear + 20))


def act(t, c, show):
    G = type("G", (), CUT)
    spare(show)
    show.s.light = "night"
    if "pip" in show.s.cast[show.place]:
        steady(show, t)
    {"home": at_home, "door": at_door, "den": at_den}[show.place](t, G, show)


def at_door(t, G, show):
    th, otto, pip = show.th, show.x["otto"], show.x["pip"]
    # a parcel on the head; at "No parcel" it jumps off, opens, and there is nothing in it
    off = t - (G.RING - .84)
    if off < 0:
        j = .035 * abs(math.sin(t * 17)) * (t < G.ZERO + .5)
        on(otto, "bulb", (.0, .07, 1.175 + j), (0, 5 * math.sin(t * 13) * (t < G.ZERO + .5), 8), th["crate"])
        bits.lids(th["lids"], .05 + .10 * abs(math.sin(t * 17)) * (t < G.ZERO))
    else:
        k, hop = min(1, off / .46), pop(t, G.RING - .38, .22)
        put(th["crate"], (DOOR + .46 - .16 * k, .05 - .72 * k ** .6, 1.20 - 1.18 * k * k + .22 * math.sin(math.pi * k)), (-360 * k, 0, 8 - 20 * k))
        bits.lids(th["lids"], max(.05, hop))
    if G.ZERO <= t < G.RING:
        telephone(th["tel_door"], pip, show.a["pip"], t)
        k = pop(t, G.ZERO + .06, .28)
        put(th["app"], world(pip, (-.04, -.10, 1.05 + .39 * k)), (0, 3 * math.sin(t * 2.5), 0), max(.02, 1.12 * k))
    else:
        away(th["tel_door"], th["app"])


def at_den(t, G, show):
    x = show.x["otto"]
    stage.hold(show.th["tel_den"], x, x.tip["arm6"][-3] + np.array((.030, -.045, .03)), (0, 14, 52))
    if t < G.RING + .16:                                                   # the wig arrives a moment later
        wardrobe.wear(x, CAP)


def at_home(t, G, show):
    th, otto, pip, miso, a = show.th, show.x["otto"], show.x["pip"], show.x["miso"], show.a["pip"]
    here = show.opt.get("act") != "gone"
    # ---- Miso's mask: over the eyes, up on the forehead, and at last a present for Otto
    up = pop(t, G.WAKE + .22, .34) if t < G.TOAST else 1.0
    if t < G.SWAP:
        on(miso, "head", (0, -.335 + .070 * up, .872 + .185 * up), (-38 * up, 3 * up, 0), th["nap"], 1 - .08 * up)
    else:
        away(th["nap"])
    if t >= G.SWAP and here:
        k = smooth(t, G.SWAP, G.SWAP + .20)
        on(otto, "head", (0, -.318, .712), (0, -4, 0), th["nap2"])
        if k < 1:
            a0 = on(miso, "head", (0, -.335, 1.02)); b0 = th["nap2"].location.copy()
            th["nap2"].location = a0.lerp(b0, k) + Vector((0, -.16 * math.sin(math.pi * k), .10 * math.sin(math.pi * k)))
            th["nap2"].scale = (.80 + .20 * k,) * 3
    else:
        away(th["nap2"])
    # ---- a bubble at the sleeping nose
    sleeps = smooth(t, G.PEEK - .28, G.PEEK) * (t < G.WAKE + .12) or smooth(t, G.SLEEP + .7, G.SLEEP + 1.3)
    if sleeps > .01:
        r = (.030 + .026 * (.5 - .5 * math.cos(t * 2.0))) * sleeps
        on(miso, "head", (.030, -.352 - r * .8, .770 - r * .2), (0, 0, 0), th["bubble"], r)
    else:
        away(th["bubble"])
    # ---- what Pip holds
    if G.RING <= t < G.BOSS:
        telephone(th["tel_home"], pip, a, t)
    else:
        away(th["tel_home"])
    if G.MINE <= t < G.BOSS:
        p = pip.tip["L"][-1]
        stage.hold(th["card"], pip, p + np.array((.010, -.060, .020)), (-8, -6, 6))
    else:
        away(th["card"])
    if G.BOSS <= t < G.COUNT:                                              # not a drop is spilled
        stage.hold(th["mug"], pip, pip.tip["R"][-1] + np.array((.070, -.040, .008)), (0, 0, 170))
    else:
        away(th["mug"])
    if G.COUNT <= t < G.ALONE:                                             # the room steps back
        lamps(show, smooth(t, G.COUNT, G.F1 + .5), (1.25, .50, 1.5, 1.5), .11)
    count(t, G, th, pip)
    breakfast(t, G, th, pip)
    if t >= G.WARM and t < G.TOAST:                                        # a wing and a paw
        k = smooth(t, G.WARM, G.WARM + .38)
        q = pip.arm.matrix_basis.inverted() @ (TOUCH + Vector((-.03, 0, .006 * math.sin(t * 2))))
        now, sh = a.get("L", t), np.array((.262, -.015, .625))
        pip.reach("wing.L", now * (1 - k) + np.array([sh, (sh + np.array(q)) / 2 + (.0, -.05, -.05), np.array(q)]) * k, under=(-1, .2, 0))
        paw(miso, TOUCH + Vector((.035, 0, .006 * math.sin(t * 2))), k)
    elif G.WAKE <= t < G.WARM:                                             # ready to stop time, just in case
        k = smooth(t, show.S("i1", -.15), show.S("i1", .20)) * (1 - smooth(t, show.S("j1", .2), show.S("j1", .6)))
        paw(miso, TOUCH + Vector((.15, -.02, .00 + .015 * math.sin(t * 7))), k)
    else:
        paw(miso, TOUCH, 0)
    away(th["pillow"], *show.loose.values())
    if here:
        visitor(t, G, show, th, otto)
    if t >= G.SLEEP:                                                       # good night
        lamps(show, smooth(t, G.SLEEP + .3, G.SLEEP + 2.2), (.50, .85, .90, 1), .16)
        pip.face(blink=smooth(t, G.SLEEP + .15, G.SLEEP + .55)); pip.turn("body", 0, 6 + 1.0 * math.sin(t * 1.7), 0)


locations.LIGHT["ep20"] = {k: list(v) if k == "home" else dict(v) if k == "sky" else v for k, v in locations.LIGHT["night"].items()}


def lamps(show, k, times, sky):
    """The evening light, changed by part k: key, fill and two rims times these numbers, and the strength of the sky."""
    night, mine = locations.LIGHT["night"], locations.LIGHT["ep20"]
    mine["home"][:] = [(w * (1 + k * (q - 1)), colour) for (w, colour), q in zip(night["home"], times)]
    colour, w = night["sky"]["home"]
    mine["sky"]["home"], show.s.light = (colour, w + k * (sky - w)), "ep20"


def paw(miso, at, k):
    """Miso's right paw (on our left) goes to a point in the room."""
    rest = np.array([(-.090, -.115, .42), (-.086, -.150, .27), (-.082, -.185, .12), (-.082, -.235, .035)])
    q = np.array(miso.arm.matrix_basis.inverted() @ at)
    far = np.array([rest[0], rest[0] * .55 + q * .45 + (0, -.05, -.09), rest[0] * .22 + q * .78 + (0, -.04, -.05), q])
    miso.reach("leg.R", rest * (1 - k) + far * k, under=((0, 1, 0), (0, 1 - k, .9 * k + .01)))


def count(t, G, th, pip):
    """Three feathers, and for each one a sign that rises to its place over Pip's head."""
    tip = pip.tip["L"][-1]
    for i, (start, lean) in enumerate(((G.F1, -42), (G.F2, 2), (G.F3, 46))):
        k = pop(t, start, .34) if G.COUNT <= t < G.ALONE else 0
        f, o = th["feathers"][i], th["signs"][i]
        if k <= 0:
            away(f, o); continue
        q = lean + 2 * math.sin(t * 2 + i)
        stage.hold(f, pip, tip + (.035 * math.sin(math.radians(q)), -.01 * i, -.03), (0, q, 0)); f.scale = (1.25, 1, max(.02, 1.15 * k))
        place = np.array(((-.335, -.06, 1.240), (.02, -.06, 1.400), (.385, -.06, 1.270))[i])
        ring = 9 * math.sin(t * 40) * (i == 0) * max(0, 1 - (t - start) / .5)
        stage.hold(o, pip, (tip + (0, -.05, .12)) * (1 - k) + place * k + (0, 0, .008 * math.sin(t * 2.6 + i * 2)), (0, ring + (-7, 0, 7)[i] + 2 * math.sin(t * 1.9 + i), 0)); o.scale = (max(.02, 1.38 * k),) * 3


def breakfast(t, G, th, pip):
    """The last suspect jumps out of the toaster. It wears Otto's glasses and moustache."""
    slot = Vector((TABLE[0], TABLE[1], TABLE[2] + .06))
    put(th["toaster"], TABLE, (0, 2.5 * math.sin(t * 50) * (G.TOAST < t < G.LEAP), 6))
    for i, f in enumerate(th["faces"]):
        for o in f:
            o.hide_render = i != (t >= G.CHOMP)
    if t >= G.SLEEP:                                                       # the last suspect is a teddy bear now
        for o in (th["toast"], th["fake"]):
            stage.hold(o, pip, (-.085, -.335, .335), (-5, 9, 0))
        return
    if not G.TOAST <= t < G.TIRED:
        return away(th["toast"], th["fake"])
    hand = world(pip, pip.tip["R"][-1] + np.array((.005, -.050, .000)))
    k = min(1, max(0, (t - G.LEAP) / (G.LAND - G.LEAP)))
    eat, near = smooth(t, G.CHOMP - .32, G.CHOMP - .03) , smooth(t, G.PECK - .22, G.PECK) * (1 - smooth(t, G.PECK + .05, G.PECK + .35))
    at = slot.lerp(hand, k).lerp(world(pip, (-.135, -.43, .575)), eat) + Vector((.09 * near, -.05 * near, .62 * 4 * k * (1 - k) * .8 - .07 * near - .11 * smooth(t, G.CHOMP + .10, G.CHOMP + .30)))
    roll = 360 * smooth(t, G.LEAP + .08, G.LAND) + 5 * math.sin(t * 3) * (1 - eat) + 8 * eat
    put(th["toast"], at, (0, roll, 0), 1.12)
    f = max(0, t - G.PECK)
    if f < .9:
        put(th["fake"], at + Vector((-.10 * f, -.08 * min(1, f * 6), .45 * f - 3.4 * f * f)), (0, roll - 240 * f, 0), 1.12)
    else:
        away(th["fake"])


def visitor(t, G, show, th, x):
    """Otto in Pip's own room."""
    a = show.a["otto"]
    if G.PEEK <= t < G.DOOR:                                               # is anybody home behind those eyes?
        k = smooth(t, G.PEEK + .25, G.PEEK + .55) * (1 - smooth(t, G.HAT - 1.0, G.HAT - .7))
        q = np.array([(.12, -.05, .44), (.34, -.20, .40), (.50, -.30, .58), (.54, -.34, .84), (.52 + .09 * math.sin(t * 13), -.36, 1.02)])
        x.reach("arm1", a.get("front", t) * (1 - k) + rig.spline(list(q), 24) * k, under=((0, 0, -1), (0, -1, 0)))
        wardrobe.wear(x, CAP if t > G.HAT else None)
    if G.BOSS <= t < G.COUNT:                                              # from the ceiling, and then a somersault
        inn, flip = pop(t, G.BOSS + .02, .30), smooth(t, G.FLIP, G.FLIP + .30)
        roll = math.radians(180 + 180 * flip)
        mid = Vector((.20, .02, 2.9 - 1.40 * inn - .85 * flip + .28 * math.sin(math.pi * flip)))
        x.arm.rotation_euler = (0, roll + math.radians(4 * math.sin(t * 5) * (1 - flip)), 0)
        x.arm.location = mid - x.arm.rotation_euler.to_matrix() @ Vector((0, 0, .65))
        q = t - G.FLIP - .30
        x.squash(1 - .20 * math.exp(-7 * q) * math.cos(q * 20) if q > 0 else 1.05)
    if G.ALONE <= t < G.WAKE:                                              # nobody stopped time, and still he cannot move
        wardrobe.wear(x, {k: v for k, v in ALL.items() if t < dict(courier=G.CAPS, banker=G.WIG, boss=G.LIP)[k]} or {"boss": ("box",)})
        if t >= G.LIP:
            wardrobe.wear(x, {"boss": ("box",)})
        for name, start, middle, side, turn, low in (("cap", G.CAPS, (0, .06, 1.06), -.56, -150, -1.00), ("wig", G.WIG, (0, .08, .95), .54, 95, -.70), ("lip", G.LIP + .26, None, .05, None, -.57)):
            f = t - start
            if name == "lip":                                              # it hangs on by one end, and falls from there
                if t >= G.LIP:
                    k, hang = min(1, max(0, f) / .30), -75 * pop(t, G.LIP, .25) + 8 * math.sin(min(t, start) * 20)
                    drop(show.loose[name], x, (.12, -.26, .615), (side * k, -.01 - .15 * k, max(low, -5.5 * max(0, f) ** 2)), (0, hang * (1 - k) - 180 * k, 0))
            elif f >= 0:
                k = min(1, f / .48)
                drop(show.loose[name], x, middle, (side * k, -.16 * k, max(low, .9 * f - 5.5 * f * f)), (0, turn * k, 0))
    if t >= G.TIRED:
        p = (x.tip["arm1"][-1] + x.tip["arm6"][-1]) / 2
        stage.hold(th["pillow"], x, (0, p[1] - .030, p[2] - .10), (0, 5 * math.sin(t * 2), 0))
        if t < G.YES:                                                      # eyelids as heavy as doors
            x.face(lids=a.get("mood", t)[0] - 30 - 8 * math.sin(t * 2.6), worry=20, blink=max(0, 1 - abs(t - show.S("l1", 1.0)) / .24, 1 - abs(t - show.E("l1", .12)) / .30))
