"""Season 1, episode 2, "The Bank's Emergency Button": Otto is the whole emergency. Pip hears that the siren has to breathe.

How the trick comes out: light and siren are Otto's own breath, see `lung`. While he sings or shouts the room is red and he swells; when
his air is gone it is dark, he is small, and nothing makes a sound. His second siren (c3) is the first one again, made from the take of a1:
one whole cry and the start of another that winds down. Nobody explains that his lamp is not even plugged in, or that the arm
in the cardboard safe is his. Run it with show.py.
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
from kit import box, cyl, lathe, light, lin, paint, plate, tube
from locations import LIGHT
from mathutils import Matrix, Vector
from stage import ball, hold, holder, pop
from trio import empty, put

PAUSES = {"a1": .12, "a2": .22, "b1": .42, "c1": .36, "c2": .22, "c3": .25, "d1": 1.95, "e1": .62, "f1": .50, "g1": .48, "h1": .45, "h2": .40, "i1": 2.75}
BANK = 200.0
BUTTON, LAMP, SAFE = Vector((.02, -.80, .404)), Vector((-.50, -.62, .404)), Vector((.44, -.60, .404))
WEAR = {"banker": (), "headset": ()}
CUT, PRESS, AIR, SIGN = {}, [], {}, []

LIGHT["ep02"] = {"home": list(LIGHT["night"]["home"]), "bank": [(0, "#FFFFFF")] * 4, "sky": {"home": LIGHT["night"]["sky"]["home"], "bank": ("#4A55A0", .1)}}
DARK_ROOM = [(15, "#C4C0FF"), (9, "#A8A8FF"), (26, "#7488FF"), (22, "#8A7CFF")]           # only enough to see him by
RED_ROOM = [(58, "#FF6A58"), (24, "#FFB4A8"), (96, "#FF2A1E"), (84, "#FF4630")]


def script(S, E):
    W = lambda k, q: S(k) + q * (E(k) - S(k))  # noqa: E731               # inside a line: 0 is its start, 1 its end
    c = CUT
    c |= dict(SLAM=S("a2", -.16), OH=S("b1", -.26), MONEY=S("c1", -.24), MOVE=S("c2", -.14), SING=S("c3", -.16), DRY=S("c3", 1.62), HUSH=E("c3", .02), LOOK=S("d1", -.92), CAUGHT=S("e1", -.50), SLY=S("f1", -.26), EAR=S("g1", -.30), HANG=S("h1", -.28), CARD=S("h2", -.18), TRY=E("h2", .32), LAST=E("i1", 1.0), WEE=S("i1", -.34))
    c["BEEP"], c["DROP"], END = E("h1", .04), c["TRY"] + 1.62, E("i1", 2.3)
    G = type("G", (), c)
    PRESS[:] = [S("a2", -.03), G.TRY + .28, G.TRY + .60, G.TRY + .88, G.TRY + 1.14, G.TRY + 1.38, G.LAST]           # when the button is down
    AIR.clear(); AIR.update(a1=(1, 1), a2=(1, .9), c1=(.95, .8), c2=(.9, .7), c3=(1, .12), e1=(.75, .55), i1=(.62, .0), ends={k: (S(k), E(k)) for k in ("a1", "a2", "c1", "c2", "c3", "e1", "i1")})
    left = (-16, -20, -4)                                                  # where Pip sees the phone when he holds it up
    return dict(
        end=END, wear=WEAR, light="ep02", cast={"home": ("pip", "miso"), "bank": ("otto",)},
        shots=[
            (0, ("bank", (.03, -3.20, .96), (.03, -2.90, .96), (.00, 0, .84), (.00, 0, .86), 42, 3.4)),            # a one-man emergency
            (G.SLAM, ("bank", (.52, -2.10, 1.18), (.44, -1.92, 1.14), (.02, -.1, .80), (.02, -.1, .80), 38, 3.0)),
            (G.OH, ("home", (-.20, -2.56, .86), (-.20, -2.38, .87), (-.17, 0, .84), (-.17, 0, .85), 50, 2.4)),
            (G.MONEY, ("bank", (.16, -2.20, .96), (.10, -1.92, .94), (.00, 0, .84), (.00, 0, .83), 48, 2.4)),
            (G.MOVE, ("bank", (.20, -2.85, 1.10), (.18, -2.72, 1.08), (.16, 0, .84), (.14, 0, .82), 42, 3.2)),        # my safe place
            (G.SING, ("bank", (.00, -3.10, .98), (.00, -2.78, .97), (-.02, 0, .84), (-.02, 0, .83), 42, 3.2)),        # the siren again, until it has no air
            (G.LOOK, ("home", (-.24, -2.28, .84), (-.22, -2.12, .86), (-.19, 0, .84), (-.18, 0, .86), 50, 2.4)),
            (G.CAUGHT, ("bank", (-.12, -2.02, .92), (-.08, -1.80, .92), (.00, 0, .83), (.00, 0, .84), 46, 2.4)),
            (G.SLY, ("home", (.33, -3.10, .98), (.31, -2.90, .98), (.26, .1, .83), (.25, .1, .84), 42, 4.5)),
            (G.EAR, ("home", (.56, -1.56, .98), (.58, -1.36, .98), (.72, .2, .97), (.72, .2, .98), 48, 2.4)),
            (G.HANG, ("home", (-.18, -2.58, .84), (-.18, -2.42, .85), (-.19, 0, .82), (-.19, 0, .82), 50, 2.6)),
            (G.CARD, ("home", (.14, -2.46, .88), (.13, -2.30, .88), (.12, 0, .83), (.12, 0, .83), 46, 2.6)),
            (G.TRY, ("bank", (-.12, -2.66, 1.14), (-.14, -2.46, 1.14), (-.11, -.1, .78), (-.12, -.1, .78), 42, 3.2)),         # nobody is there any more
            (G.WEE, ("bank", (.00, -2.24, 1.16), (-.02, -2.62, 1.16), (.00, 0, .74), (-.02, 0, .74), 46, 3.0)),
        ],
        otto=[
            (0, dict(mood="bossy", to="us", front="up", side="up", phone=0, back=0, tilt=-7, nod=-6)), (W("a1", .24), dict(tilt=8)), (W("a1", .50), dict(tilt=-8, mood="panic")), (W("a1", .74), dict(tilt=8)), (E("a1"), dict(tilt=0, nod=-2)),
            (G.SLAM, dict(mood="bossy", side="floor", front="up", nod=-7, tilt=-4)), (S("a2"), dict(nod=8, tilt=3, hop=True)), (W("a2", .45), dict(front="point", nod=-3, tilt=-5)), (E("a2"), dict(nod=3)),
            (G.MONEY, dict(mood="panic", front="point", tilt=5, nod=3, to="us")), (W("c1", .35), dict(tilt=-6, nod=-4, front="up")), (W("c1", .70), dict(mood="bossy", tilt=5, nod=5, front="point")), (E("c1"), dict(tilt=0, nod=0)),
            (G.MOVE, dict(mood="sweet", front="floor", to=(16, 18, -4), tilt=7, nod=0)), (W("c2", .35), dict(mood="greedy", to="us", tilt=-5, nod=3)), (W("c2", .70), dict(tilt=5, nod=5)),
            (G.SING, dict(mood="bossy", front="up", side="up", to="us", tilt=-7, nod=-6, small=0)), (W("c3", .22), dict(tilt=8)), (W("c3", .46), dict(tilt=-7, mood="panic")), (G.DRY, dict(tilt=5, nod=2, small=.4)), (W("c3", .86), dict(mood="sad", nod=6, small=.7, front="floor", side="floor")), (G.HUSH - .05, dict(mood="panic", nod=9, tilt=-6, small=1, to=(0, 0, 4))), (G.HUSH + .42, dict(mood="sulk", tilt=5, nod=13, to=(0, -18, -4))),
            (G.CAUGHT, dict(mood="shock", to="us", small=.7, front="floor", tilt=0, nod=8)), (S("e1", -.22), dict(nod=-9, small=0, front="chin", hop=True)), (W("e1", .30), dict(mood="sulk", tilt=-7, nod=2, front="hug")), (W("e1", .75), dict(tilt=6, nod=-3)), (E("e1"), dict(mood="sweet", tilt=-5, nod=4, to=(0, -20, 0))),
            (G.TRY, dict(mood="bossy", to=(0, 2, -14), front="floor", tilt=-4, nod=7, small=0)), (G.TRY + .60, dict(mood="think", tilt=6)), (G.TRY + .88, dict(mood="panic", tilt=-6)), (G.TRY + 1.38, dict(tilt=5, nod=10)), (G.DROP + .10, dict(mood="shock", to=(-16, -20, -10), tilt=-6, nod=4, hop=True)), (G.DROP + .75, dict(mood="sad", nod=8)),
            (G.WEE, dict(mood="plead", to="us", nod=-6, tilt=0, small=0, front="floor")), (W("i1", .45), dict(mood="sad", nod=5, tilt=-6, small=.6)), (E("i1"), dict(mood="sad", nod=7, tilt=5, small=.6, to=(0, 0, -10))), (G.LAST - .16, dict(to=(0, 0, -14), nod=6, small=.3)), (G.LAST + .30, dict(mood="sulk", to="us", nod=7, tilt=-4, small=.6)),
        ],
        pip=[
            (0, dict(at=(-.10, -.05, 0), mood="calm", R="ear", L="down")),
            (G.OH, dict(mood="shock", to="us", nod=-5, L="up", hop=True)), (W("b1", .30), dict(mood="scared", tilt=-6, nod=3)), (W("b1", .62), dict(mood="worried", to=(-10, -12, 2), L="chest", tilt=7)), (E("b1"), dict(tilt=3, nod=6)),
            (G.LOOK, dict(mood="worried", to="phone", R="ear", L="chest", tilt=-3, nod=3)), (G.LOOK + .22, dict(mood="unsure", R="look", to=left, nod=7, tilt=5)), (S("d1", -.24), dict(mood="doubt", to="us", nod=0, tilt=-5)), (W("d1", .45), dict(tilt=6, nod=3)), (E("d1"), dict(tilt=3, nod=-2)),
            (G.SLY, dict(mood="doubt", to=(26, 18, 2), R="ear", L="talk", tilt=-4, at=(-.12, .0, 8))), (S("f1", .1), dict(mood="sly", to="us", tilt=6)), (W("f1", .55), dict(nod=6, tilt=-4, L="out")), (E("f1"), dict(mood="happy", nod=0, to=(28, 18, 2))),
            (G.EAR, dict(at=(-.7, .0, 8), snap=True)),
            (G.HANG, dict(mood="calm", to="us", R="ear", L="hip", tilt=4, nod=0, at=(-.10, -.05, 0))), (W("h1", .45), dict(mood="brave", nod=7, tilt=-3)), (E("h1", -.10), dict(mood="happy", R="low", to=(-14, -14, -12), nod=8)), (G.BEEP + .18, dict(nod=3, tilt=4)),
            (G.CARD, dict(mood="happy", to=(14, 16, -2), R="down", L="talk", phone=0, tilt=-5, nod=2, hop=True)), (W("h2", .40), dict(to="us", tilt=5, nod=5)), (W("h2", .80), dict(mood="joy", nod=0, tilt=-4)),
        ],
        miso=[
            (0, dict(mood="calm", to="pip", at=(1.9, .42, .285, -6))), (G.SLY, dict(mood="bored", to=(10, 6, 0), tilt=4, at=(.72, .42, .285, -6))), (W("f1", .5), dict(mood="dry", to="pip", tilt=-4)),
            (G.EAR, dict(mood="bored", to=(8, 6, -2), tilt=3, nod=3)), (S("g1", -.02), dict(mood="calm", to="us", tilt=-3, nod=0)), (W("g1", .55), dict(mood="dry", tilt=5, nod=5)), (E("g1"), dict(mood="kind", nod=0)),
            (G.HANG, dict(at=(1.9, .42, .285, -6))),
        ],
        tips=[(S("f1", -.05), E("g1", .12), "Clue: panic + move your money"), (S("h1", .20), E("h2", .30), "Hang up. Call the number on your card")],
        cues=[(S("a2", -.04), "open"), (G.OH, "cut"), (G.MONEY, "cut"), (G.MOVE, "pop"), (G.SING, "cut"), (G.HUSH, "slide"), (G.SLY, "cut"), (G.EAR, "cut"), (G.BEEP, "beep"), (G.CARD, "pop"),
              (G.TRY + .28, "pop"), (G.TRY + .60, "pop"), (G.TRY + .88, "pop"), (G.TRY + 1.14, "pop"), (G.TRY + 1.38, "pop"), (G.DROP + .30, "ting"), (G.DROP + .58, "ting", .35), (G.LAST, "pop", .7), (G.LAST + .02, "pulse", .5)],
        moods=[(0, 0), (G.LOOK, 1), (G.CAUGHT, 0), (G.SLY, 1), (G.HANG, 2), (G.TRY, 0)],
        silent=[(0, S("a2", -.05)), (G.SING, S("f1", -.26)), (G.TRY, END)],
    )


# ------------------------------------------------------------------ a headset for a very busy bank

def headset(root, body):
    """Far too big, worn over the wig, with a microphone on a bent arm."""
    dark, red = "#23252E", "#E0382F"
    put(tube([(.385 * math.cos(a), .03, .78 + .545 * math.sin(a)) for a in np.linspace(0, math.pi, 30)], .024, dark, "shiny"), root)
    put(tube([(.383 * math.cos(a), -.004, .78 + .545 * math.sin(a)) for a in np.linspace(.9, math.pi - .9, 16)], .010, red, "shiny"), root)
    for s in (-1, 1):
        put(cyl((s * .375, .01, .76), .118, .085, dark, "shiny", rot=(0, 90, 0)), root)
        put(cyl((s * .422, .01, .76), .078, .020, red, "shiny", rot=(0, 90, 0)), root)
    put(tube([(-.390, -.06, .70), (-.375, -.25, .60), (-.28, -.36, .53), (-.165, -.385, .50)], .011, dark, "shiny"), root)
    put(ball((-.150, -.385, .498), .036, "#3A3F4C", "fabric"), root)


wardrobe.COSTUME["headset"] = headset


# ------------------------------------------------------------------ a bank made of cardboard

def bank():
    """A painted bank front, held up with tape, in a dark room. All its light comes and goes with Otto's breath."""
    X, card, line = BANK, "#E9D6B4", "#8A6A48"
    box((X, 2.1, 1.6), (7, .1, 3.6), "#2A2740", "plaster", r=0)
    r = np.random.default_rng(4)
    for _ in range(40):
        i, j = int(r.integers(-9, 9)), int(r.integers(0, 17))
        box((X + i * .36 + (j % 2) * .18, 2.05, .1 + j * .18), (.34, .05, .16), ["#5A3B4E", "#4A3348", "#6B4250"][int(r.integers(3))], "stone", r=.012)
    box((X, 0, -.03), (7, 5, .06), "#3A3550", "concrete", r=0)
    y = .86
    box((X, y, .80), (1.96, .03, 1.62), card, "matt", r=.004)
    for i in range(5):                                                     # columns, drawn with a brush
        x = X - .80 + i * .40
        box((x, y - .020, .78), (.17, .012, 1.34), "#FFF4DC", "matt", r=.004)
        for k in (-1, 0, 1):
            box((x + k * .042, y - .028, .78), (.010, .006, 1.28), line, "matt", r=0)
        for z in (.10, 1.47):
            box((x, y - .024, z), (.24, .014, .07), "#FFF4DC", "matt", r=.004)
    box((X, y - .010, 1.66), (2.10, .04, .30), "#FFF4DC", "matt", r=.006)
    plate([(-1.10, 0), (0, .46), (1.10, 0)], .03, card, "matt", (X, y, 1.82), r=.004)
    w = brand.word("BANK", .74, "#27408B"); w.location = (X, y - .045, 1.66); SIGN[:] = [w]
    for sx, sz, a in ((-.96, 1.50, 38), (.98, 1.46, -40), (.94, .55, 24), (-.62, 2.02, -24)):
        box((X + sx, y - .050, sz), (.26, .006, .075), "#D8D2C0", "matt", r=0, rot=(0, a, 0))
    for s in (-1, 1):
        box((X + s * .72, y + .34, .95), (.05, .05, 2.1), "#8A5A2B", "wood", r=.005, rot=(18, 0, 0))
    for x, z, s, c in ((1.35, .22, .44, "#8A5A2B"), (1.30, .62, .34, "#A06A38"), (-1.38, .20, .40, "#8A5A2B")):
        box((X + x, 1.1, z), (s, s, s * .95), c, "matt", r=.010, rot=(0, 0, 9 * x))
    return {"normal": [light((X - 1.5, -2.5, 2.3), 0, "#FFFFFF", 1.1, aim=(X, 0, .8)), light((X + 2.2, -2.2, 1.3), 0, "#FFFFFF", 1.5, aim=(X, 0, .8)),
                       light((X + 1.4, .55, 2.5), 0, "#FFFFFF", .5, aim=(X, 0, .9)), light((X - 1.4, .5, 2.4), 0, "#FFFFFF", .5, aim=(X, 0, .9))]}


locations.SETS["bank"] = (BANK, bank)


# ------------------------------------------------------------------ props

def lit(name, colour, glow, finish="shiny"):
    """A paint whose own light can be turned up and down."""
    m = paint(colour, finish).copy(); m.name = name
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (*lin(glow), 1)
    return m, b.inputs["Emission Strength"]


def counter():
    """The bank's desk: one long cardboard box with a coin painted on it."""
    card, dark = "#C4935E", "#8A5A2B"
    return holder("counter", [box((0, 0, .19), (1.44, .34, .38), card, "matt", r=.010), box((0, 0, .390), (1.52, .42, .028), "#E3BE8C", "matt", r=.008), box((0, -.172, .05), (1.44, .006, .05), dark, "matt", r=0),
                              cyl((0, -.176, .215), .105, .012, "#F1C24B", "matt", rot=(90, 0, 0)), cyl((0, -.184, .215), .082, .008, "#FFDE6B", "matt", rot=(90, 0, 0)),
                              *[box((s * .58, -.175, .30), (.20, .006, .06), "#D8D2C0", "matt", r=0, rot=(0, s * 28, 0)) for s in (-1, 1)]])


def button():
    """The emergency button: as big as his face, on a striped box. Returns it, its dome, and how bright the dome is."""
    m, glow = lit("button_red", "#B80D12", "#FF2A1A")
    d = lathe((0, 0, 0), [(.150, 0), (.152, .025), (.142, .060), (.112, .090), (.062, .108), (.01, .113)], "#E8201C", "shiny", n=56)
    d.data.materials[0] = m
    dome = holder("dome", [d, ball((-.055, -.065, .088), (.026, .020, .010), "#FFD8D0", "matt")])
    e = holder("button", [box((0, 0, .035), (.40, .30, .070), "#FFC81E", "shiny", r=.014), cyl((0, 0, .078), .168, .022, "#23252E", "metal"),
                          *[plate([(-.018, -.030), (.018, -.030), (.044, .030), (.008, .030)], .004, "#1B1B22", "matt", (-.168 + i * .080, -.152, .035), r=.001) for i in range(5)]])
    dome.parent, dome.location = e, (0, 0, .085)
    return e, dome, glow


def alarm():
    """An old red desk lamp. Returns its foot, its head, the brightness of its bulb, and the halo behind it."""
    red, steel = "#E0281F", "#C9D0DA"
    foot = holder("lampfoot", [cyl((0, 0, .016), .105, .032, red, "shiny"), tube([(0, 0, .03), (-.050, .01, .22), (.015, .01, .42)], .0125, steel, "metal"), ball((-.045, .01, .215), .024, red, "shiny"), ball((.015, .01, .42), .024, red, "shiny")])
    m, glow = lit("lamp_bulb", "#FF6A5A", "#FF2A18", "matt")
    bulb = ball((0, -.105, 0), (.074, .060, .074), "#FF6A5A"); bulb.data.materials[0] = m
    shade = lathe((0, 0, 0), [(.030, .060), (.050, .050), (.072, .000), (.115, -.075), (.138, -.120), (.130, -.120), (.066, .000), (.020, .035)], red, "shiny", rot=(-90, 0, 0), n=48)
    head = holder("lamphead", [shade, bulb, cyl((0, .065, 0), .030, .04, steel, "metal", rot=(90, 0, 0)),
                               box((0, -.045, .096), (.150, .060, .006), "#E8E2D0", "matt", r=.001, rot=(-28, 0, 0))])          # the tape that holds the bell
    return foot, head, glow


def bell():
    """The bell of a bicycle, standing on its clamp."""
    return holder("bell", [lathe((0, 0, .012), [(.056, 0), (.058, .006), (.052, .026), (.034, .044), (.01, .050)], "#DDE4EC", "metal", n=40), cyl((0, 0, .064), .010, .010, "#9AA7B8", "metal"), cyl((0, 0, .006), .030, .014, "#23252E", "shiny"),
                           tube([(.040, -.020, .016), (.078, -.040, .020)], .007, "#23252E", "shiny")])


def safe():
    """My safe place: a box without a lid, with a lock drawn on it."""
    card, ink, (w, d, h) = "#D2A06A", "#23325E", (.36, .26, .27)
    wheel = [tube([(.055 * math.cos(a), 0, .055 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .006, ink, closed=True), *[tube([(0, 0, 0), (.078 * math.cos(a), 0, .078 * math.sin(a))], .006, ink, smooth=False) for a in np.radians((90, 210, 330))]]
    for o in wheel:
        o.location = (0, -d / 2 - .004, .082)
    name = brand.word("SAFE", .27, ink, gap=.11); name.location = (0, -d / 2 - .003, .205)
    flap = [box((s * (w / 2 + .045), 0, h + .018), (.11, d, .010), card, r=.003, rot=(0, -s * 25, 0)) for s in (-1, 1)]
    return holder("safe", [*[box((0, s * d / 2, h / 2), (w, .012, h), card, r=.004) for s in (-1, 1)], *[box((s * w / 2, 0, h / 2), (.012, d, h), card, r=.004) for s in (-1, 1)], *flap, *wheel, name])


def bank_card():
    """Pip's own card. A telephone on it, and no name or number."""
    hand = [tube([(-.050, 0, -.006), (-.034, 0, .020), (0, 0, .030), (.034, 0, .020), (.050, 0, -.006)], .011, "#FFFFFF", "matt"), *[ball((s * .050, 0, -.012), (.018, .008, .014), "#FFFFFF", "matt") for s in (-1, 1)]]
    for o in hand:
        o.location = Matrix.Rotation(math.radians(-50), 3, "Y") @ Vector(o.location) + Vector((.055, -.012, -.022)); o.rotation_euler[1] = math.radians(-50)
    return holder("bankcard", [box((0, 0, 0), (.30, .012, .19), "#1F9E8F", "shiny", r=.016), box((0, -.007, .062), (.30, .002, .028), "#155C5B", "matt", r=0), box((-.090, -.008, -.010), (.052, .004, .042), "#F1C24B", "metal", r=.004),
                               *[box((-.095 + i * .030, -.008, -.066), (.020, .003, .010), "#CFF3EC", "matt", r=.001) for i in range(3)], *hand])


def things():
    def home():
        return dict(card=bank_card())

    def at_the_bank():
        b, dome, bglow = button()
        foot, head, lglow = alarm()
        d = counter(); bits.put(d, (BANK, -.74, 0))
        bits.put(b, Vector((BANK, 0, 0)) + BUTTON); bits.put(foot, Vector((BANK, 0, 0)) + LAMP, (0, 0, 14))
        cord = bits.Cable(.008, "#1B1B22"); plug = bits.plug()
        o = Vector((BANK, 0, .412))
        cord.lay([tuple(o + Vector(p)) for p in ((-.38, -.72, .02), (-.30, -.86, 0), (-.16, -.965, 0), (.08, -.955, 0), (.22, -.90, 0), (.305, -.865, .012))])
        bits.put(plug, o + Vector((.365, -.860, .026)), (0, 84, 8), .9)                                         # nobody has plugged it in
        return dict(button=b, dome=dome, bglow=bglow, lamp=head, lglow=lglow, bell=bell(), safe=safe(), red=light((BANK, 0, -5), 0, "#FF3020", .08))
    return {"home": home, "bank": at_the_bank}


# ------------------------------------------------------------------ breath

def lung(sp, t):
    """How bright the alarm is and how full Otto is, each 0 to 1, from the sound of his own voice.

    The light swells and sinks gently, at most about twice a second, so that it never flickers at anybody."""
    if "light" not in AIR:
        m = sp.track["otto"][:, 3]
        n = len(m); light_, size = np.zeros(n), np.zeros(n)
        u = np.arange(n) / 100
        for k, (a, b) in AIR["ends"].items():
            on = np.clip((u - a + .06) / .12, 0, 1) * np.clip((b + .02 - u) / .14, 0, 1)
            p = np.clip((u - a) / (b - a), 0, 1)
            full = AIR[k][0] + (AIR[k][1] - AIR[k][0]) * p ** 1.3
            light_ += on * full; size += on * full
        g = lambda s: (lambda q: q / q.sum())(np.exp(-.5 * (np.arange(-60, 61) / 100 / s) ** 2))  # noqa: E731
        loud = np.convolve(m, g(.10), "same"); loud /= max(loud.max(), 1e-6)
        voiced = np.convolve(np.clip(m / .12, 0, 1), g(.07), "same")          # "Wee... oh no": between the words there is no light
        light_, size = light_ * voiced, size * voiced
        AIR["light"] = np.clip(light_ * (.42 + .62 * loud), 0, 1)
        AIR["size"] = np.convolve(size * (.55 + .5 * loud), g(.07), "same")
    i = min(int(t * 100), len(AIR["light"]) - 1)
    f, s = float(AIR["light"][i]), float(AIR["size"][i])
    if t < AIR["ends"]["a1"][0] + .1:                                      # the first picture is red already
        f, s = max(f, .75), max(s, .6)
    last = max(0.0, 1 - abs(t - CUT["LAST"] - .14) / .17)                   # one small blink, all that is left
    return max(f, .36 * last), max(s, .25 * last)


def act(t, c, show):
    th, place = show.th, show.place
    G = type("G", (), CUT)
    if place == "home":
        x = show.x["pip"]
        if G.CARD <= t < G.TRY:
            k = pop(t, G.CARD, .28)
            hold(th["card"], x, x.tip["L"][-1] + (-.030, -.075, .060 * k), (-6, 5 * math.sin(t * 3), -8)); th["card"].scale = (.01 + k,) * 3
        else:
            bits.away(th["card"])
        if G.SLY <= t < G.HANG:                                            # Miso listens with one ear: it turns to the telephone, the other stays
            m = show.x["miso"]
            m.turn("ear.R", 0, -20 + 9 * math.sin(t * 7) * max(0, math.sin(t * 2.3)), -34)
        return
    x, o = show.x["otto"], Vector((BANK, 0, 0))
    f, s = lung(show.sp, t)
    # the room
    low = 1 - .45 * min(1, max(0, (t - G.LAST - .30) / .5))                 # after the last blink it gets darker than before
    LIGHT["ep02"]["bank"][:] = [(a * low + (b - a) * f, "#%02X%02X%02X" % tuple(int(int(p[i:i + 2], 16) * (1 - f) + int(q[i:i + 2], 16) * f) for i in (1, 3, 5))) for (a, p), (b, q) in zip(DARK_ROOM, RED_ROOM)]
    LIGHT["ep02"]["sky"]["bank"] = ("#4A55A0" if f < .5 else "#A0404A", .10 + .12 * abs(f - .5))
    th["lglow"].default_value, th["bglow"].default_value = .05 + 5.5 * f, .02 + .14 * f
    # close up, the sign keeps clear of the channel's small name in the upper left corner
    aside = .05 if G.MONEY <= t < G.MOVE else .13 if G.CAUGHT <= t < G.SLY else .07 if t >= G.WEE else 0
    SIGN[0].location.x, SIGN[0].scale = BANK + aside, (.86 if aside else 1,) * 3
    # he is a balloon
    near = s * 1.0
    w, h = 1 - .05 * (1 - min(1, near * 2)) + .19 * near, 1 + .07 * near
    x.b["head"].scale = (w, h, w)
    bpy.context.view_layer.update()
    # the lamp turns from side to side while it sings, and hangs its head without air
    sway = math.sin(t * 7.5) * f
    top = o + LAMP + Vector((.015, 0, .43))
    hit = max([0.0] + [math.exp(-(t - p) * 7) for p in PRESS if t >= p])
    tremble = .012 * math.sin(t * 60) * hit
    turn = (26 * (1 - min(1, f * 2.5)) - 4 + 20 * hit * math.cos((t - max([p for p in PRESS if p <= t], default=0)) * 26), 0, 20 + 26 * sway)
    at = top + Vector((tremble, 0, .02))
    bits.put(th["lamp"], at, turn)
    bpy.context.view_layer.update()
    th["red"].location = th["lamp"].matrix_world @ Vector((0, -.24, .02)); th["red"].data.energy = 11 * f
    # the bell
    seat = th["lamp"].matrix_world @ Vector((0, -.045, .098))
    if t < G.DROP:
        bits.put(th["bell"], seat, (turn[0] - 28, 6 * math.sin(t * 40) * hit, turn[2]))
    else:
        bits.put(th["bell"], *fallen(t - G.DROP, seat))
    # the button
    down = max([0.0] + [1 - abs(t - p - .05) / .13 for p in PRESS if abs(t - p - .05) < .13])
    th["dome"].scale = (1 + .05 * down, 1 + .05 * down, 1 - .48 * down)
    press(x, t, down)
    # my safe place; while he sings again it stands further aside, clear of his eyes
    SAFE.x = .57 if G.SING <= t < G.LOOK else .44
    if t >= G.MOVE:
        k = pop(t, G.MOVE, .30)
        bits.put(th["safe"], o + SAFE, (0, 1.5 * math.sin(t * 9) * (1 if t < G.HUSH else 0), -6), .5 + .5 * k)
        beckon(x, t, 1 if t < G.HUSH else .0 if t < G.CAUGHT else .35)
    else:
        bits.away(th["safe"])


def fallen(t, seat):
    """The bell t seconds after the tape let go: it drops on the desk, hops once, and lies on its side."""
    land, rest = Vector((BANK - .30, -.84, .432)), Vector((BANK - .235, -.90, .432))
    if t < .30:
        k = t / .30
        return seat.lerp(land, k) + Vector((0, 0, .05 * math.sin(math.pi * k) + (seat.z - land.z) * (k - k * k))), (-20 + 60 * k, 130 * k, 20)
    k = min(1, (t - .30) / .28)
    roll = math.exp(-max(0, t - .58) * 3) * math.sin(t * 15) * (k >= 1)
    return land.lerp(rest, k) + Vector((0, 0, .075 * math.sin(math.pi * k))), (40 + 32 * k, 130 - 130 * k + 9 * roll, 20 - 30 * k)


def press(x, t, down):
    """His left arm on the button, while the button matters."""
    G = type("G", (), CUT)
    spans = [(G.SLAM, G.OH), (G.TRY, G.WEE), (G.LAST - .55, 99)]
    k = max((t >= a) * min(1, max(0, (t - a) / .25 if a > G.TRY + .1 else 1)) * min(1, max(0, (b - t) / .30)) for a, b in spans)
    if k <= 0:
        return
    ready = .12 if t < G.OH else .07 if t < G.DROP - .1 else .03
    nearest = min((abs(t - p - .05) for p in PRESS), default=9)
    lift = ready * min(1, max(0, nearest - .06) / .14) ** .8
    z = BUTTON.z + .085 + .113 * (1 - .48 * down) + .012 + lift - x.arm.location.z          # on the dome, also while he hops
    tip = [(-.12, -.05, .44), (-.34, -.20, .44), (-.37, -.46, .50 + lift * .7), (-.25, -.68, z + .030 + lift * .5), (-.10, -.78, z + .035), (BUTTON.x + .015, -.805, z)]
    p = np.asarray(x.tip["arm6"]); q = rig.resample(rig.spline([np.array(v, float) for v in tip], 48), len(p) - 1)
    k = k * k * (3 - 2 * k)
    x.tip["arm6"] = x.reach("arm6", p * (1 - k) + q * k, under=((0, 0, -1), (0, 0, -1)))


def beckon(x, t, life):
    """One of his arms lives in the safe and looks out over its edge. Without air it hangs over the edge."""
    s, n = SAFE, math.sin(t * 8) * life
    up = .13 + .07 * life
    path = [(.13, .03, .44), (.34, -.10, .46), (.50, -.34, .44), (s.x + .02, s.y + .02, .50), (s.x + .02, s.y, .66), (s.x + .01, s.y - .01, .70 + up), (s.x - .05 - .02 * n, s.y - .05, .745 + up + .02 * life + .03 * n), (s.x - .11 - .02 * n, s.y - .08, .70 + up * (.55 + .45 * life) + .06 * n)]
    x.tip["arm2"] = x.reach("arm2", rig.spline([np.array(v, float) for v in path], 48), under=((0, 0, -1), (-.3, -1, 0)))


_ = empty, stage
