"""Season 1, episode 13, "The World's Saddest Umbrella": Otto collects coins for an umbrella that cries. Pip wants to help, and asks who gets them.

How the trick comes out: the donation box says FOR and then nothing, and when Miso stops time the tears hang in the air, all the way back to
a spray bottle in Otto's hidden arm. Pip was right to care, and gives to a place he looked up. The umbrella is a silent fourth character,
see `Umbrella` and FEEL: too full of water it sneezes, and at last it does what it is made for. Run it with show.py.
"""

import math

import bits
import bpy
import locations
import numpy as np
import rig
import stage
import wardrobe
from kit import add, box, circle, cyl, gradient, lathe, light, paint, plate, rand, sheet, text, tube
from locations import LIGHT
from mathutils import Matrix, Vector
from stage import ball, holder, pop
from trio import empty, put, ring_path

PAUSES = {"a1": 1.60, "b1": .42, "c1": .55, "d1": .50, "e1": .40, "f1": .45, "g1": .45, "h1": 1.00, "h2": 1.75, "i1": .55, "j1": .95, "j2": .35, "k1": 3.00}
MOVES = ("pip_phone", "otto_phone")                                        # Pip's phone is moved by `act`, Otto has none
STREET = 200.0
O = Vector((STREET, 0, 0))
OZ, WUB, SEAT, FOOT = (-.64, .10, 6), (.74, .06, -6), (.24, .84, .46, 0), Vector((.00, -.22, .150))                 # FOOT: where the umbrella stands on its little stage
BOX = Vector((.345, -.30, .150))
CUT, FEEL = {}, []

LIGHT["dusk"] = {"street": [(62, "#FFDDBA"), (26, "#9DB6FF"), (80, "#FFB070"), (60, "#A98CFF")], "sky": {"street": ("#8F8FD0", .30)}}


def script(S, E):
    W = lambda k, q: S(k) + q * (E(k) - S(k))  # noqa: E731               # inside a line: 0 is its start, 1 its end
    c = CUT
    c |= dict(SHOW=S("a1", -.20), WHY=S("b1", -.24), SECRET=S("c1", -.30), HELP=S("d1", -.26), COINS=S("e1", -.20), WHO=S("f1", -.26), SOB=S("g1", -.24), WIDE=S("h1", -.72), REVEAL=S("h2", -.34), KIND=S("i1", -.30),
              GO=S("j1", -.62), GIVE=S("j2", -.24), PUMP=E("j2", .42), WET=S("k1", -.30), LAST=E("k1", .28))
    c |= dict(RAIN=W("c1", .72), FREEZE=S("h1", .06), ASIDE=S("h2", .02), SNEEZE=c["PUMP"] + 1.28)
    G, END = type("G", (), c), E("k1", 3.0)
    FEEL[:] = [
        # the saddest umbrella in the world
        (0, dict(yaw=0, look=(.05, .25), lids=.10, brow=-1, mouth=-1, wail=0, nod=5, tilt=-4, open=0, cry=1, full=0, tremble=.5, tall=1, up=0)), (.42, dict(look=(.1, .6), lids=.03, tilt=4, nod=-3)), (.80, dict(wail=.55, tremble=1, tall=1.05)), (1.12, dict(wail=0, look=(-.5, .0), tilt=-5, lids=.25, tall=.97, tremble=.4)),
        (G.SHOW, dict(yaw=-8, look=(-.3, .5), nod=3, tilt=5, tall=.97, lids=.2)), (W("a1", .45), dict(wail=.6, tremble=1, tilt=-5, tall=1.03)), (E("a1"), dict(wail=0, tremble=.3, look=(0, -.2), nod=6)),
        (G.WHY, dict(yaw=26, look=(.7, .3), nod=-2, tilt=-4, lids=.1, mouth=-1)), (W("b1", .5), dict(tilt=5, lids=.25, look=(.6, .6))), (E("b1", -.1), dict(wail=.5, tremble=1, look=(.2, -.2))),
        (G.SECRET, dict(yaw=-10, look=(-.2, .2), wail=0, tremble=.2, tilt=3, nod=3, lids=.25, cry=.8)), (G.RAIN, dict(look=(0, .9), lids=0, wail=1, tall=1.16, nod=-8, tremble=1, speed=1.5)), (E("c1", .12), dict(tall=.86, wail=.15, lids=.65, nod=9, look=(0, -.6))),
        (G.HELP, dict(yaw=30, look=(.8, .3), lids=.05, wail=0, tall=1, nod=-3, tilt=5, tremble=.1, mouth=-.5, cry=.6)), (W("d1", .6), dict(tilt=-5, look=(.7, .5), mouth=-.2)),
        (G.COINS, dict(yaw=-16, look=(-.5, -.5), brow=-.7, lids=.1, tilt=-7, nod=2, mouth=-.7)), (W("e1", .6), dict(look=(.6, .5), tilt=-9)),
        (G.WHO, dict(yaw=24, look=(.8, -.5), lids=.1, tilt=4, nod=5, mouth=-.6, cry=.5)),
        (G.SOB, dict(yaw=-4, look=(0, .6), lids=.0, tilt=0, nod=-4, wail=1, mouth=-1, brow=-1, cry=1.3, tremble=1, tall=1.06, full=.25)), (W("g1", .5), dict(tilt=6, tall=1)), (E("g1", -.1), dict(tilt=-5, wail=.8)),
        (G.WIDE, dict(yaw=6, tilt=3, look=(.5, .5), wail=1, nod=-4, tall=1.05)),
        (G.REVEAL, dict(tilt=3, yaw=0)), (G.ASIDE, dict(lean=1, speed=.8)),
        (G.GO, dict(lean=0, tilt=0, nod=0, wail=0, yaw=20, look=(.7, .2), cry=.3, tremble=0, full=.45, mouth=-.3)),
        # so much water has to go somewhere
        (G.PUMP, dict(yaw=-8, look=(-.5, .2), lids=.25, tilt=0, nod=0, brow=-.4, mouth=-.2, wail=0, full=.85, cry=0, tall=1.0, tremble=0)), (G.PUMP + .42, dict(nod=-9, tall=1.08, lids=.45, wail=.35, full=1.0, look=(0, .7))), (G.PUMP + .66, dict(nod=-3, tall=1.0, wail=.1)),
        (G.PUMP + .80, dict(nod=-14, tall=1.15, lids=.7, wail=.6, full=1.2, tremble=.7)), (G.SNEEZE - .22, dict(nod=-18, tall=1.20, wail=.9, tremble=1.4, full=1.3)),
        (G.SNEEZE, dict(open=1, full=0, nod=13, tall=.92, lids=1, wail=1, tilt=-12, yaw=-20, tremble=0, speed=1.9)), (G.SNEEZE + .34, dict(nod=0, tall=1.0, wail=0, tilt=-3, mouth=.3, brow=-.2)), (G.SNEEZE + .62, dict(lids=0, look=(-.7, .0))), (G.SNEEZE + 1.0, dict(mouth=.9, look=(-.2, .2), brow=0, tilt=4)),
        (G.WET, dict(yaw=0)),
        (G.LAST, dict(yaw=-4, look=(-.1, -.6), lids=.05, brow=-.1, mouth=1, tilt=0, nod=0, open=1, tall=1, cry=0, full=0, wail=0)), (G.LAST + 1.2, dict(look=(.5, -.5), lids=.10)), (G.LAST + 2.0, dict(look=(0, 0), lids=.16)),
    ]
    see, away_ = (-28, -18, -4), (3.2, .5, 0)                              # where Pip sees the umbrella; where he waits out of the picture
    return dict(
        end=END, wear="collector", light="dusk", cast={"street": ("pip", "otto", "miso")}, freeze=[(G.FREEZE, G.GO)], watch=True,
        shots=[
            (0, ("street", (.05, -1.78, .80), (.03, -1.56, .78), (.0, -.25, .70), (.0, -.25, .71), 50, 2.4)),                 # who could say no to this face
            (G.SHOW, ("street", (-.30, -2.95, .96), (-.30, -2.75, .94), (-.33, 0, .84), (-.33, 0, .85), 46, 3.4)),
            (G.WHY, ("street", (.52, -2.55, .84), (.50, -2.36, .84), (.44, 0, .80), (.43, 0, .80), 46, 3.0)),
            (G.SECRET, ("street", (-.34, -2.50, .74), (-.28, -2.30, .76), (-.27, 0, .84), (-.26, 0, .84), 46, 3.0)),        # a terrible secret
            (G.HELP, ("street", (.66, -2.15, .92), (.67, -2.00, .92), (.64, 0, .84), (.64, 0, .85), 46, 2.6)),
            (G.COINS, ("street", (-.20, -2.75, .60), (-.24, -2.52, .64), (-.41, 0, .72), (-.41, 0, .73), 46, 3.4)),
            (G.WHO, ("street", (.42, -1.95, .70), (.40, -1.72, .68), (.62, 0, .66), (.60, 0, .65), 44, 3.4)),                 # FOR: nobody
            (G.SOB, ("street", (-.04, -3.25, .82), (-.05, -3.02, .84), (-.19, 0, .78), (-.19, 0, .78), 46, 3.8)),
            (G.WIDE, ("street", (-.45, -3.72, .86), (.38, -3.45, .98), (.10, 0, .62), (.13, 0, .64), 42, 6.0)),             # time stops, and we walk around it
            (G.REVEAL, ("street", (.12, -2.60, .92), (.07, -2.08, .98), (.04, 0, .84), (.05, 0, .87), 46, 3.6)),
            (G.KIND, ("street", (.20, -2.25, 1.00), (.22, -2.05, 1.00), (.46, 0, .86), (.47, 0, .86), 46, 2.8)),
            (G.GO, ("street", (.72, -2.35, .86), (.72, -2.15, .87), (.72, 0, .82), (.72, 0, .83), 46, 2.6)),
            (G.GIVE, ("street", (.02, -2.40, .96), (.03, -2.25, .97), (.44, 0, .90), (.44, 0, .91), 46, 5.0)),
            (G.PUMP, ("street", (-.26, -2.95, .90), (-.28, -2.80, .92), (-.30, 0, .86), (-.31, 0, .87), 46, 4.0)),
            (G.WET, ("street", (-.56, -2.45, .84), (-.57, -2.25, .86), (-.62, 0, .83), (-.62, 0, .84), 46, 2.8)),
            (G.LAST, ("street", (-.34, -3.30, .86), (-.36, -3.12, .92), (-.42, 0, 1.00), (-.43, 0, 1.01), 46, 4.5)),           # what an umbrella is for
        ],
        otto=[
            (0, dict(at=(-.98, .10, 6), phone=0, front="floor", side="chin", mood="sad", to=(14, 16, 0))),
            (G.SHOW, dict(at=OZ, mood="sad", to="us", front="give", side="chin", nod=-4, tilt=-7, back=0)), (W("a1", .28), dict(mood="plead", tilt=6, nod=3)), (W("a1", .62), dict(mood="sad", to=(0, 2, 12), nod=-10, tilt=-4)), (E("a1", .02), dict(mood="sneaky", to=(8, 14, 0), nod=4, tilt=4)),
            (G.WHY, dict(at=(-1.5, .10, 6))),
            (G.SECRET, dict(at=(-.58, .02, 10), mood="sneaky", to=(16, 16, 0), front="floor", side="chin", nod=4, tilt=5)), (S("c1", .02), dict(mood="shock", to="us", nod=6, tilt=-6)), (W("c1", .45), dict(mood="plead", tilt=5, nod=8)), (G.RAIN, dict(mood="panic", nod=-3, tilt=-4)), (E("c1", .12), dict(mood="sad", to=(14, 16, 0), nod=3, tilt=3)),
            (G.HELP, dict(at=(-1.5, .10, 6))),
            (G.COINS, dict(at=OZ, mood="greedy", to="us", front="box", side="box", nod=-4, tilt=-6, hop=True)), (W("e1", .30), dict(tilt=7, nod=4)), (W("e1", .55), dict(hop=True, tilt=-7, nod=-3)), (E("e1"), dict(mood="sweet", to=(18, 18, 0), tilt=4, nod=3)),
            (G.WHO, dict(at=(-1.5, .10, 6))),
            (G.SOB, dict(at=OZ, mood="shock", to=(18, 18, -8), front="floor", side="chin", nod=0, tilt=0)), (S("g1", .0), dict(mood="sad", to=(-6, -4, 12), nod=-12, tilt=-9)), (W("g1", .35), dict(mood="plead", to="us", nod=2, tilt=8)), (W("g1", .68), dict(mood="sad", nod=-9, tilt=-6)), (E("g1", .05), dict(mood="sneaky", to=(18, 18, -2), nod=3, tilt=3)),
            (G.WIDE, dict(mood="greedy", to=(20, 20, -6), front="floor", side="chin", nod=3, tilt=5)),
            (G.GO, dict(at=(-1.5, .10, 6))),
            (G.PUMP, dict(at=OZ, mood="think", to=(14, 14, -6), front="floor", side="floor", nod=5, tilt=5)), (G.PUMP + .36, dict(mood="sulk", tilt=-5, nod=7)), (G.PUMP + .84, dict(mood="think", to=(20, 20, 2), nod=-1, tilt=3)), (G.SNEEZE - .34, dict(mood="shock", nod=-6, tilt=-4, to=(20, 20, 0), side="up")),
            (G.SNEEZE + .10, dict(mood="panic", nod=-13, tilt=-12, to=(4, 4, 0), at=(OZ[0] - .08, OZ[1] + .05, 6), side="up", front="up", speed=1.7)), (G.SNEEZE + .55, dict(mood="sad", nod=5, tilt=-3, front="floor", side="floor", at=OZ)), (G.SNEEZE + 1.05, dict(to="us", tilt=3, nod=3)),
            (G.WET, dict(at=OZ, mood="sad", to=(0, 0, -10), small=.5, front="floor", side="floor", nod=8, tilt=-5)), (S("k1", .0), dict(to="us", mood="sad", nod=1, tilt=5)), (W("k1", .50), dict(mood="plead", tilt=-6, nod=-2)), (E("k1", -.08), dict(mood="sad", nod=9, tilt=4)),
            (G.LAST, dict(at=(-.68, .06, 6), mood="sad", to=(0, 0, -12), nod=9, tilt=4, small=.6)), (G.LAST + .62, dict(mood="shock", to=(6, 6, 16), nod=-7, tilt=-2)), (G.LAST + 1.25, dict(mood="plead", to=(26, 20, 4), nod=-1, tilt=5)), (G.LAST + 1.95, dict(mood="sweet", to=(24, 18, 2), nod=3, tilt=9)),
        ],
        pip=[
            (0, dict(at=away_, R="down", L="down", phone=0, mood="worried", to=see)),
            (G.WHY, dict(at=WUB, mood="shock", to=see, L="chest", R="down", nod=-3, tilt=5)), (S("b1", .02), dict(mood="worried", hop=True, tilt=-6, L="cover", to=(-28, -18, -2))), (W("b1", .42), dict(nod=6, tilt=6)), (W("b1", .72), dict(mood="sad", to=(-30, -18, 0), tilt=-5, nod=2, L="chest")), (E("b1", .05), dict(nod=6, mood="worried")),
            (G.SECRET, dict(at=away_)),
            (G.HELP, dict(at=(.66, .0, -4), mood="worried", to=(-26, -18, 0), L="chest", R="chest", nod=4, tilt=-4)), (S("d1", .0), dict(mood="brave", to=(-18, -14, 2), hop=True, L="up", R="high", nod=-4, tilt=5)), (W("d1", .55), dict(mood="happy", to="us", tilt=-5, nod=3, L="out")), (E("d1"), dict(nod=-2, tilt=3)),
            (G.COINS, dict(at=away_)),
            (G.WHO, dict(at=(.72, .04, -10), mood="calm", to=(-22, -18, -16), L="down", R="down", nod=12, tilt=-6)), (S("f1", .05), dict(mood="unsure", nod=7, tilt=5)), (W("f1", .45), dict(mood="doubt", to=(-26, -20, 0), nod=0, tilt=-7, L="talk")), (E("f1"), dict(mood="unsure", to=(-20, -16, -14), nod=9, tilt=4)),
            (G.SOB, dict(at=away_)),
            (G.WIDE, dict(at=(.88, .04, -6), mood="sad", to=(-26, -18, -8), R="down", L="chest", nod=7, tilt=-5)),
            (G.GO, dict(at=WUB, mood="shock", to=(-14, -12, -14), nod=6, tilt=3, L="down", R="chest")), (G.GO + .34, dict(mood="calm", nod=3)), (S("j1", .0), dict(mood="calm", to="us", nod=0, tilt=-4)), (W("j1", .40), dict(mood="happy", tilt=5, nod=4, L="chest")), (E("j1"), dict(nod=-2, tilt=-2)),
            (G.GIVE, dict(at=(.72, .04, -4), mood="happy", to=(-16, -14, -8), L="chest", nod=5, tilt=-4)), (S("j2", .15), dict(to="us", nod=0, tilt=4)), (W("j2", .55), dict(mood="joy", to=(-14, -12, 8), nod=-4, tilt=-3)), (E("j2", .05), dict(mood="happy", to=(-12, -10, 12), nod=-6, tilt=5)),
            (G.PUMP, dict(at=away_)),
            (G.LAST, dict(at=(.30, .00, -8), mood="worried", to=(-26, -18, 2), R="high", L="down", nod=0, tilt=-4)), (G.LAST + .12, dict(at=(.15, .00, -10), speed=.9)), (G.LAST + .95, dict(mood="happy", to=(-32, -18, 2), tilt=-6, nod=2)), (G.LAST + 1.9, dict(mood="joy", tilt=-3, nod=-1)),
        ],
        miso=[
            (0, dict(at=SEAT, mood="bored", to=(-6, -4, -8), nod=5)), (G.SHOW, dict(mood="bored", to=(-16, -8, -4), nod=4)), (W("a1", .6), dict(tilt=5)), (G.WHY, dict(mood="dry", to=(10, 8, -6), tilt=-4)), (G.SECRET, dict(to=(-16, -10, -4))), (G.RAIN + .1, dict(to=(0, 0, 12), nod=-3)), (G.HELP, dict(mood="dry", to=(16, 12, -4), nod=2)),
            (G.COINS, dict(mood="bored", to=(-18, -10, -6), nod=5)), (G.WHO, dict(mood="calm", to=(8, 6, -14), nod=8)), (G.SOB, dict(mood="dry", to="us", nod=2, tilt=-5)), (W("g1", .5), dict(to=(-16, -10, 0), tilt=3)),
            (G.WIDE, dict(at=SEAT, mood="calm", to="us", nod=0, tilt=0)), (E("h1", .25), dict(at=(.34, .38, .0, -6), hop=True, to=(-18, -10, -6), speed=.9)), (E("h1", .85), dict(at=(.33, .16, .0, -14), nod=5, tilt=-5, mood="dry")), (E("h1", 1.25), dict(tilt=6, to=(-22, -12, 2))),
            (G.REVEAL, dict(at=(.35, .22, .0, -4), mood="calm", to=(-26, -14, -4), nod=3, tilt=-3)), (S("h2", .35), dict(to="us", tilt=4, nod=0)), (W("h2", .58), dict(to=(-16, -10, 2), mood="dry", tilt=-5, nod=3)), (E("h2", .02), dict(to="us", tilt=2)),
            (G.KIND, dict(at=(.20, .02, .0, 4), mood="kind", to=(24, 16, 2), tilt=5, nod=1, paw="rest")), (W("i1", .42), dict(tilt=-3, nod=4)), (W("i1", .60), dict(mood="calm", to="us", nod=-1, tilt=3)), (E("i1", .02), dict(mood="kind", nod=4, tilt=-3)),
            (G.GO, dict(at=SEAT, mood="calm", to=(14, 10, -4), nod=3, tilt=0)), (G.GIVE, dict(mood="kind", to=(10, 8, -4))), (G.PUMP, dict(mood="bored", to=(-16, -8, -4))), (G.SNEEZE, dict(mood="wide", nod=-3)), (G.SNEEZE + .8, dict(mood="dry", nod=3)), (G.LAST, dict(at=(3.2, .8, 0, 0))),
        ],
        tips=[(S("f1", .10), E("g1", .05), "Clue: many tears, no name"), (E("j1", .05), G.PUMP + .50, "Give, but to a place you looked up")],
        cues=[(.30, "whine", .6), (.80, "squeak", .9), (G.SHOW, "sad", .7), (G.WHY, "cut"), (E("b1", -.1), "squeak", .5), (G.SECRET, "cut"), (G.RAIN + .1, "shock", .7), (G.RAIN + .16, "squeak", .5), (G.HELP, "pop", .8), (G.COINS, "boing", .7), (W("e1", .2), "coin", .8), (W("e1", .62), "coin", .8), (G.WHO, "cut"), (S("f1", .30), "knock", .5),
              (G.SOB, "whine", .8), (W("g1", .5), "squeak", .5), (G.WIDE, "cut"), (G.FREEZE, "freeze"), (E("h1", .25), "pop", .4), (G.REVEAL, "tick"), (G.ASIDE + .1, "slide", .6), (G.KIND, "tick"), (G.GO, "go"), (G.GO + .30, "coin"), (G.GIVE, "pop"), (S("j2", .32), "coin", .6), (W("j2", .62), "joy", .5),
              (G.PUMP + .12, "squeak", .8), (G.PUMP + .52, "squeak", .7), (G.PUMP + .86, "whine", .8), (G.SNEEZE - .04, "boing"), (G.SNEEZE, "rush"), (G.SNEEZE + .12, "splat", 1.3), (G.SNEEZE + 1.0, "pop", .5), (G.WET, "sad", .8), (G.LAST, "cut", .7), (G.LAST + .55, "pop"), (G.LAST + 1.5, "joy", .7)],
        moods=[(0, 0), (G.WHY, 1), (G.SECRET, 0), (G.HELP, 2), (G.COINS, 0), (G.WHO, 1), (G.SOB, 0), (G.FREEZE, 1), (G.GO, 2), (G.PUMP, 0), (G.WET, 0), (G.LAST, 2)],
        silent=[(G.FREEZE, S("h2", -.10)), (G.SNEEZE - .5, G.WET)], places=[(0, END, "street", True)],
    )


# ------------------------------------------------------------------ a street corner in the evening

def strong(low, high, power):
    """An own light, stronger than `gradient` gives it."""
    m = gradient(low, high)
    next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs["Strength"].default_value = power
    return m


def street():
    """A street corner at dusk: a flower shop with a lit window, a lamp, roofs against the last light, and a stage for one umbrella."""
    X, brick, trim = STREET, "#7A4A63", "#F3DFC6"
    sky = box((X + .8, 6.2, 3.0), (16, .02, 7.0), "#FFFFFF", r=0); sky.data.materials[0] = strong("#FF9468", "#3A3FA6", 1.35)
    r = rand("roofs")
    for i in range(9):                                                     # houses far away, with their first lamps on
        x, w, h, c = -1.0 + i * .74, .74, 1.15 + .55 * r.random(), ("#6A5A98", "#7D6AA8", "#5F5590")[i % 3]
        box((X + x, 5.2 + .1 * (i % 2), h / 2), (w, .1, h), c, "soft", r=0); plate([(-w * .56, 0), (0, .34), (w * .56, 0)], .04, "#4B4480", "soft", (X + x, 5.1 + .1 * (i % 2), h), r=0)
        for k in range(4):
            if r.random() < .6:
                box((X + x + (.16 if k % 2 else -.16), 5.1, h - .28 - .34 * (k // 2)), (.12, .02, .17), "#FFD27A", "lit", r=0)
    ball((X + 1.95, 5.9, 3.15), (.24, .02, .24), "#FFF1CC", "glow")
    # the pavement, and a kerb
    for i in range(-9, 10):
        for j in range(-8, 6):
            c = ("#B9A3B4", "#AE97AC", "#C2ADBA")[int(r.integers(3))]
            box((X + i * .40 + .20 * (j % 2), j * .40, -.03), (.392, .392, .06), c, "stone", r=.014)
    box((X, 2.5, -.02), (12, .16, .10), "#D9CBD2", "stone", r=.02); box((X, 4.2, -.06), (14, 3.3, .04), "#5E5478", "concrete", r=0)
    # the flower shop on the corner
    wall, right = 1.75, .62
    box((X + right - 2.4, wall + .25, 1.9), (4.8, .5, 3.9), brick, "plaster", r=.01)
    for j in range(20):                                                    # bricks at the corner and here and there
        box((X + right - .10 - .06 * (j % 2), wall - .010, .10 + j * .19), (.24 + .12 * (j % 2), .04, .175), trim, "stone", r=.012)
    for _ in range(34):
        i, j = int(r.integers(0, 15)), int(r.integers(0, 20))
        box((X + right - .7 - i * .30 - .15 * (j % 2), wall - .004, .10 + j * .19), (.27, .03, .165), ("#8C566E", "#6C4059")[j % 2], "stone", r=.010)
    w = X - .68
    for i in range(12):
        box((w - .86 + i * .156, wall - .03, .30), (.148, .05, .60), "#2F7D78", "woodx", r=.008)
    box((w, wall - .07, .62), (1.98, .16, .06), trim, "matt", r=.014)
    g = box((w, wall - .03, 1.22), (1.72, .03, 1.12), "#FFFFFF", r=0); g.data.materials[0] = strong("#FF9A36", "#FFC862", 1.5)
    for x in (-.90, 0, .90):
        box((w + x, wall - .06, 1.22), (.07 if x else .04, .07, 1.18), "#2F7D78", "matt", r=.010)
    box((w, wall - .06, 1.82), (1.90, .09, .09), "#2F7D78", "matt", r=.012)
    for i, c in enumerate(("#FF7FA6", "#FFFFFF", "#F7C23E", "#E5483D", "#B78BFF", "#FF9F68")):      # bouquets behind the glass
        x = w - .68 + i * .27 + (.02 if i > 2 else 0)
        lathe((x, wall - .10, .65), [(.045, 0), (.065, .12), (.070, .13), (.05, .13)], ("#F3DFC6", "#4A7A8C")[i % 2], "shiny")
        for q in range(7):
            a = q * 2.4; l = .05 + .05 * (q % 3)
            ball((x + l * math.cos(a), wall - .11 - .01 * (q % 2), .90 + l * math.sin(a) * .9), (.042, .030, .042), c if q % 3 else "#FFF6E0", "matt")
        for q in (-1, 0, 1):
            plate([(-.018, 0), (.018, 0), (.030, .11), (0, .20), (-.030, .11)], .006, "#3E8E5E", "leafy", (x + q * .035, wall - .09, .77), (0, q * 22, 0), r=.003)
    for i in range(11):                                                    # the awning
        sheet(lambda u, v, i=i: (w - 1.045 + (i + u) * .19, wall - .06 - .42 * v, 2.16 - .26 * v - .045 * np.sin(u * math.pi) * (v > .99)), 9, 6, "#F2B33D" if i % 2 else "#FFF3DC", "fabric", thick=.010)
    # the street lamp
    l = X + 1.34
    lathe((l, 1.55, 0), [(.11, 0), (.11, .06), (.06, .12), (.035, .30), (.030, 2.05), (.05, 2.10)], "#2B3350", "metal"); lathe((l, 1.55, 2.12), [(.06, 0), (.13, .24), (.14, .26), (.05, .34), (.02, .42)], "#2B3350", "metal")
    lathe((l, 1.50, 2.13), [(.055, 0), (.118, .23), (.01, .235)], "#FFE3A6", "glow"); light((l, 1.30, 2.18), 16, "#FFC27E", .14)
    light((w, wall - .55, 1.20), 9, "#FFC27E", .4)
    # a wooden crate, where a cat can sit and see everything
    cx, cy = X + SEAT[0], SEAT[1]
    for k in range(3):
        box((cx, cy - .20, .085 + k * .150), (.60, .030, .135), "#B98A4E", "woodx", r=.008)
    for s in (-1, 1):
        box((cx + s * .27, cy - .222, .23), (.055, .022, .45), "#8A5A2B", "wood", r=.006); box((cx + s * .285, cy, .23), (.03, .40, .44), "#A3763F", "woody", r=.006)
    for k in range(3):
        box((cx, cy - .145 + k * .145, .445), (.62, .138, .030), "#C2965A", "woodx", r=.008)
    # the stage of the saddest umbrella: a red cloth, a wooden top, and bulbs
    a, b = X - .245, X + .545
    m, n, yy = (a + b) / 2, b - a, -.255
    box((m, yy, .070), (n - .03, .43, .14), "#4A2A55", "velvet", r=.010); box((m, yy, .135), (n + .02, .48, .030), "#C98F4E", "woodx", r=.012)
    for i in range(7):
        ball((a + .05 + i * (n - .10) / 6, yy - .228, .085), .022, "#FFD88A", "glow")
    for i in range(9):
        cyl((a + .03 + i * (n - .06) / 8, yy - .205, .060), .030, .115, "#6B3A78", "velvet", bevel=.004)
    return {"normal": [light((X - 1.9, -2.7, 2.6), 62, "#FFDDBA", 1.2, aim=(X, 0, .8)), light((X + 2.4, -2.5, 1.6), 26, "#9DB6FF", 1.6, aim=(X, 0, .8)),
                       light((X + 1.7, .9, 2.6), 80, "#FFB070", .6, aim=(X, 0, .8)), light((X - 1.6, .9, 2.4), 60, "#A98CFF", .6, aim=(X, 0, .9))],
            "spot": light((X + .9, -1.9, 2.8), 0, "#FFE2B8", .35, aim=(X + .28, .3, .85))}


locations.SETS["street"] = (STREET, street)


# ------------------------------------------------------------------ what a collector for a good cause wears

def collector(root, body):
    """A yellow raincoat with big buttons, a rain hat, and a badge that looks very official and says nothing."""
    gold, edge, blue = "#FFE03A", "#F0AE14", "#2F6BD8"
    z = np.linspace(.470, .150, 12)
    lie = np.minimum.accumulate(np.array([body(0, v) for v in z])) - .034
    wide = lambda v: .17 + .13 * v ** .7  # noqa: E731
    coat = lambda u, v, lift=0.0: ((u * 2 - 1) * wide(v), np.interp(v, np.linspace(0, 1, 12), lie) + 1.1 * ((u * 2 - 1) * wide(v)) ** 2 - lift, .465 - .300 * v)  # noqa: E731
    put(sheet(coat, 21, 16, gold, "shiny", thick=.018), root, "body")
    put(tube(np.array(coat(np.linspace(0, 1, 15), np.full(15, 1.0), .006)).T, .012, edge, "shiny"), root, "body")
    put(tube(np.array(coat(np.full(12, .5), np.linspace(.10, 1, 12), .016)).T, .006, edge, "shiny"), root, "body")
    for v in (.34, .60, .86):
        x_, y_, z_ = coat(.60, v, .024); put(cyl((float(x_), float(y_), float(z_)), .021, .014, blue, "shiny", rot=(90, 0, 0), bevel=.004), root, "body")
    wardrobe.collar(root, gold, .038)
    x_, y_, z_ = (float(q) for q in coat(.215, .34, .030))                 # the badge: a rosette with a gold star
    b = empty("badge", (x_, y_ - .012, z_), root); b["bone"] = "body"; b.rotation_euler = (math.radians(-8), 0, math.radians(-14))
    for s in (-1, 1):
        put(plate([(-.022, 0), (.022, 0), (.026, -.115), (0, -.092), (-.026, -.115)], .006, "#E5483D", "fabric", (s * .022, .004, -.045), (0, -s * 10, 0), r=.002), b)
    put(plate([((.082 if i % 2 else .070) * math.cos(i * math.pi / 16), (.082 if i % 2 else .070) * math.sin(i * math.pi / 16)) for i in range(32)], .010, "#E5483D", "fabric", (0, 0, 0), r=.004), b)
    put(cyl((0, -.012, 0), .056, .012, "#FFF6E0", "shiny", rot=(90, 0, 0), bevel=.003), b)
    put(plate([((.044 if i % 2 == 0 else .019) * math.sin(i * math.pi / 5), (.044 if i % 2 == 0 else .019) * math.cos(i * math.pi / 5)) for i in range(10)], .008, "#F2B824", "shiny", (0, -.020, 0), r=.003), b)
    h = empty("rainhat", (0, .085, 1.115), root); h["bone"] = "bulb"; h.rotation_euler = (math.radians(-8), math.radians(-6), 0)
    brim = lambda u, v: ((.262 + .135 * v) * np.cos(u * 2 * math.pi), (.262 + (.135 + .07 * np.clip(np.sin(u * 2 * math.pi), 0, 1)) * v) * np.sin(u * 2 * math.pi), .004 - .075 * v ** 1.3)  # noqa: E731
    put(sheet(brim, 61, 7, gold, "shiny", thick=.014), h)
    put(tube(np.array(brim(np.linspace(0, 1, 60, endpoint=False), np.ones(60))).T, .010, edge, "shiny", closed=True), h)
    put(lathe((0, 0, -.004), [(.266, 0), (.264, .05), (.235, .125), (.165, .185), (.07, .212), (.01, .214)], gold, "shiny", n=64), h)
    for i in range(6):                                                     # seams
        a = i * math.pi / 3 + .5
        put(tube([(q * math.cos(a), q * math.sin(a), k) for q, k in ((.268, .0), (.266, .05), (.237, .125), (.167, .185), (.07, .212))], .005, edge, "shiny"), h)
    put(tube([(x, y, .018) for x, y in circle(.270, 60)], .013, blue, "fabric", closed=True), h)


wardrobe.COSTUME["collector"] = collector


# ------------------------------------------------------------------ the umbrella

RED, DARK, CREAM, HIGH, LONG = "#F0483C", "#CF2F33", "#FFF0D2", .74, .50      # HIGH: from its foot to the top, LONG: along one rib
RING, DOWN = 80, 20                                                        # points around and along


def spring(dt, w):
    return 0.0 if dt <= 0 else 1 - math.exp(-.75 * w * dt) * (math.cos(w * dt) + .75 * math.sin(w * dt))


class Umbrella:
    """Closed it is a small person in a red cloak; open it is an umbrella. The cloth is worked out anew for every picture, all it feels is in FEEL."""
    KEYS = dict(yaw=8, look=13, lids=12, brow=9, mouth=9, wail=14, nod=10, tilt=8, open=15, cry=5, full=7, tremble=10, tall=12, up=9, lean=7)

    def __init__(self):
        me = bpy.data.meshes.new("canopy")
        me.from_pydata([(0, 0, 0)] * (RING * DOWN), [], [(i * RING + j, (i + 1) * RING + j, (i + 1) * RING + (j + 1) % RING, i * RING + (j + 1) % RING) for i in range(DOWN - 1) for j in range(RING)])
        self.cloth = add(me, RED, "shiny", name="canopy")
        for c in (DARK, CREAM):
            me.materials.append(paint(c, "shiny"))
        for k, f in enumerate(me.polygons):
            i, j = divmod(k, RING)
            f.material_index = 2 if i >= DOWN - 2 else (j // (RING // 8)) % 2
        m = self.cloth.modifiers.new("thick", "SOLIDIFY"); m.thickness, m.offset = .010, 0
        self.tips = [ball((0, 0, 0), .014, "#F2B824", "shiny") for _ in range(8)]
        wood, x = "#E0A458", [(0, 0, HIGH), (0, 0, .20), (0, 0, .10), (.006, 0, .048), (.034, 0, .020), (.072, 0, .022), (.094, 0, .052), (.096, 0, .078)]
        self.stick = tube(x[:2], .012, "#DDE3EC", "metal", smooth=False); self.hook = tube(x[1:], .024, wood, "shiny")
        self.top = [cyl((0, 0, HIGH + .030), .012, .075, "#F2B824", "shiny"), lathe((0, 0, HIGH - .012), [(.040, 0), (.030, .018), (.010, .026)], "#F2B824", "shiny")]
        self.patch = holder("patch", [plate([(-.032, -.030), (.032, -.034), (.034, .030), (-.030, .034)], .004, "#4FA3D9", "fabric", r=.002), *[box((x_, -.005, z_), (.005 if abs(z_) > .03 else .016, .003, .016 if abs(z_) > .03 else .005), "#FFF6E0", r=0) for x_, z_ in ((-.015, .034), (.015, .034), (-.015, -.034), (.015, -.034), (-.034, .012), (-.034, -.012), (.035, .012), (.035, -.012))]])
        self.eyes = []
        for s in (-1, 1):
            e = holder("eye", [ball((0, 0, 0), .072, "#FFFFFF", "shiny")])
            p = holder("pupil", [ball((0, -.052, 0), (.041, .024, .045), "#241A3A", "shiny"), ball((-.013, -.0735, .016), (.014, .005, .016), "#FFFFFF", "glow"), ball((.015, -.0735, -.015), (.007, .004, .008), "#FFFFFF", "glow")]); p.parent = e
            a = np.linspace(0, math.pi / 2, 10)
            lid = lathe((0, 0, 0), [(.0780 * math.cos(q), .0780 * math.sin(q)) for q in a[:-1]] + [(.002, .0780)], "#B9252B", "shiny"); lid.parent = e
            tube([(x_, y_, .001) for x_, y_ in circle(.0785, 40)], .0048, "#5A0F1E", closed=True).parent = lid
            brow = holder("brow", [tube([(-.052, 0, -.008), (0, -.006, .008), (.052, 0, -.008)], .012, "#5A0F1E", "matt")]); brow.parent = e; brow.location = (0, -.054, .094)
            well = ball((0, 0, 0), (.046, .020, .016), "#8FD9FF", "shiny"); well.parent = e          # a tear that is not quite ready
            self.eyes.append((e, p, lid, brow, well, s))
        self.line = bits.Cable(.0095, "#5A0F1E", 16); self.hole = ball((0, 0, 0), 1, "#4A0A18", "matt"); self.tongue = ball((0, 0, 0), 1, "#FF6E8C", "shiny")
        self.root = holder("umbrella", [self.cloth, *self.tips, self.stick, self.hook, *self.top, self.patch, *[e[0] for e in self.eyes], self.line.o, self.hole, self.tongue])

    def get(self, k, t):
        v = None
        for t0, b in FEEL:
            if t < t0 - 1e-6:
                break
            if k in b:
                to = np.atleast_1d(np.array(b[k], float))
                s = 1.0 if v is None or any(abs(t0 - q) < .02 for q in self.cuts) else spring(t - t0, self.KEYS[k] * b.get("speed", 1))
                v = to if v is None else v * (1 - s) + to * s
        return np.zeros(2) if v is None else v

    def shape(self, o, full, t, gust):
        """Radius and height along a rib, for a canopy that is open by o."""
        s = np.linspace(0, 1, 60)
        a = np.interp(s, (0, .10, .30, .72, 1), (88, 62, 29, 15, 27)) * (1 - o) + np.interp(s, (0, .3, .7, 1), (89, 76, 53, 34)) * o
        a = np.radians(a)
        r, z = np.r_[0, np.cumsum(np.sin(a[1:]) * LONG / 59)], -np.r_[0, np.cumsum(np.cos(a[1:]) * LONG / 59)]
        r = r + .085 * full * np.sin(np.pi * np.clip(s * 1.05 - .10, 0, 1)) ** 1.2
        return s, r, z

    def lay(self, t, cuts, place=None, cry=True):
        """Put it where FEEL says, or at `place`, a matrix. Returns the matrix of its foot."""
        self.cuts = cuts
        g = lambda k: float(self.get(k, t)[0])  # noqa: E731
        o, full, trem, tall, wail = g("open"), max(0, g("full")), g("tremble"), g("tall"), max(0, g("wail"))
        tall *= 1 + .012 * math.sin(t * 3.0)
        if place is None:
            lean = g("lean")                                               # Miso pushes it aside like a curtain
            at = O + FOOT + Vector((-.06 * lean + .004 * trem * math.sin(t * 53), 0, g("up")))
            R = Matrix.Rotation(math.radians(g("yaw") + 2 * math.sin(t * 1.7)), 4, "Z") @ Matrix.Rotation(math.radians(g("tilt") + 1.8 * math.sin(t * 1.9 + 1) + 1.2 * trem * math.sin(t * 41)), 4, "Y") @ Matrix.Rotation(math.radians(g("nod") * .6 + 1.5 * math.sin(t * 2.3)), 4, "X")
            R = Matrix.Rotation(math.radians(-27 * lean), 4, "Y") @ R
            M = Matrix.Translation(at) @ R @ Matrix.Diagonal((1 / math.sqrt(tall), 1 / math.sqrt(tall), tall, 1))
        else:
            M = place
        at, q, k = M.decompose()
        self.root.rotation_mode = "QUATERNION"; self.root.location, self.root.rotation_quaternion, self.root.scale = at, q, k
        # the cloth
        s, r, z = self.shape(o, full, t, 0)
        u = np.linspace(.012, 1, DOWN)
        th = np.linspace(0, 2 * math.pi, RING, endpoint=False) - math.pi / 2 - math.pi / 8
        fold = np.sin(4 * (th + math.pi / 2 + math.pi / 8)) ** 2           # 0 on a rib, 1 between two
        dry = 1 - min(1, full)
        deep = (.20 * (1 - min(1, max(0, o))) * (.35 + .65 * dry) + .05 * o)
        R_ = np.interp(u, s, r)[:, None] * (1 - deep * fold[None] * u[:, None] ** .7)
        flap = .012 * math.sin(t * 6) + .008 * trem * math.sin(t * 47)
        R_ = R_ * (1 + flap * u[:, None] ** 2 * np.sin(2 * th + t * 2)[None])
        Z = np.interp(u, s, z)[:, None] + .050 * fold[None] * u[:, None] ** 5
        v = np.stack([R_ * np.cos(th)[None], R_ * np.sin(th)[None], Z + HIGH], -1)
        self.cloth.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); self.cloth.data.update()
        for i, b in enumerate(self.tips):
            b.location = v[-1, i * RING // 8]
        front = lambda x, h: -math.sqrt(max(float(np.interp(h, s, r)) ** 2 * (1 - deep * h ** .7 * .9) ** 2 - x * x, 1e-5))  # noqa: E731
        side = lambda h: HIGH + float(np.interp(h, s, z))  # noqa: E731
        a = math.radians(-34); rr = float(np.interp(.80, s, r)) * .93
        self.patch.location, self.patch.rotation_euler = (rr * math.cos(a), rr * math.sin(a), side(.80)), (math.radians(-12 - 38 * o), 0, math.radians(56))
        # the face
        look, lids, brow = self.get("look", t), g("lids"), g("brow")
        lids = max(lids, stage.blink(t, [1.34, 3.9, 7.1, 9.8, 13.0, 15.1, 24.9, 26.0, 29.1, 32.5]) * (lids < .6))
        wob = (.16 * math.sin(t * 13) * (.3 + trem), .12 * math.sin(t * 17 + 1) * (.3 + trem))
        up, he = .030 * o + .02 * full, .26 + .20 * min(1.1, o)            # open, the face sits lower, or nobody would see it from the front
        for e, p, lid, br, well, sg in self.eyes:
            e.location = (sg * (.083 + .012 * o), front(.083 + .012 * o, he) + .006, side(he) + up); e.scale = (1.10 + .12 * o,) * 3
            p.rotation_euler = (math.radians(26 * (look[1] + wob[1])), 0, math.radians(30 * (look[0] + wob[0])))
            lid.rotation_euler = (math.radians(-60 + 138 * min(1, max(0, lids)) + 12 * max(0, brow)), math.radians(sg * 20 * max(0, -brow) * (1 - lids)), 0)
            br.rotation_euler = (0, math.radians(-sg * 26 * brow), 0); br.location.z = .098 + .012 * max(0, -brow) - .030 * lids - .014 * max(0, brow)
            k = min(1.2, max(0, self.get("cry", t)[0])) if cry else 0
            well.location, well.scale = (sg * .012, -.052, -.046), (max(.01, k * (1 + .12 * math.sin(t * 9 + sg))),) * 3
        smile, h = g("mouth"), .57 + .17 * min(1.1, o)
        x = np.linspace(-1, 1, 7)
        wide, y0, z0 = .050 + .012 * smile + .020 * o, front(0, h) - .010 - .030 * o, side(h) + .012 * o
        bend = (.024 + .012 * o) * smile * (1 - x * x) * -1 + .004 * trem * np.sin(x * 9 + t * 40)
        self.line.lay([(q * wide, front(q * wide, h) - .010 - .030 * o, z0 + b) for q, b in zip(x, bend)] if wail < .2 else [(0, .1, z0 + .001 * i) for i in range(7)])
        w = max(.001, wail) if wail >= .2 else .001
        self.hole.location, self.hole.scale = (0, y0 + .006, z0), (.030 + .020 * w if w > .01 else .001, .016 if w > .01 else .001, .008 + .046 * w if w > .01 else .001)
        self.tongue.location, self.tongue.scale = (0, y0 - .002, z0 - .024 * w), (.026 * w, .012, .016 * w)
        self.M, self.o, self.r, self.z, self.s, self.deep = M, o, r, z, s, deep
        return M

    def pushed(self, t, c, cuts):
        """In the stopped time it does not move by itself; only Miso pushes it aside, like a curtain."""
        lean = float(self.get("lean", t)[0])
        self.lay(c, cuts)
        foot = O + FOOT
        return self.lay(c, cuts, Matrix.Translation(foot + Vector((-.07 * lean, 0, 0))) @ Matrix.Rotation(math.radians(-27 * lean), 4, "Y") @ Matrix.Translation(-foot) @ self.M)

    def eye(self, s):
        """The outer lower corner of an eye, in the world."""
        return self.M @ (self.eyes[0 if s < 0 else 1][0].location + Vector((s * .052, -.045, -.040)))

    def skin(self, x, h):
        """A point on the front of the cloth: how far across, and how far down a rib."""
        r = float(np.interp(h, self.s, self.r)) * (1 - self.deep * h ** .7 * .9)
        return self.M @ Vector((x, -math.sqrt(max(r * r - x * x, 1e-5)) - .010, HIGH + float(np.interp(h, self.s, self.z))))


# ------------------------------------------------------------------ water, and small things

class Water:
    """Many drops with one mesh. `put` lays them one after the other, `done` hides the rest."""

    def __init__(self, n, colour="#7CCBFF"):
        self.o = [ball((0, 0, 0), 1, colour, "shiny")]
        for _ in range(n - 1):
            q = self.o[0].copy(); bpy.context.scene.collection.objects.link(q); self.o.append(q)
        b = next(x for x in paint(colour, "shiny").node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (.20, .55, 1, 1), .35
        for o in self.o:
            o.rotation_mode, o.visible_shadow = "QUATERNION", False
        self.i, self.clear = 0, []                                         # clear: (middle, radius) of what no drop may hide

    def put(self, p, r, v=(0, 0, -1), long=1.35):
        if self.i < len(self.o) and all((Vector(p) - q).length > k for q, k in self.clear):
            o = self.o[self.i]; self.i += 1
            o.location, o.scale = p, (r, r, r * long)
            o.rotation_quaternion = Vector(v).to_track_quat("Z", "Y")
            o.hide_render = False

    def done(self):
        for o in self.o[self.i:]:
            o.hide_render = True
        self.i = 0


GRAVITY = 3.4                                                              # slower than life, so that tears can be seen


def thrown(p, v, a, g=GRAVITY):
    """Where a drop is after `a` seconds, and which way it goes."""
    return Vector(p) + Vector(v) * a - Vector((0, 0, g * a * a / 2)), Vector(v) - Vector((0, 0, g * a))


def donation():
    """A box for coins. It says FOR, and then there is an empty plate."""
    w, h, d = .285, .255, .17
    e = holder("donation", [box((0, 0, h / 2), (w, d, h), "#2F6BD8", "shiny", r=.018), box((0, 0, h), (w + .018, d + .018, .028), "#1F4CA8", "shiny", r=.010), box((0, 0, h + .012), (.110, .020, .010), "#101426", "matt", r=.003),
                            text("FOR:", (0, -d / 2 - .004, h * .715), .088, "#FFF6E0", "soft", depth=.004), box((0, -d / 2 - .001, h * .315), (w * .86, .010, h * .36), "#F2B824", "shiny", r=.006), box((0, -d / 2 - .006, h * .315), (w * .80, .008, h * .28), "#FFFFFF", "soft", r=.003)])
    return e


def bottle():
    """A spray bottle. Its label tells the truth: TEARS."""
    return holder("bottle", [lathe((0, 0, 0), [(.066, 0), (.078, .012), (.078, .130), (.050, .175), (.030, .190), (.030, .205)], "#5FC3FF", "shiny"), cyl((0, 0, .215), .036, .030, "#FFFFFF", "shiny"), box((-.012, 0, .252), (.120, .046, .050), "#FFFFFF", "shiny", r=.012), cyl((-.082, 0, .258), .015, .030, "#E5483D", "shiny", rot=(0, 90, 0), bevel=.004),
                             box((-.050, 0, .210), (.016, .026, .066), "#E5483D", "shiny", r=.006, rot=(0, 22, 0)), box((0, -.074, .070), (.128, .012, .070), "#FFFFFF", "soft", r=.008), text("TEARS", (0, -.082, .070), .0375, "#1F4CA8", "soft", depth=.002)])


def hanky():
    return holder("hanky", [sheet(lambda u, v: ((u - .5) * (.05 + .15 * v), .018 * np.sin(u * 14) * v, -.165 * v - .02 * np.cos(u * 9) * v), 17, 9, "#FFFFFF", "fabric", thick=.006), tube([((u - .5) * .20, .018 * math.sin(u * 14) - .004, -.165 - .02 * math.cos(u * 9)) for u in np.linspace(0, 1, 17)], .0045, "#5FA8E8")])


def heart(size=1.0, colour="#FF3B5C", y=.014):
    a, k = np.linspace(0, 2 * math.pi, 40, endpoint=False), .0046 * size
    return plate([(k * 16 * math.sin(q) ** 3, k * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))) for q in a], y, colour, "soft", r=.0015 * size)


def page():
    """The place that Pip looked up: a house with a heart. No name, for it could be yours."""
    h = heart(.32, "#E5264A", .001); h.location = (0, -.0175, -.030)
    return [box((0, -.0118, 0), (.0785, .0024, .1585), "#E4F6FF", "lit", r=.008), box((0, -.0142, -.030), (.056, .002, .058), "#FFC24D", "lit", r=.003), plate([(-.037, 0), (0, .036), (.037, 0)], .002, "#2F8B7E", "lit", (0, -.0146, -.002), r=.0006), h,
            cyl((.020, -.0150, .054), .0105, .002, "#35B36A", "lit", rot=(90, 0, 0), bevel=0), tube([(.0155, -.0168, .054), (.019, -.0168, .050), (.0255, -.0168, .058)], .0014, "#FFFFFF", "lit", smooth=False)]


def things():
    def street_():
        th = dict(umbrella=Umbrella(), water=Water(150), box=donation(), bottle=bottle(), hanky=hanky(), coins=[stage.coin() for _ in range(5)], page=page(), hearts=[holder("heart", [heart(1.0 + .25 * (i % 3), ("#FF3B5C", "#FF7FA6", "#FF5A4E")[i % 3])]) for i in range(9)],
                  puddle=cyl((0, 0, 0), 1, .006, "#8FC4F0", "glass"), blob=[ball((0, 0, 0), 1, "#7CCBFF", "shiny") for _ in range(7)])
        th["glow"] = light((STREET - 1.3, -2.0, 1.9), 0, "#7FA8FF", .6, aim=(STREET, 0, .8))
        return th
    return {"street": street_}


# ------------------------------------------------------------------ what moves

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


def wing(x, side, to, k=1.0, drop=.05):
    """One of Pip's wings to a point in the world; k 0 leaves it where show.py put it."""
    s = 1 if side == "L" else -1
    a, b = np.array((s * .262, -.015, .625)), np.array(x.arm.matrix_basis.inverted() @ Vector(to))
    p = np.array([a, a * .5 + b * .5 + (s * .035, -.02, -drop), b])
    x.tip[side] = x.reach(f"wing.{side}", x.tip[side] * (1 - k) + rig.resample(p, 3) * k, under=(-1, .2, 0) if s > 0 else (1, 0, 0))
    return x.arm.matrix_basis @ Vector(x.tip[side][-1])


SHOULDER = (.12, -.05, .44)
HIDDEN = [(.13, .03, .44), (.36, .16, .36), (.56, .20, .50), (.63, .14, .68), (.64, .06, .80)]       # behind the umbrella, where nobody looks
DAB = [(-.12, -.05, .44), (-.38, -.20, .34), (-.46, -.42, .44), (-.36, -.48, .62), (-.24, -.42, .70)]
SHOWS = [SHOULDER, (.26, -.24, .32), (.40, -.42, .38), (.50, -.52, .52), (.46, -.50, .66)]
WHISPER = [SHOULDER, (.34, -.22, .32), (.44, -.44, .42), (.36, -.52, .58), (.24, -.48, .68)]
COVER = [SHOULDER, (.34, -.26, .30), (.66, -.50, .25), (.90, -.585, .235), (1.13, -.575, .225)]           # across the empty plate
HEART = [SHOULDER, (.33, -.17, .32), (.34, -.37, .38), (.17, -.43, .43), (.04, -.41, .43)]                      # on his own heart, clear of the stage and of Pip
SQUEEZE = [SHOULDER, (.30, -.20, .36), (.36, -.38, .48), (.30, -.44, .66), (.24, -.42, .78)]
LOOKOUT = Vector((-.01, .17, .795))


def act(t, c, show):
    th, G = show.th, type("G", (), CUT)
    x, pip, miso = show.x["otto"], show.x["pip"], show.x["miso"]
    S, E = show.S, show.E
    at = lambda who, p: who.arm.matrix_basis @ Vector(p)  # noqa: E731
    W = lambda k, q: S(k) + q * (E(k) - S(k))  # noqa: E731
    um, water, phone = th["umbrella"], th["water"], th["pip_phone"]
    bits.away(th["otto_phone"])
    frozen = G.FREEZE <= t < G.GO
    # stopped time is blue all over, and only Miso keeps the warm light
    k = min(1, max(0, (t - G.FREEZE) / .14)) * (t < G.GO)
    v = bpy.context.scene.view_settings
    v.use_white_balance, v.white_balance_temperature, v.white_balance_tint = k > 0, 6500 - 2900 * k, 10
    th["glow"].data.energy = 34 * k

    # ---- the umbrella; at the end Pip holds it
    if t >= G.LAST:
        d = t - G.LAST
        k = pop(t, G.LAST + .10, .55)
        hand = at(pip, (-.36, -.20, .78)).lerp(at(pip, (-.36, -.22, .92)), k)
        wing(pip, "R", hand, 1, drop=-.02)
        lean = -22 * k - 1.5 * math.sin(t * 2.0)
        size = 1.30
        R = Matrix.Rotation(math.radians(-4), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "Y") @ Matrix.Rotation(math.radians(21), 4, "X")
        M = Matrix.Translation(hand + Vector((0, -.035, 0))) @ R @ Matrix.Scale(size, 4) @ Matrix.Translation((0, 0, -.14 + .010 * math.sin(t * 9) * math.exp(-d * 2)))
        um.lay(c, show.cuts, M)
        um.hook.rotation_euler = (0, 0, -math.pi / 2)                       # its handle looks at us, or it would hide a face
    else:
        um.hook.rotation_euler = (0, 0, 0)
        (um.pushed if frozen and t >= G.REVEAL else um.lay)(*((t, c) if frozen and t >= G.REVEAL else (c,)), show.cuts)
    here = not G.WET <= t < G.LAST
    for o in (um.root, *um.root.children_recursive):
        o.hide_render = not here

    water.clear = [(at(miso, (0, -.35, .85)), .36)] if G.KIND <= t < G.GO else [(O + LOOKOUT + Vector((.03, -.12, .10)), .19), (at(miso, (0, -.35, .85)), .30)] if G.REVEAL <= t < G.KIND else []
    # ---- the tears: out of the eyes, down the cloth, off the rim
    cry = float(um.get("cry", c)[0]) if here else 0
    if cry > .05 and c < G.SNEEZE:
        for s in (-1, 1):
            for i in range(4):
                a = (c * .62 + i / 4 + .13 * (s > 0)) % 1
                r = (.0125 + .0055 * math.sin(i * 2.1 + 1)) * min(1.2, cry) * min(1, a * 8)
                if a < .58:
                    h = .44 + .54 * (a / .58) ** 1.5
                    water.put(um.skin(s * (.100 + .055 * a + .010 * math.sin(a * 16 + i)), h), r, (0, -.1, -1), 1.5)
                else:
                    e = um.skin(s * .137, .98); f = (a - .58) / .62
                    p, q = thrown(e, (s * .02, -.05, 0), f, 6)
                    if p.z > .165:
                        water.put(p, r, q, 1.7)
    # big sobs fly to both sides
    for a0, a1 in ((.72, 1.15), (W("a1", .42), E("a1")), (E("b1", -.15), E("b1", .3)), (G.RAIN, G.RAIN + .30), (G.SOB, G.FREEZE)):
        n = int((a1 - a0) / .050)
        for i in range(n):
            d = c - a0 - i * .050
            if 0 < d < .80 and c >= max([q for q in show.cuts if q <= a0 + .02], default=0) and here:
                j, s = rand("sob", round(a0, 2), i), 1 if i % 2 else -1
                p, q = thrown(um.eye(s), (s * (.16 if s < 0 else .30) + s * .30 * j.random(), (-.15 - .35 * j.random()) * (2.6 if i % 5 == 0 else 1), .80 + .45 * j.random()), d)
                if p.z > .03:
                    water.put(p, .016 + .015 * j.random(), q, 1.5)
    # and here is where they come from: pst, pst, over its head
    nozzle = O + LOOKOUT + Vector((.0, -.02, .262))
    for a0, a1 in ((W("g1", .30), G.FREEZE),):
        for i in range(int((a1 - a0) / .016)):
            d, j = c - a0 - i * .016, rand("spray", i)
            if 0 < d < .52 and here and not (G.REVEAL <= t < G.GO and i % 3):
                s = 1 if i % 2 else -1
                goal = O + Vector((s * (.07 + .05 * j.random()), -.37 - .05 * j.random(), .72 + .08 * j.random()))
                v0 = (goal - nozzle) / .52 + Vector((0, 0, GRAVITY * .52 / 2))
                p, q = thrown(nozzle, v0, d)
                water.put(p, .011 + .009 * j.random(), q, 1.5)

    # ---- the box for coins
    jump = 0
    if G.COINS <= t < G.WHO:
        k = pop(t, G.COINS, .28)
        shake = math.sin(t * 34) * (S("e1") < t < E("e1", .1))
        at_ = at(x, (.06, -.60, .08 + .05 * k + .020 * abs(shake)))
        bits.put(th["box"], at_, (-5, 5 * shake, 4), 1.06)
    else:
        bits.put(th["box"], O + BOX, (0, 0, 4), 1.0)
    for i, o in enumerate(th["coins"]):
        bits.away(o)
        if S("e1", .05) < t < G.WHO:                                       # they can hardly wait
            d = (t - S("e1", .05) - i * .16)
            if 0 < d % .62 < .55 and d > 0 and t < E("e1", .55):
                f = (d % .62) / .55; j = rand("coin", i, int(d / .62))
                bits.put(o, at(x, (.06, -.60, .38)) + Vector(((.10 + .26 * j.random()) * (1 if i % 2 else -1) * f, -.03 * f, .22 * 4 * f * (1 - f) * (.6 + .4 * j.random()))), (0, 720 * f, 30), 1.15)
    coin = th["coins"][0]

    # ---- Otto's arms
    if t < G.COINS or G.SOB <= t < G.GO:
        dab = .030 * math.sin(c * 9)
        p = steer(x, "arm6", DAB, 1, ((0, 0, -1), (0, 0, -1)), wave=(.02 * math.sin(c * 5), 0, dab))
        bits.put(th["hanky"], at(x, p[-1]) + Vector((.005, -.030, .020)), (0, 8 * math.sin(c * 5), -12), 1.0)
    else:
        bits.away(th["hanky"])
    if G.SHOW <= t < G.WHY:
        steer(x, "arm1", SHOWS, pop(t, G.SHOW + .05, .35), wave=(.03 * math.sin(t * 6), 0, .03 * math.sin(t * 5)))
    elif G.SECRET <= t < G.HELP:
        steer(x, "arm1", WHISPER, 1, wave=(.01 * math.sin(t * 5), 0, .015 * math.sin(t * 7)))
    elif G.SOB <= t < G.GO:
        steer(x, "arm1", COVER, pop(c, G.SOB + .08, .35), ((0, 0, -1), (0, 1, 0)), wave=(.02 * math.sin(c * 6), 0, .015 * math.sin(c * 5)))
    elif t >= G.LAST:
        steer(x, "arm1", HEART, 1, wave=(0, 0, .010 * math.sin(t * 4)))
    bot = th["bottle"]
    if G.SHOW <= t < G.WHY or G.SOB <= t < G.GO:
        pump = .012 * max(0, math.sin(c * 15)) * (c > W("g1", .30))
        low = Vector((.05, 0, -.20)) * (1 - pop(c, G.SOB + .15, .4))
        steer(x, "arm2", np.array(HIDDEN) + np.linspace(0, 1, 5)[:, None] * np.array(low), 1, ((0, 0, -1), (0, -1, 0)))
        bits.put(bot, O + LOOKOUT + Vector((0, 0, pump)) + low, (0, 0, 90), 1.0)
        if frozen and t >= G.REVEAL:                                       # its label looks at us
            bits.put(bot, O + LOOKOUT, (0, 0, 28), 1.36)
    elif G.PUMP <= t < G.WET:
        k = 1 - pop(t, G.SNEEZE, .25) * .55
        sq = max(0, math.sin((t - G.PUMP - .05) * 15.7)) * (t < G.PUMP + .95)
        p = steer(x, "arm1", SQUEEZE, k, wave=(0, 0, .03 * sq))
        hold = at(x, p[-1])
        fall = max(0, t - G.SNEEZE - .15)
        q = hold + Vector((.03, -.05, -.10 - 2.4 * fall * fall))
        bits.put(bot, q if q.z > -.3 else (0, 0, -9), (8 * sq + 300 * fall, -6 * sq, 168), .95)
        if 0 < sq and t < G.PUMP + .5:                                     # one last drop, and it goes nowhere
            water.put(hold + Vector((.115, -.06, .14)), .012, (1, 0, -.4))
    else:
        bits.away(bot)

    # ---- Pip's coin: it hangs in the air for as long as time stands still
    slot = O + BOX + Vector((0, 0, .27))
    if G.WIDE <= t < G.GO:
        d = c - (G.FREEZE - .16)
        high = slot + Vector((.03, -.02, .19))
        wing(pip, "R", high + Vector((.075, .01, .015)), 1)
        bits.put(coin, high - Vector((0, 0, .5 * 4.0 * max(0, d) ** 2 + .02 * (d > 0))), (0, 20 if d < 0 else 38, 12), 1.25)
    elif G.GO <= t < G.GIVE:
        k = pop(t, G.GO + .10, .26)
        palm = at(pip, (-.14, -.44, .66))
        wing(pip, "R", palm, 1)
        bits.put(coin, palm + Vector((.01, -.05, .055)) - Vector((0, 0, .34)) * (1 - k) + Vector((0, 0, .008 * math.sin(t * 4))), (0, 360 * k + 8 * math.sin(t * 3), 10), 1.35)
    elif G.GIVE <= t < G.PUMP:
        here_ = O + Vector((.265, -.62, .84 + .006 * math.sin(t * 2.3)))
        k = pop(t, G.GIVE - .05, .30)
        bits.put(phone, here_ - Vector((0, 0, .25)) * (1 - k), (-5, 3 * math.sin(t * 1.7), 6), 2.15)
        th["shine"].location = here_ + Vector((.02, -.16, .02))
        wing(pip, "R", here_ + Vector((.085, .035, -.12)), 1)
        for i in range(3):                                                 # three coins go in
            d = (t - S("j2", .30) - i * .24) / .34
            if 0 <= d < 1:
                a, b = at(pip, (-.02, -.50, .40)), here_ + Vector((0, -.05, -.06))
                bits.put(th["coins"][i], a.lerp(b, d) + Vector((0, -.05, .05 * math.sin(math.pi * d))), (0, 500 * d, 10), 1.25 * (1 - .5 * d * d))
    for i, o in enumerate(th["hearts"]):                                   # and hearts come out
        d = t - S("j2", .58) - i * .115
        if G.GIVE <= t < G.PUMP and d > 0:
            j = rand("heart", i)
            p = O + Vector((.265 + (j.random() - .62) * .44 * min(1, d * 1.6) + .03 * math.sin(d * 5 + i), -.60 + .05 * (i % 3), 1.06 + .46 * d))
            bits.put(o, p, (0, 14 * math.sin(d * 4 + i), 8), max(.01, pop(d, 0, .25)) * .52 * min(1, max(.01, (1.35 - d) / .3)))
        else:
            bits.away(o)
    if not G.GIVE <= t < G.PUMP:
        bits.away(phone, th["shine"])
    for o in th["page"]:
        o.parent = phone

    # ---- Miso: a paw that pushes the umbrella aside, and one that touches a tear
    if G.REVEAL <= t < G.KIND:
        k = pop(t, G.ASIDE - .22, .25)
        goal = np.array(miso.arm.matrix_basis.inverted() @ (um.M @ Vector((.15, -.02, .50))))
        rest = np.array([(-.090, -.115, .42), (-.086, -.150, .27), (-.082, -.185, .12), (-.082, -.235, .035)])
        push = np.array([rest[0], rest[0] * .6 + goal * .4 + (-.02, -.05, -.05), rest[0] * .25 + goal * .75 + (0, -.05, -.02), goal])
        miso.reach("leg.R", rest * (1 - k) + push * k, under=((0, 1, 0), (-1, .2, 0)))
    else:
        miso.reach("leg.R", [(-.090, -.115, .42), (-.086, -.150, .27), (-.082, -.185, .12), (-.082, -.235, .035)], under=((0, 1, 0), (0, 1, 0)))

    # ---- the great sneeze
    d = t - G.SNEEZE
    face = at(x, (.0, -.30, .80))
    mouth = O + Vector((-.06, -.36, .74))
    for i, o in enumerate(th["blob"]):
        f = (d - .02 - i * .018) / .20
        if 0 < f < 1:
            j = rand("blob", i)
            p = mouth.lerp(face + Vector(((j.random() - .5) * .30, 0, (j.random() - .5) * .34)), f) + Vector((0, 0, .06 * math.sin(math.pi * f)))
            g = (.075 + .035 * j.random()) * (.55 + .6 * f)
            bits.put(o, p); o.scale = (g * 1.5, g, g * .85)
        else:
            bits.away(o)
    if 0 < d and t < G.WET:
        for i in range(84):
            j = rand("sneeze", i)
            if i < 40:                                                     # with the sneeze
                a = d - .25 * j.random()
                p, q = thrown(mouth, (-1.5 - 1.5 * j.random(), -.25 + .45 * j.random(), .15 + 1.3 * j.random()), a, 5)
                hit = p.x < face.x - .30 + .5 * j.random() and i % 2
                if a > 0 and p.z > .03 and not hit:
                    water.put(p, .012 + .018 * j.random(), q, 1.8)
            else:                                                          # and back from his face
                a = d - .20 - .30 * j.random()
                n = 2 * math.pi * j.random()
                p, q = thrown(face + Vector((.12 * math.cos(n), 0, .18 * math.sin(n))), (1.0 * math.cos(n), -.5 * j.random(), .5 + 1.0 * math.sin(n)), a, 5)
                if a > 0 and p.z > .03:
                    water.put(p, .010 + .017 * j.random(), q, 1.5)
    # ---- wet: his own hat rains
    if t > G.SNEEZE + .45:
        for i in range(12):
            n = 2 * math.pi * (i / 12) + .2
            a = (t * (.8 + .25 * math.sin(i * 5)) + i * .37) % 1
            rim = bits.on(x, "bulb", (.390 * math.cos(n), .085 + .395 * math.sin(n), 1.03))
            if math.sin(n) > .5 or t >= G.LAST + 1.4 and i % 3:
                continue
            p, q = (rim + Vector((0, 0, -.012 * a * 3)), (0, 0, -1)) if a < .3 else thrown(rim, (0, 0, 0), (a - .3) * .9, 6)
            if p.z > .03:
                water.put(p, .017 * min(1, .3 + a * 2.5), q, 1.6)
        k = min(1, (t - G.SNEEZE - .4) / 1.5)
        th["puddle"].location, th["puddle"].scale = at(x, (0, -.15, 0)) * 1 + Vector((0, 0, .006 - at(x, (0, 0, 0)).z)), (.30 + .36 * k, .22 + .26 * k, 1)
    else:
        bits.away(th["puddle"])
    if t >= G.WET:                                                         # and now the tears are his
        for s in (-1, 1):
            for i in range(3):
                a = (t * .55 + i / 3 + .2 * (s > 0)) % 1
                fade = 1 if t < G.LAST + 1.2 else max(0, 1 - (t - G.LAST - 1.2) / .4)
                px, pz = s * (.185 + .035 * a + .008 * math.sin(a * 14 + i)), .605 - .135 * a
                if fade > 0:
                    water.put(bits.on(x, "head", (px, wardrobe.front(px, pz) - .006, pz)), .0155 * min(1, a * 6) * min(1, (1 - a) * 6 + .1) * fade, (0, 0, -1), 1.5)
    # ---- and then it really rains
    if t >= G.WET:
        top = um.M @ Vector((0, 0, HIGH)) if here else None
        for i in range(74):
            j = rand("rain", i)
            per = .62 + .2 * j.random()
            a = (t / per + j.random()) % 1
            px, py, r = STREET - 1.35 + 1.9 * ((j.random() + .618 * int(t / per + i)) % 1), -.95 + 1.9 * j.random(), .0065 + .003 * j.random()
            z = 2.35 - 2.35 * a
            if top and math.hypot(px - top.x, py - top.y) < .50 and z < top.z - .05:
                if z > top.z - .30:                                        # it drums on the cloth
                    water.put(Vector((px, py - .02, top.z - .02)), r * 1.5, (px - top.x, -.2, .6), 1.2)
                continue
            water.put((px, py, z), r, (.02, 0, -1), 9)
    water.done()


