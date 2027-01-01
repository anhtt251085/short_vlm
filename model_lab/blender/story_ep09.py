"""Season 1, episode 9, "The Last Ticket on Earth": Otto shows the last ticket like a museum treasure. Behind him a small machine prints more of them.

How the trick comes out: nobody explains it, the heap of identical tickets does. The viewer sees the machine first, Pip later. The machine's
rhythm is the clock of the episode; the music keeps quiet where it prints. Run it with show.py.
"""

import math

import bits
import bpy
import numpy as np
import rig
import wardrobe
from kit import ball, box, cyl, lathe, light, paint, plate, sheet, tube
from mathutils import Matrix, Quaternion, Vector
from stage import DEN, holder, pop
from trio import put as hang
from trio import ring_path

PAUSES = {"a1": 1.45, "b1": .80, "c1": .45, "d1": .90, "e1": .55, "f1": 1.70, "g1": 1.80, "h1": .55, "i1": 3.00}
CUT = {}
OTTO, PIP, MISO = .10, (-.86, -.12, 14), (-1.56, .26, .40, 4)              # where they stand in the "museum"
BOX = Vector((DEN + .58, .42, 1.06))                                       # the machine, on a tall column over Otto's shoulder
LIP = BOX + Vector((0, -.125, .165))                                       # tickets come out here, like a tongue
FLOOR, W, H = .016, .26, .14                                               # top of the floor, and the size of a ticket
YELLOW, RED = "#FFB208", "#C9202C"


def script(S, E):
    c = CUT
    c |= dict(CLOSE=S("a1", -.18), LAST=E("a1", .20), LOOK=S("b1", -.24), PAY=S("c1", -.22), WHAT=S("d1", -.62), NOTHING=S("e1", -.26), BIRD=S("e1") * .48 + E("e1") * .52, NEST=E("e1", .16), EGG=E("e1", 1.02), FLAT=S("f1", -.20), PANIC=E("f1", .32), CAT=S("g1", -.34), REAL=S("h1", -.26), TOP=E("h1", .72))
    c |= dict(BIG=c["TOP"] + 1.15, CATCH=c["TOP"] + 1.72, PROUD=S("i1", -.18), HURT=S("i1") * .40 + E("i1") * .60, ALONE=E("i1", .16))
    G, END = type("G", (), c), E("i1", 2.3)
    every = lambda a, b, n: [a + i * (b - a) / n for i in range(n)]        # noqa: E731
    slow, busy, mad = [.14, 1.02, G.LAST, *every(G.PAY + .30, G.NOTHING, 8)], [*every(G.NOTHING + .15, G.BIRD, 2), G.EGG], every(G.PANIC + .12, G.TOP + .55, max(8, int((G.TOP - G.PANIC) / .24)))
    c["PRINTS"] = slow + busy + mad
    # how high the tickets lie in each view, from its start to its end: by the machine, round Otto, everywhere
    c["HEAP"] = [(0, (0, 0, 0), (0, 0, 0)), (G.PAY, (.13, 0, 0), (.22, .015, 0)), (G.WHAT, (.24, .05, .004), (.28, .06, .006)), (G.NOTHING, (.34, .11, .01), (.36, .12, .01)), (G.BIRD, (.42, .15, .015), (.44, .16, .02)), (G.FLAT, (.46, .18, .035), (.46, .18, .045)),
                 (G.PANIC, (.54, .25, .06), (.62, .31, .07)), (G.CAT, (.62, .34, .28), (.62, .34, .30)), (G.REAL, (.62, .34, .29), (.62, .34, .32)), (G.TOP, (.62, .24, .08), (.66, .27, .09)), (G.BIG, (.66, .27, .09), (.66, .27, .09)), (END + 1, (.66, .27, .09), (.66, .27, .09))]
    out = dict(
        end=END, wear="curator", cast={"den": ("pip", "otto", "miso")},
        shots=[
            (0, ("den", (.10, -3.42, 1.00), (.10, -3.28, 1.00), (.10, 0, .80), (.10, 0, .81), 46, 4.5)),             # the treasure, and over his shoulder another one
            (G.CLOSE, ("den", (-.09, -2.18, 1.00), (.17, -3.00, 1.02), (-.09, 0, .87), (.18, 0, .85), 50, 3.4)),     # the last one... until the camera finds the machine
            (G.LOOK, ("den", (-.62, -2.30, .84), (-.62, -2.08, .86), (-.68, 0, .82), (-.67, 0, .83), 50, 2.8)),
            (G.PAY, ("den", (.28, -3.00, .92), (.28, -2.70, .94), (.28, 0, .86), (.28, 0, .87), 50, 4.0)),           # louder than a printer
            (G.WHAT, ("den", (-.66, -2.78, .80), (-.64, -2.55, .82), (-.66, 0, .82), (-.64, 0, .83), 50, 3.0)),
            (G.NOTHING, ("den", (.56, -2.85, 1.42), (.56, -2.65, 1.42), (.56, 0, .90), (.56, 0, .91), 50, 4.5)),       # nothing to see
            (G.BIRD, ("den", (.31, -3.10, 1.00), (.33, -2.95, 1.02), (.32, 0, .92), (.33, 0, .93), 50, 4.0)),        # a bird. The glue is still wet
            (G.NEST, ("den", (.50, -2.05, 1.30), (.56, -1.72, 1.32), (.55, .3, 1.22), (.57, .3, 1.24), 50, 3.0)),
            (G.FLAT, ("den", (-1.06, -3.20, .94), (-1.06, -3.04, .94), (-1.08, 0, .80), (-1.08, 0, .81), 50, 3.6)),
            (G.PANIC, ("den", (.24, -3.10, 1.16), (.24, -2.82, 1.14), (.26, 0, .86), (.26, 0, .87), 50, 4.0)),
            (G.CAT, ("den", (-1.54, -1.80, 1.14), (-1.55, -1.60, 1.14), (-1.57, .2, 1.07), (-1.57, .2, 1.07), 50, 2.8)),
            (G.REAL, ("den", (-.74, -2.72, .96), (-.78, -2.52, .96), (-.74, 0, .84), (-.78, 0, .85), 50, 3.0)),
            (G.TOP, ("den", (.04, -3.80, 1.26), (.02, -3.50, 1.20), (.04, 0, .78), (.02, 0, .78), 48, 4.5)),         # something big is stuck in the bird
            (G.PROUD, ("den", (-.10, -2.96, 1.08), (-.11, -2.76, 1.06), (-.15, 0, .84), (-.15, 0, .84), 50, 3.6)),   # this one is for him
            (G.ALONE, ("den", (.04, -3.95, 1.46), (.05, -4.25, 1.52), (.04, 0, .80), (.05, 0, .80), 50, 5.0)),       # and he is not
        ],
        otto=[
            (0, dict(at=(OTTO, 0, 0), mood="sweet", to=(-14, -14, 4), front="chin", side="give", phone=0, tilt=-5, nod=2)), (.24, dict(mood="think", to=(6, 20, 8))), (.72, dict(mood="sweet", to=(-10, -14, 4), tilt=4, nod=5)),
            (G.CLOSE, dict(mood="sweet", to=(-16, -16, 4), tilt=-6, nod=4)), (S("a1", .5), dict(tilt=5, nod=0)), (S("a1", 1.3), dict(tilt=-7, to=(-6, -8, 2), nod=6)), (G.LAST - .05, dict(mood="think", to=(4, 22, 6), nod=0, tilt=0)), (G.LAST + .28, dict(mood="sweet", to="us")),
            (G.PAY, dict(mood="bossy", to=(-14, -12, 0), front="up", back=1, nod=-5, tilt=5, hop=True)), (S("c1", .7), dict(front="point", tilt=-7, nod=5)), (S("c1", 1.5), dict(mood="panic", front="up", tilt=7, nod=-4, hop=True, shake=.8)), (E("c1"), dict(mood="sweet", to="us", front="chin", tilt=-4, nod=3, back=0)),
            (G.NOTHING, dict(at=(.42, -.20, 0), small=.6, mood="panic", to=(-12, -14, 2), front="up", back=1, tilt=-4)), (G.NOTHING + .02, dict(at=(.56, -.22, 0), shake=.6)), (S("e1", .1), dict(hop=True, nod=-6, tilt=4)),
            (G.BIRD, dict(at=(.07, 0, 0), small=0, mood="sweet", to="us", front="up", back=0, tilt=-10, nod=3)), (E("e1"), dict(tilt=-6, nod=6)), (G.NEST, dict(at=(-.55, 0, 0), front="floor")), (G.FLAT, dict(at=(.30, 0, 0))),
            (G.PANIC, dict(at=(OTTO, 0, 0), mood="sweet", to=(-10, -8, 0), tilt=3, nod=3)), (G.PANIC + .38, dict(mood="shock", to=(8, 18, 6), nod=-4, hop=True)), (G.PANIC + .85, dict(mood="panic", to=(-14, -14, 0), tilt=-5, shake=.5)),
            (G.REAL, dict(at=(.50, 0, 0))), (G.TOP, dict(at=(OTTO, 0, 0), mood="sulk", to="us", front="floor", tilt=-4, nod=5)), (G.TOP + .75, dict(mood="think", to=(14, 20, 10), nod=-2, tilt=3)), (G.BIG, dict(mood="shock", to=(8, 10, 14), nod=-6)), (G.BIG + .30, dict(to=(-10, -14, 12), tilt=-5)), (G.CATCH, dict(mood="greedy", to=(-14, -16, 4), nod=3)),
            (S("i1", -.18), dict(mood="proud", to="us", nod=-5, tilt=5)), (S("i1", .45), dict(tilt=-3)), (G.HURT - .15, dict(mood="shock", to=(-16, -18, 4), tilt=-5, nod=2)), (G.HURT + .20, dict(mood="sad", nod=6)), (G.ALONE, dict(mood="sad", to="us", tilt=4, nod=2)), (E("i1", 1.28), dict(mood="sulk", to=(0, 0, 14), nod=4, tilt=-3, speed=1.6)), (E("i1", 1.62), dict(mood="sad", nod=1, tilt=4)),
        ],
        pip=[
            (0, dict(at=(-1.4, -.3, 14), R="down", L="chest", phone=0, mood="joy", to="right")), (G.LOOK, dict(at=PIP, mood="joy", to=(20, 16, 6), L="out", R="chest", nod=-2, tilt=-5)), (S("b1"), dict(tilt=6, nod=5, hop=True)), (S("b1", .8), dict(tilt=-5, nod=0)), (E("b1"), dict(tilt=4, to=(22, 18, 2), R="beak", L="chest")),
            (G.WHAT, dict(at=(-.80, -.12, 14), mood="happy", to=(22, 17, 2), L="chest", R="down", tilt=3)), (G.WHAT + .34, dict(mood="unsure", to=(0, 0, 16), nod=5, tilt=-4)), (S("d1", -.05), dict(mood="calm", to=(24, 20, 8), L="up", nod=-3, tilt=5)), (S("d1", .9), dict(tilt=-4, nod=3)), (E("d1"), dict(mood="unsure", to="us", tilt=7)),
            (G.FLAT, dict(at=PIP, mood="doubt", to=(22, 20, 6), L="hip", R="down", tilt=0, nod=0)), (S("f1", .25), dict(mood="sly", to="us", tilt=5, nod=3)), (S("f1", .9), dict(tilt=-4)), (E("f1"), dict(mood="doubt", nod=6, tilt=0)),
            (G.REAL, dict(at=(-.60, -.14, 8), mood="calm", to="screen", R="high", screen=1, phone=1, L="chest", nod=3, tilt=-5)), (S("h1", .25), dict(mood="happy", to="us", tilt=5, L="hip", nod=0)), (S("h1", 1.2), dict(tilt=-4, nod=5)), (E("h1", -.05), dict(mood="sly", nod=0)), (E("h1", -.02), dict(at=(-1.85, -.34, -30), to="left", speed=.6)),
        ],
        miso=[
            (0, dict(at=(-2.3, .26, .40, 4), mood="bored", to=(24, 14, -4))), (G.FLAT, dict(at=MISO, mood="bored", to=(20, 16, 4), tilt=3)), (S("f1", .7), dict(mood="dry", to=(30, 14, -2), tilt=-3)),
            (G.CAT, dict(mood="bored", to=(26, 16, -4), tilt=-4, nod=3)), (S("g1", -.06), dict(mood="dry", to="us", tilt=4, nod=0)), (S("g1", 1.0), dict(tilt=-4, nod=3)), (E("g1"), dict(mood="bored", tilt=0, nod=5)), (G.REAL, dict(at=(-2.3, .26, .40, 4), mood="calm", to="us")),
        ],
        tips=[(S("g1", .1), E("g1", .22), "Clue: “last one” + “pay now”"), (E("i1", .55), END, "In a hurry? Ask the real box office.")],
        cues=[(0, "print"), (.66, "print"), (G.LAST - .36, "print"), (G.LOOK, "cut"), (G.PAY, "cut"), (G.WHAT + .30, "pop"), (G.NOTHING, "shock"), (G.BIRD, "boing"), (G.EGG - .36, "print"), (G.EGG, "pop"), (G.PANIC + .38, "boing"), (S("g1", .75), "pop"), (G.REAL + .2, "pop"), (G.BIG - .55, "buzz"), (G.BIG, "boing"), (G.CATCH, "coin"), (G.HURT, "sad"), (G.PROUD, "cut"), (E("i1", 1.24), "pop"), (E("i1", .50), "big")],
        moods=[(0, 1), (G.LOOK, 2), (G.PAY, 0), (G.WHAT, 1), (G.PANIC, 0), (G.CAT, 1), (G.REAL, 2), (G.TOP, 0), (G.CATCH, 1)],
        silent=[(0, G.LOOK), (G.BIRD, S("g1", -.1)), (G.TOP, G.CATCH), (G.HURT, E("i1", .50))],
    )
    talk = lambda p: any(S(f"{k}1") - .35 < p < E(f"{k}1") + .05 for k in "abcdefghi")                       # noqa: E731
    out["cues"] += [(p, "pop") for p in slow[:3]] + [(p - .30, "print", .28 if talk(p - .30) else 1) for p in slow[3:] + mad[::3]]   # its rhythm, faster and faster, but never over a word
    return out


# ------------------------------------------------------------------ costume and things

def curator(root, body):
    """White collar and a big bow tie. The monocle is a loose thing, because it will fall."""
    wardrobe.collar(root, "#F7FAFC", .032)
    y = ring_path(wardrobe.HEAD, (0, .16), .515)[67][1] - .050
    for s in (-1, 1):
        hang(plate([(0, .020), (s * .125, .070), (s * .145, .0), (s * .125, -.070), (0, -.020)], .034, "#1FA59A", "fabric", (0, y, .475), (8, 0, 0), r=.010), root, "body")
    hang(ball((0, y - .022, .475), (.034, .026, .036), "#15756E", "fabric"), root, "body")


wardrobe.COSTUME["curator"] = curator


def star(r, n=5, turn=90):
    return [(q * math.cos(a), q * math.sin(a)) for i in range(2 * n) for q, a in [(r if i % 2 == 0 else r * .45, math.radians(turn + 180 / n * i))]]


def ticket(w=W, h=H):
    """One ticket as a single mesh, so that hundreds of copies cost nothing. Both sides look the same; no code on it."""
    k, edge = h / .14, []
    for sx, sz, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):     # rounded corners, and a bite in each short side
        edge += [(sx * (w / 2 - .012 * k) + .012 * k * math.cos(a), sz * (h / 2 - .012 * k) + .012 * k * math.sin(a)) for a in np.radians(np.linspace(a0, a0 + 90, 4))]
        if sz * sx < 0 and sx > 0 or sx < 0 and sz > 0:
            edge += [(sx * w / 2 - .020 * k * math.cos(a) * sx, sx * .020 * k * math.sin(a)) for a in np.radians(np.linspace(-90, 90, 7))]
    v, f, m = [], [], []

    def flat(pts, y, mat):
        for s in (-1, 1):
            i = len(v)
            v.extend((x, s * y, z) for x, z in pts)
            f.append(tuple(range(i, i + len(pts)))[::-s]); m.append(mat)
    flat(edge, .003 * k, 0)
    n = len(edge)
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; m += [0] * n
    flat([(x - .035 * k, z) for x, z in star(.046 * k)], .0042 * k, 1)
    square = lambda x, z, a, b: [(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)]  # noqa: E731
    for i in range(5):
        flat(square(w * .27, (-2 + i) * .026 * k, .0032 * k, .0075 * k), .0042 * k, 1)
    for s in (-1, 1):
        flat(square(-.035 * k, s * h * .42, w * .25, .0035 * k), .0042 * k, 1)
    me = bpy.data.meshes.new("ticket")
    me.from_pydata(v, [], f)
    me.materials.append(paint(YELLOW, "matt")); me.materials.append(paint(RED, "matt"))
    me.polygons.foreach_set("material_index", m)
    return me


def copy(me):
    o = bpy.data.objects.new("ticket", me)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_mode, o.location = "QUATERNION", (0, 0, -9)
    return o


def refused():
    """The ticket that is for Otto: no octopus, please."""
    k = 2.05
    o = bpy.data.objects.new("ticket", ticket(W * k, H * k))
    bpy.context.scene.collection.objects.link(o)
    y, purple = -.012, "#7A3FC4"
    parts = [o, cyl((0, y, 0), .128, .008, "#FFFFFF", "soft", rot=(90, 0, 0), bevel=.001), ball((0, y - .008, .030), (.060, .008, .062), purple)]
    parts += [tube([(s * q * .020, y - .008, -.010), (s * q * .030, y - .008, -.046), (s * q * .041, y - .008, -.062 + .006 * q)], .0115, purple) for s in (-1, 1) for q in (1, 2)]
    for s in (-1, 1):
        parts += [ball((s * .023, y - .016, .026), (.0165, .004, .019), "#FFFFFF", "soft"), ball((s * .023, y - .020, .024), (.0075, .003, .010), "#1B1B22")]
    parts += [tube([(.122 * math.cos(a), y - .016, .122 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .013, "#E0202C", "shiny", closed=True), tube([(-.086, y - .024, .086), (.086, y - .024, -.086)], .012, "#E0202C", "shiny")]
    return holder("refused", parts)


def printer():
    """A small printer with two dials for eyes; the tickets hang out below them like a tongue. With everything that makes it a bird."""
    teal, dark, cream = "#17B3A6", "#0E6F6A", "#FFF3D6"
    parts = [box((0, .03, .085), (.34, .24, .17), dark, "shiny", r=.02), box((0, 0, .265), (.44, .32, .215), teal, "shiny", r=.045), box((0, -.162, .265), (.37, .012, .150), cream, "matt", r=.005), box((0, -.13, .162), (.30, .06, .014), "#12141F", "shiny", r=.004),
             *[box((s * .165, .02, .410), (.022, .09, .10), dark, "shiny", r=.008) for s in (-1, 1)]]
    eyes = []
    for s in (-1, 1):
        parts += [cyl((s * .092, -.172, .275), .066, .022, dark, "shiny", rot=(90, 0, 0)), cyl((s * .092, -.184, .275), .056, .010, "#FFFFFF", "soft", rot=(90, 0, 0), bevel=.002)]
        p = holder("needle", [cyl((0, -.008, .016), .024, .010, "#1B1B22", "shiny", rot=(90, 0, 0), bevel=.002), ball((.008, -.014, .025), (.007, .003, .007), "#FFFFFF", "glow")])
        p.location = (s * .092, -.184, .275); eyes.append(p)
    roll = holder("roll", [cyl((0, 0, 0), .072, .29, YELLOW, "matt", rot=(0, 90, 0)), cyl((0, 0, 0), .026, .31, "#FFFFFF", rot=(0, 90, 0)), *[box((.0, .071 * math.cos(a), .071 * math.sin(a)), (.28, .008, .008), RED, r=0) for a in (0, 2.1, 4.2)]])
    roll.location = (0, .02, .435)
    crank = holder("crank", [cyl((.03, 0, 0), .014, .07, "#C99A3B", "brass", rot=(0, 90, 0)), box((.065, 0, .035), (.016, .024, .085), "#C99A3B", "brass", r=.006), ball((.085, 0, .075), .024, RED, "shiny")])
    crank.location = (.215, 0, .26)
    feather = [(-.014, 0), (-.030, .05), (-.026, .10), (0, .145), (.026, .10), (.030, .05), (.014, 0)]
    wings = []
    for s in (-1, 1):                                                      # three feathers and a strip of tape on each side
        w = holder("wing", [plate([(x * 1.35, z * (1.6 - .18 * i)) for x, z in feather], .008, ("#FFFFFF", "#F2F5FF", "#FFFFFF")[i], "soft", (0, -.012 * i, 0), (0, s * (62 + 27 * i), 0), r=.003) for i in range(3)] + [box((s * .012, -.045, -.005), (.10, .006, .035), "#D8D2C0", r=.001, rot=(0, 20 * s, 0))])
        w.location = (s * .205, -.145, .30); wings.append(w)
    crest = holder("crest", [plate([(x * 1.2, z * 1.25) for x, z in feather], .010, c, "matt", (0, -.004 * i, 0), (0, a, 0), r=.003) for i, (a, c) in enumerate(((-34, "#FF7FA8"), (34, "#FF7FA8"), (0, "#FFFFFF")))] + [box((0, -.018, .0), (.11, .006, .035), "#D8D2C0", r=.001, rot=(0, -8, 0))])
    crest.location = (0, -.150, .365)

    def mandible(w, h, long, drop):
        me = bpy.data.meshes.new("beak")
        me.from_pydata([(-w, 0, 0), (w, 0, 0), (0, 0, h), (0, -long, drop)], [], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)])
        o = bpy.data.objects.new("beak", me); bpy.context.scene.collection.objects.link(o)
        me.materials.append(paint("#FF7A00", "shiny")); o.modifiers.new("b", "BEVEL").width = .006
        return o
    beak = holder("beak", [mandible(.115, .112, .22, -.015), mandible(.090, -.055, .15, -.035)])
    beak.location = (0, -.168, .195)
    e = holder("printer", parts + eyes + [roll, crank, *wings, crest, beak])
    return e, dict(eyes=eyes, roll=roll, crank=crank, wings=wings, crest=crest, beak=beak)


def treasure(me):
    """A ticket under a glass bell on a velvet pillow."""
    u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 25))
    up = .052 * ((1 - u ** 4) * (1 - v ** 4)) ** .5
    x, y = .185 * u * (1 - .13 * (1 - v * v)), .165 * v * (1 - .13 * (1 - u * u))
    half = [sheet(lambda a, b, s=s: (x, y, s * up), 25, 25, "#2A57D6", "velvet", thick=0) for s in (1, -1)]
    edge = [(.185 * a, .165 * b) for a, b in [*[(q, -1) for q in np.linspace(-1, 1, 12)], *[(1, q) for q in np.linspace(-1, 1, 12)[1:]], *[(q, 1) for q in np.linspace(1, -1, 12)[1:]], *[(-1, q) for q in np.linspace(1, -1, 12)[1:-1]]]]
    cord = tube([(a * (1 - .13 * (1 - (b / .165) ** 2)), b * (1 - .13 * (1 - (a / .185) ** 2)), 0) for a, b in edge], .008, "#FFC533", "fabric", closed=True)
    tassel = [lathe((sx * .192, sy * .172, -.060), [(.019, 0), (.015, .035), (.008, .050), (.011, .060), (.004, .070)], "#FFC533", "fabric", n=14) for sx in (-1, 1) for sy in (-1, 1)]
    one = bpy.data.objects.new("ticket", me); bpy.context.scene.collection.objects.link(one)
    one.location, one.rotation_euler, one.scale = (0, 0, .135), (math.radians(-8), 0, 0), (.92,) * 3
    bell = [lathe((0, 0, .046), [(.140, 0), (.140, .10), (.128, .145), (.095, .185), (.050, .205), (.01, .210)], "#DDF3FF", "glass", n=48), tube([(.142 * math.cos(a), .142 * math.sin(a), .050) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .010, "#E9B23E", "metal", closed=True), ball((0, 0, .272), .018, "#E9B23E", "metal")]
    clear = paint("#DDF3FF", "glass").copy(); clear.name = "bell"; bell[0].data.materials[0] = clear
    next(q for q in clear.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .07
    bell += [tube([(r_ * math.sin(math.radians(a)), -r_ * math.cos(math.radians(a)), z) for r_, z in ((.141, .075), (.141, .13), (.132, .185), (.112, .215))], .0045, "#FFFFFF", "glow", taper=(.3, 1, 1, .3)) for a in (-52, 47)]
    return holder("treasure", [*half, cord, *tassel, one, *bell])


def office():
    """What the app of the real box office shows: a little booth with a green tick."""
    e = [box((0, 0, 0), (.36, .022, .30), "#173B6B", "shiny", r=.032), box((0, -.010, 0), (.338, .008, .278), "#FFFFFF", "soft", r=.026), box((-.03, -.018, -.045), (.20, .006, .13), "#F4C26B", r=.004), box((-.03, -.022, -.030), (.11, .006, .07), "#2A3550", r=.004)]
    e += [box((-.130 + i * .040, -.024, .048), (.040, .010, .060), (RED, "#F4F7FB")[i % 2], r=.006) for i in range(6)]
    return holder("office", e + [cyl((.105, -.022, -.070), .052, .010, "#23B26D", "lit", rot=(90, 0, 0)), tube([(.080, -.032, -.070), (.098, -.032, -.090), (.130, -.032, -.050)], .009, "#FFFFFF", "glow", smooth=False)])


SPREAD = dict(x=(-2.0, 1.55), y=(-1.95, .54))
GRID = (100, 70)


def things():
    def den():
        me, r = ticket(), np.random.default_rng(9)
        # the museum: a velvet curtain in front of the old office, a dark floor, two columns
        sheet(lambda u, v: (DEN - 2.7 + 5.2 * u, .63 + (.032 + .012 * np.sin(u * 31)) * np.sin(u * 2 * math.pi * 27 + .8 * np.sin(u * 19)), 2.95 * v), 620, 3, "#A81E33", "velvet", thick=0)
        box((DEN - .3, -.8, FLOOR - .012), (6.4, 3.2, .024), "#2C4A55", "marble", r=0)
        for o in bpy.data.objects:                                         # the two lights from behind stand where the curtain hangs now
            if o.type == "LIGHT" and 1.3 < abs(o.location.x - DEN) < 1.5 and .4 < o.location.y < .6:
                o.location.y, o.data.energy = -.05, o.data.energy * .7
        for x, y, h, q in ((BOX.x, BOX.y, BOX.z, .20), (DEN + MISO[0], MISO[1], MISO[2], .27)):
            lathe((x, y, 0), [(q * 1.15, 0), (q * 1.15, .05), (q, .07), (q * .88, .10), (q * .84, h - .10), (q, h - .065), (q * 1.12, h - .05), (q * 1.12, h)], "#F1E8DA", "matt", n=48)
        light((DEN - .55, -1.25, 2.1), 13, "#FFE3AE", .18, aim=(DEN - .36, -.2, .95)); light((DEN + 1.1, -1.5, 2.0), 15, "#FFF0D8", .30, aim=(BOX.x, BOX.y, 1.0)); light((DEN - 2.3, -1.6, 1.7), 16, "#FFE6C8", .7, aim=(DEN - 1.4, .2, .8))
        # the heap: hundreds of copies on a yellow hill
        n = 980
        place = [(r.uniform(*SPREAD["x"]), r.uniform(*SPREAD["y"]), r.uniform(), r.uniform(28, 74), r.uniform(-180, 180), r.normal(0, 26), r.uniform(.016, .050)) for _ in range(n)]
        hill = sheet(lambda u, v: (u, v, 0 * u), *GRID, "#B8760A", "matt", thick=0)
        e, parts = printer()
        ring = holder("ring", [tube([(.106 * math.cos(a), 0, .108 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .0105, "#FFC94A", "metal", closed=True)])
        return dict(heap=[copy(me) for _ in range(n)], place=place, fly=[copy(me) for _ in range(len(CUT["PRINTS"]) + 5)], hill=hill, printer=e, pr=parts, treasure=treasure(me), refused=refused(), ring=ring, chain=bits.Cable(.0048, "#FFC94A"), office=office())
    return {"den": den}


# ------------------------------------------------------------------ the heap

def level(t):
    rows = CUT["HEAP"]
    i = max(j for j, q in enumerate(rows) if q[0] <= t + 1e-6)
    a, b = rows[i], rows[min(i + 1, len(rows) - 1)]
    k = min(1, (t - a[0]) / max(b[0] - a[0], 1e-6))
    return np.array(a[1]) * (1 - k) + np.array(a[2]) * k


def high(x, y, lv):
    """How high the tickets lie at this place."""
    x = x - DEN
    return lv[0] * np.exp(-(((x - .64) / .22) ** 2 + ((y - .14) / .32) ** 2) / 2) + lv[1] * np.exp(-(((x - OTTO) / .62) ** 2 + ((y + .02) / .48) ** 2) / 2) + lv[2] * (1 + .25 * np.sin(x * 7 + 1) * np.sin(y * 9))


def way(yaw, tilt, spin):
    return Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(tilt), 3, "X") @ Matrix.Rotation(math.radians(spin), 3, "Y")


def heap(t, th, people):
    lv = level(t)
    x, y = np.meshgrid(DEN + np.linspace(*SPREAD["x"], GRID[0]), np.linspace(*SPREAD["y"], GRID[1]))
    z = FLOOR + high(x, y, lv) - .030
    th["hill"].data.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel()); th["hill"].data.update()
    bodies = (*[(a.x - DEN, a.y, .20) for a in people], (MISO[0], MISO[1], .25), (BOX.x - DEN, BOX.y, .20))
    for o, (x, y, rank, tilt, spin, yaw, up) in zip(th["heap"], th["place"]):
        h = float(high(x + DEN, y, lv))
        if h < .004 or rank > h / .075 + .01 or any(math.hypot(x - a, y - b) < c for a, b, c in bodies):
            o.location = (0, 0, -9); continue
        k = min(1, h / .16)                                                # on the floor they lie flat, on the heap they look at us
        o.location = (x + DEN, y, FLOOR + .008 + h + up * k - .002 * rank)
        o.rotation_quaternion = way(yaw * 1.2, -88 + tilt * k, spin).to_quaternion()


def fall(o, t, start, T, long, first, end, tumble=1, sway=.06, hop=.05):
    """One ticket on its way down: from (place, turn) to (place, quaternion), fluttering."""
    s = min(1, max(0, (t - T) / long))
    at, q = end
    p = Vector(start).lerp(at, s ** .85)
    p.z = start[2] + (at[2] - start[2]) * s ** 1.7 + hop * math.sin(math.pi * s)
    p.x += sway * math.sin(s * 8 + first) * math.sin(math.pi * s)
    turn = Quaternion().slerp(q, s * s * (3 - 2 * s)) @ Quaternion((1, 0, 0), -2 * math.pi * tumble * s * (1 if s < 1 else 0)) @ Quaternion((0, 0, 1), .7 * math.sin(s * 7 + first) * math.sin(math.pi * s))
    o.location, o.rotation_quaternion = p, turn


def act(t, c, show):
    G, th, x, pip, miso = type("G", (), CUT), show.th, show.x["otto"], show.x["pip"], show.x["miso"]
    S, E = show.S, show.E
    lv = level(t)
    heap(t, th, [x.arm.location, pip.arm.location])
    # ---------------------------------------- the machine: it bends its knees, sticks out a ticket in three steps, and drops it
    gaps = np.diff([-9, *G.PRINTS])
    push = 0.0
    for i, (T, gap) in enumerate(zip(G.PRINTS, gaps)):
        o, lead, r = th["fly"][i], min(.36, gap * .92), np.random.default_rng(100 + i)
        if t < T - lead:
            o.location = (0, 0, -9); continue
        if t < T:
            k = (t - T + lead) / lead * 3
            k = (int(k) + min(1, (k % 1) / .45)) / 3
            o.location, o.rotation_quaternion = LIP + Vector((0, 0, H * (.56 - 1.02 * k))), (1, 0, 0, 0)
            push = max(push, math.sin(math.pi * min(1, ((t - T + lead) / lead * 3 % 1) / .8)))
            continue
        spot = Vector((DEN + r.uniform(.34, 1.02), r.uniform(-.62, -.08), 0))
        spot.z = FLOOR + .012 + .0004 * i + float(high(spot.x, spot.y, lv))
        if min(math.hypot(spot.x - a.x, spot.y - a.y) for a in (x.arm.location, pip.arm.location)) < .30 and t > T + .3:
            o.location = (0, 0, -9); continue                              # nobody has a ticket sticking in the belly
        k = min(1, (spot.z - FLOOR) / .16)
        fall(o, t, tuple(LIP + Vector((0, 0, -H * .46))), T, .62, i * 2.1, (spot, way(r.normal(0, 25), -88 + 45 * k, r.uniform(-180, 180)).to_quaternion()), tumble=i % 2)
    last = [T for T in G.PRINTS if T <= t]
    kick = math.exp(-9 * (t - last[-1])) * math.cos(26 * (t - last[-1])) if last else 0
    full = min(1, max(0, (t - G.BIG + .62) / .55)) * (t < G.BIG)           # something big is stuck in it
    if t >= G.BIG:
        kick += 1.6 * math.exp(-6 * (t - G.BIG)) * math.cos(20 * (t - G.BIG))
    m, pr = th["printer"], th["pr"]
    bits.put(m, BOX + Vector((.010 * math.sin(t * 52) * full, 0, 0)), (0, 2.5 * kick + 2.5 * math.sin(t * 44) * full, 0))
    m.scale = (1 + .03 * push - .03 * kick + .09 * full, 1, 1 - .05 * push + .05 * kick + .05 * full)
    turned = sum(min(1, max(0, (t - T + .36) / .36)) for T in G.PRINTS)
    pr["roll"].rotation_euler.x = -1.1 * turned; pr["crank"].rotation_euler.x = 2.1 * turned
    bird = t >= G.BIRD
    for s, e in zip((-1, 1), pr["eyes"]):
        e.rotation_euler = (0, math.radians(-20 * push * s + 70 * math.sin(t * 30) * full + (8 * math.sin(t * 1.3))), 0)
    for q in (*pr["wings"], pr["crest"], pr["beak"]):
        for o in q.children:
            o.hide_render = not bird
    flap = push + .8 * max(0, kick) + full * abs(math.sin(t * 26))
    for s, w in zip((-1, 1), pr["wings"]):
        w.rotation_euler = (0, math.radians(-s * (34 * flap + 6 * math.sin(t * 2.1))), 0)
    pr["crest"].rotation_euler = (math.radians(10 * kick), math.radians(5 * math.sin(t * 2.7) + 9 * kick), 0)
    up_, low = pr["beak"].children
    gape = max(push * .6, .9 * max(0, 1 - abs(t - G.EGG + .1) / .3), full * .4, .9 * math.exp(-3 * (t - G.BIG)) if t >= G.BIG else 0)
    up_.rotation_euler.x, low.rotation_euler.x = math.radians(-16 * gape), math.radians(50 * gape)
    # ---------------------------------------- tickets with an address: one passes behind Pip, one finds a penguin, one a cat, and one an octopus
    a, b, e, cat, d = th["fly"][-5:]

    def crown(actor, bone, at, rot):                                       # where it lies on a head (the ring only measures, it gets its own place below)
        bits.on(actor, bone, at, rot, th["ring"])
        return th["ring"].location.copy(), th["ring"].rotation_quaternion.copy()
    brow = (x, "head", (.035, -.250, .955), (-9, 12, 0))
    for o, on, start, T, long, hop, (actor, bone, at, rot) in (
            (b, t < G.TOP, (DEN - .25, -.10, 1.75), G.WHAT - .25, .62, .05, (pip, "head", (-.01, -.155, 1.130), (-60, 0, 14))),
            (e, t < G.PANIC + .4, tuple(LIP + Vector((0, 0, -H * .46))), G.NOTHING + .22, .34, .22, brow),
            (cat, t < G.TOP, (DEN - 1.15, .05, 1.85), S("g1", .10), .70, .05, (miso, "head", (.0, -.195, 1.085), (-56, 0, -12))),
            (d, True, (DEN + .45, -.05, 1.85), E("i1", .50), .78, .05, (x, "bulb", (.03, -.115, 1.175), (-46, 0, 8)))):
        fall(o, t, start, T, long, 1.5, crown(actor, bone, at, rot), 1, .06, hop) if on and t > T else bits.away(o)
    fall(a, t, (DEN - .30, .36, 1.62), S("b1", -.10), 1.7, 1.0, (Vector((DEN - 1.16, .22, FLOOR + .01)), way(20, -88, 30).to_quaternion()), 1, .16) if S("b1", -.1) < t < G.PAY else bits.away(a)
    if G.PANIC + .4 <= t < G.CAT:                                          # the one on his forehead drops with the monocle
        x0, y0 = DEN + OTTO + .17, -.50
        fall(e, t, tuple(crown(*brow)[0] + Vector((0, -.03, 0))), G.PANIC + .4, .42, 1, (Vector((x0, y0, FLOOR + .05 + float(high(x0, y0, lv)))), way(8, -42, 20).to_quaternion()), 1, .03, .03)
    # ---------------------------------------- the treasure, carried by the tentacle on our left
    final = t >= G.TOP
    thrust = pop(t, S("c1"), .25) * (1 - pop(t, E("c1"), .3)) * (.5 + .5 * abs(math.sin((t - S("c1")) * 5)))
    hand = np.array((-.47 - .07 * thrust, -.17 - .05 * thrust, .94 + .012 * math.sin(t * 2.1)))
    if final:                                                              # now the same tentacle takes the one that is for him
        k = pop(t, G.BIG + .15, .45)
        hand = np.array((-.50, -.30, .30)) * (1 - k) + np.array((-.45, -.30, .97 + .01 * math.sin(t * 2))) * k - np.array((.02, 0, .08 * pop(t, G.HURT + .2, .7)))
    path = [(-.12, -.05, .44), (-.34, -.16, .34), (-.56, hand[1] - .02, hand[2] - .30), (hand[0] - .10, hand[1], hand[2] - .11), (hand[0] - .02, hand[1], hand[2] - .018), (hand[0] + .08, hand[1], hand[2] - .012)]
    x.reach("arm6", rig.spline([np.array(q, float) for q in path], 24), under=((0, 0, -1), (0, 0, 1)))
    world = lambda p: x.arm.matrix_basis @ Vector(p)  # noqa: E731
    if final:
        at = Vector((DEN - .44, -.56, 0)); at.z = FLOOR + .06 + float(high(at.x, at.y, lv))
        bits.put(th["treasure"], at, (10, -14, 16), .9)
    else:
        bits.put(th["treasure"], world(hand) + Vector((0, 0, .050)), (0, 3 * math.sin(t * 2.3) + 7 * thrust, 8), .95)
    # ---------------------------------------- the one for Otto
    big = th["refused"]
    if t < G.BIG - .55:
        bits.away(big)
    elif t < G.BIG:
        bits.put(big, LIP + Vector((0, .03, .07 - .05 * full)), (0, 90, 0), .55)
    else:
        k = min(1, (t - G.BIG) / (G.CATCH - G.BIG)); e = k * k * (3 - 2 * k)
        goal = world(hand) + Vector((-.01, -.045, .135))
        p = LIP.lerp(goal, e) + Vector((0, -.10 * math.sin(math.pi * k), .55 * math.sin(math.pi * k)))
        bits.put(big, p, (0, 90 + (270 - 4 * (1 if k >= 1 else 0)) * e + 3 * math.sin(t * 2.4) * (k >= 1), 360 * e), .55 + .45 * min(1, k * 2))
    # ---------------------------------------- the monocle, until the bird is found out
    eye = bits.on(x, "head", (-.150, -.285, .704))
    drop = min(1, max(0, (t - G.PANIC - .42) / .30))
    low_ = bits.on(x, "head", (-.16, -.33, .44))
    at = eye.lerp(low_, drop * drop)
    if final:
        bits.away(th["ring"]); th["chain"].o.hide_render = True
    else:
        swing = math.sin((t - G.PANIC) * 9) * math.exp(-1.5 * max(0, t - G.PANIC - .7)) * (drop >= 1)
        bits.on(x, "head", (-.150, -.285, .704), (6, 0, -8), th["ring"])
        th["ring"].location = at + Vector((.03 * swing, 0, 0))
        knot = bits.on(x, "head", (-.06, -.225, .50))
        side = at + Vector((-.104 * (1 - drop), 0, .104 * drop))
        th["chain"].lay([tuple(side), tuple(side.lerp(knot, .35) + Vector((-.06 * (1 - drop), -.02, -.05))), tuple(side.lerp(knot, .7) + Vector((-.03, -.02, -.05))), tuple(knot)])
        th["chain"].o.hide_render = False
    # ---------------------------------------- what the real box office says
    k = pop(t, G.REAL + .20, .32) * (G.REAL < t < G.TOP)
    if k > 0:
        g = th["pip_phone"].location
        bits.put(th["office"], (g[0] + .02, g[1] - .03, g[2] + .30 * k), (0, 3 * math.sin(t * 2.5), 0), max(.02, .92 * k))
    else:
        bits.away(th["office"])
