"""Season 1, episode 4, "The Menu That Ate My Money": the cafe's new menu sniffs at Pip's phone, and it is hungry for more than lunch.

How the trick comes out: Pip reads the address, and Miso says what the code is: a sticker. Pip peels it off, it lands on Otto's forehead, and
the hungry menu simply follows its sticker. The menu is a silent fourth character, see `Menu` and MENU. Run it with show.py.
"""

import math

import bmesh
import bpy
import numpy as np

import bits
import locations
import rig
import stage
import trio
import wardrobe
from kit import add, ball, box, circle, cyl, gradient, lathe, light, paint, plate, sheet, text, tube
from mathutils import Matrix, Vector
from stage import holder, pop

PAUSES = {"a1": .95, "b1": .45, "c1": 1.05, "d1": .45, "e1": .70, "e2": .30, "f1": .65, "g1": .75, "h1": 1.55, "h2": .50, "i1": .85, "j1": .70}
MOVES = ("otto_phone", "pip_phone")                                        # Otto needs no phone here, and Pip's is moved by `act`
CAFE = 200.0
OZ, PIP, CAT = (-.64, .16, 0), (.47, .10, 0), (.0, .64, .455, 0)
TABLE, TOP = (.0, -.28), .402                                              # the round table in front, and how high it is
SPOT = (.0, -.33)                                                          # where the menu stands on it
JAR = (-.275, -.20)                                                        # Otto's tips
WORDS = (.056, .34, .84)                                                      # "Oz... eats... money?": where each word starts in the recorded line
CUT, MENU = {}, []


def script(S, E):
    c = CUT
    W = lambda k, f: S(k) + (E(k) - S(k)) * f  # noqa: E731
    c |= dict(WAITER=S("b1", -.24), SCAN=S("c1", -.92), OPEN=S("c1", -.42), CHEESE=S("d1", -.24), SNAP=W("d1", .62), READ=S("e1", -.34), ADDR=S("e2", -.16), FRENCH=S("f1", -.28), WINK=S("g1", -.34), PEEL=W("g1", .60), RIP=W("g1", .78), OFF=E("g1", .22),
              HUNGRY=S("h1", -.98), SPLAT=S("h1", -.55), TURN=S("h1", -.30), BITE=S("h2", -.05), FREE=W("h2", .46), GULP=W("h2", .55), PAPER=S("i1", -.30), FULL=S("j1", -.34), LAST=E("j1", .22))
    c |= dict(BURP=c["LAST"] + .55)
    c["WORDS"] = [W("e2", f) for f in WORDS]                               # when each word appears on the phone
    G, END = type("G", (), c), E("j1", 3.3)
    MENU[:] = [
        # it sniffs at the phone, and tastes it
        (0, dict(at=(.02, 0), yaw=42, look=(.5, .2), lids=.25, brow=0, open=.10, tongue=0, nod=6, tilt=0, full=0, drool=0, sniff=1)), (.42, dict(nod=10, at=(.045, -.01))), (.78, dict(open=.75, tongue=1, sniff=0, lids=.0, nod=4)), (1.16, dict(nod=-12, speed=1.3)), (1.50, dict(open=.15, tongue=0, lids=.55, nod=0, yaw=30)),
        (S("a1", .75), dict(sniff=1, nod=10, yaw=44, lids=.2)), (E("a1", -.15), dict(open=.8, tongue=.9, sniff=0)),
        (G.WAITER, dict(at=(0, 0), yaw=4, look=(0, 0), lids=0, open=.05, tongue=0, nod=0, sniff=0)), (S("b1", .25), dict(open=.55, tilt=7)), (S("b1", .8), dict(open=.15, tilt=-6, look=(-.5, .5))), (E("b1", -.25), dict(open=.65, tilt=5, look=(0, 0))),
        (G.SCAN, dict(yaw=14, look=(.7, .3), open=.10, tilt=0, lids=.1)), (G.OPEN, dict(open=.8, lids=0, tongue=.5, hop=1)), (G.OPEN + .5, dict(open=.3, tongue=.2, yaw=38, drool=1, look=(.7, .2))), (S("c1", .7), dict(open=.75, tongue=.8, nod=6)), (E("c1", -.2), dict(open=.3, tongue=.3, nod=0)),
        (G.CHEESE, dict(yaw=-58, look=(-.3, .8), open=.35, tongue=.4, drool=1, nod=-8)), (G.SNAP - .16, dict(open=1.15, tongue=.2, at=(-.075, -.03), up=.13, nod=-16, speed=1.8, lids=0)), (G.SNAP, dict(open=0, tongue=0, nod=8, speed=3)), (G.SNAP + .14, dict(up=0, at=(0, 0), speed=1.4)),
        (G.SNAP + .24, dict(lids=.7, yaw=-12, look=(0, 0), drool=0, chew=1)),
        (G.READ, dict(yaw=50, at=(.05, 0), look=(.8, .6), lids=0, open=.8, tongue=1, nod=10, tilt=6, drool=1, chew=0)), (S("e1", .55), dict(open=.35, nod=2, tilt=-5)), (S("e1", 1.0), dict(open=.95, nod=12, tilt=5)), (E("e1", -.1), dict(open=.5, nod=5)),
        (G.ADDR, dict(at=(.0, 0), yaw=0, open=.3, tongue=.2, nod=0, tilt=0)), (G.WINK, dict(at=(-.35, 0))),
        (G.PEEL, dict(at=(0, 0), yaw=5, look=(.3, -.9), lids=0, open=.12, tongue=0, nod=8, tilt=0, brow=-.7, drool=0)), (G.RIP, dict(open=.9, look=(.6, .1), nod=-9, tilt=-5, speed=1.5)), (G.OFF, dict(open=.25, look=(0, -1), nod=12, tilt=3, brow=-.4)),
        # empty, and then it finds its sticker again
        (G.HUNGRY, dict(at=(.02, 0), yaw=12, look=(0, -1), lids=.0, open=.12, nod=10, tilt=0, brow=-.6, growl=1)), (G.SPLAT + .10, dict(look=(-1, .6), nod=-3, growl=0)), (G.TURN + .10, dict(yaw=-44, look=(-.6, .8), brow=.9, open=.35, tongue=.5, drool=1, lids=.22, nod=5, speed=.7)),
        (S("h1", .15), dict(at=(-.02, -.01), hop=1)), (S("h1", .85), dict(at=(-.05, -.02), hop=1, open=.5)), (S("h1", 1.5), dict(open=.3, lids=.45, tilt=4)), (E("h1", -.1), dict(lids=.1, open=.55)),
        (G.BITE - .20, dict(open=1.2, tongue=.2, lids=0, nod=-10, speed=1.8, drool=0, tilt=0)), (G.BITE, dict(open=.16, nod=0, yaw=-66, brow=1, speed=3)), (G.FREE, dict(at=(0, 0), yaw=-40, open=.2, tongue=0, nod=0, tilt=0, brow=0)),
        (G.GULP - .10, dict(open=1.15, nod=-16, look=(-.3, 1))), (G.GULP + .30, dict(full=.5)), (G.GULP + .62, dict(full=1.0, look=(0, .6))), (G.GULP + .80, dict(open=0, nod=0, yaw=-8, lids=.3)),
        (G.PAPER, dict(at=(-.16, .02), yaw=14, lids=.4, full=1, open=0, nod=0, look=(0, 0), brow=-.3, tilt=-5)),
        (G.FULL, dict(at=(-.03, -.04), yaw=0, lids=.35, full=1, open=0, nod=3, tilt=-4, look=(0, .2))), (S("j1", .6), dict(tilt=4, lids=.6)), (E("j1", -.1), dict(tilt=-3, lids=.4)),
        (G.LAST, dict(at=(.05, -.02), yaw=-4, lids=.35, tilt=3, nod=2, look=(0, 0))), (G.BURP - .30, dict(lids=0, full=1.16, nod=-6, look=(0, .3))), (G.BURP, dict(open=1.1, full=.86, nod=-14, speed=2.2, tongue=.3)), (G.BURP + .32, dict(open=.0, tongue=0, nod=3, lids=.25, look=(-.5, -.4))), (G.BURP + 1.08, dict(lids=0, look=(-.9, -.3), brow=.9, growl=1)), (G.BURP + 1.75, dict(lids=.4, brow=-.3, growl=0, tilt=-4, look=(0, 0))), (G.BURP + 2.3, dict(lids=.8)),
    ]
    left, at = (-26, -18, 0), dict(at=OZ)
    return dict(
        end=END, wear="waiter", light="day", cast={"cafe": ("pip", "otto", "miso")},
        shots=[
            (0, ("cafe", (.20, -2.55, .98), (.20, -2.30, .96), (.20, 0, .80), (.20, 0, .80), 50, 3.0)),                 # something sniffs at the phone
            (G.WAITER, ("cafe", (-.48, -3.00, .98), (-.47, -2.84, .98), (-.48, 0, .88), (-.47, 0, .89), 43, 3.6)),
            (G.SCAN, ("cafe", (.25, -2.50, .96), (.25, -2.30, .94), (.25, 0, .84), (.25, 0, .85), 50, 3.2)),           # lunch with a password
            (G.CHEESE, ("cafe", (-.16, -2.55, .84), (-.18, -2.36, .86), (-.36, 0, .86), (-.35, 0, .86), 46, 3.0)),
            (G.READ, ("cafe", (.50, -2.66, .84), (.45, -2.46, .86), (.36, 0, .84), (.36, 0, .84), 50, 3.4)),           # not now
            (G.ADDR, ("cafe", (-.45, -2.20, .90), (-.45, -2.12, .90), (-.45, 0, .84), (-.45, 0, .84), 50, 7.0)),      # the phone, and behind it the one who knew
            (G.FRENCH, ("cafe", (-.52, -2.00, .78), (-.54, -1.78, .80), (-.62, 0, .86), (-.62, 0, .87), 50, 2.6)),
            (G.WINK, ("cafe", (.03, -1.12, 1.16), (.02, -.96, 1.16), (.0, .62, 1.11), (.0, .62, 1.11), 50, 2.6)),
            (G.PEEL, ("cafe", (.20, -2.16, .84), (.19, -1.98, .82), (.15, -.3, .75), (.15, -.3, .75), 50, 4.0)),        # it has only one foot, and no code
            (G.HUNGRY, ("cafe", (-.22, -3.05, .98), (-.26, -2.62, .96), (-.33, 0, .85), (-.34, 0, .86), 50, 3.6)),
            (G.BITE - .22, ("cafe", (.06, -2.70, .80), (-.02, -2.55, .82), (-.32, 0, .86), (-.31, 0, .84), 48, 4.0)),
            (G.PAPER, ("cafe", (.25, -2.82, 1.00), (.26, -2.64, 1.00), (.26, 0, .88), (.27, 0, .88), 44, 3.6)),
            (G.FULL, ("cafe", (-.05, -2.05, 1.04), (-.03, -1.88, 1.02), (-.02, 0, .87), (-.02, 0, .87), 50, 3.0)),
            (G.LAST, ("cafe", (-.22, -2.95, .92), (-.24, -2.74, .92), (-.25, 0, .84), (-.25, 0, .84), 48, 3.8)),
        ],
        pip=[
            (0, dict(at=PIP, phone=0, L="down", R="down", mood="happy", to=(-18, -8, 8), tilt=-4)), (.62, dict(to=(-26, -18, 10), nod=-2)), (S("a1", -.10), dict(mood="joy", to=(-6, -6, 4), L="high", hop=True, nod=-5, tilt=5)), (S("a1", .7), dict(tilt=-5)), (E("a1", -.1), dict(mood="shock", to=(-24, -18, -14), nod=6, L="up")),
            (G.WAITER, dict(at=(.98, .10, 0), L="down", mood="happy", to=left)),
            (G.SCAN, dict(at=PIP, mood="happy", to=(-22, -18, -10), nod=6, tilt=-4, L="chest")), (G.OPEN + .05, dict(mood="shock", to=(-10, -14, -8), nod=-3, L="up", hop=True)), (S("c1", .35), dict(mood="unsure", tilt=6, nod=3)), (S("c1", 1.0), dict(mood="shock", to="us", tilt=-5, nod=-2)), (E("c1", .05), dict(mood="worried", to=(-24, -18, 2), tilt=3)),
            (G.CHEESE, dict(at=(.98, .10, 0))),
            (G.READ, dict(at=(.52, .10, 0), mood="doubt", to=(10, 14, -4), tilt=6, nod=3, L="down")), (S("e1", .5), dict(tilt=-3, nod=6, mood="doubt")), (E("e1", -.25), dict(mood="unsure", nod=4, tilt=5)),
            (G.ADDR, dict(at=(.20, -1.00, 0), mood="calm", to="us", L="down")),
            (G.FRENCH, dict(at=(.98, .10, 0))),
            (G.PEEL, dict(at=(.50, .10, 0), mood="brave", to=(-26, -18, -16), nod=8)), (G.RIP, dict(mood="happy", nod=0, tilt=5)),
            (G.HUNGRY, dict(at=(.98, .10, 0))),
            (G.PAPER, dict(at=(.64, .06, 0), mood="happy", to="us", L="hip", R="down", tilt=-4, nod=0)), (S("i1", .05), dict(hop=True, nod=-3, tilt=4)), (S("i1", .9), dict(to=(-22, -16, 2), tilt=-4)), (E("i1", .05), dict(mood="joy", to=(-16, -14, -4), nod=4, tilt=3)),
            (G.FULL, dict(at=(1.1, .10, 0))),
        ],
        otto=[
            (0, dict(**at, phone=0, side="floor", front="floor", back=0, mood="smug", to="right")),
            (G.WAITER, dict(mood="proud", to="us", nod=-5, tilt=-5, hop=True)), (S("b1", .2), dict(nod=5, tilt=5)), (S("b1", .75), dict(mood="sweet", to=(16, 16, -8), tilt=-4, nod=3)), (E("b1", -.35), dict(mood="greedy", to="us", tilt=6, nod=-3)), (E("b1", .05), dict(mood="smug", nod=4)),
            (G.CHEESE, dict(mood="sweet", to="us", tilt=-7, nod=2)), (S("d1", .4), dict(mood="greedy", tilt=6, nod=-3)), (G.SNAP + .05, dict(mood="shock", to=(18, 20, -4), nod=-4, tilt=0, speed=1.5)), (E("d1", .28), dict(mood="sweet", to="us", tilt=-5, nod=4)),
            (G.ADDR, dict(mood="sweet", to=(16, 18, 4), nod=0, tilt=-4)), (S("e2", .10), dict(mood="shock", to=(12, 16, 6), nod=-3)), (W("e2", .36), dict(mood="think", to=(-16, -20, 10), nod=-4, tilt=6)), (W("e2", .60), dict(mood="sweet", to=(14, 18, 4), nod=2, tilt=-3)), (W("e2", .85), dict(mood="panic", to="us", nod=3, tilt=-3, shake=.7)),
            (G.FRENCH, dict(mood="shock", to=(8, 12, 2), nod=0, tilt=0)), (S("f1", -.08), dict(mood="proud", to=(-14, -6, 10), nod=-10, tilt=-6)), (S("f1", .55), dict(nod=-6, tilt=4)), (E("f1", .08), dict(mood="sneaky", to=(-10, 16, -4), nod=3, tilt=6)), (E("f1", .45), dict(to="us")),
            (G.HUNGRY, dict(mood="smug", to=(14, 16, 0), nod=0, tilt=4)), (G.SPLAT, dict(mood="shock", to=(0, 0, 16), nod=-10, tilt=0, speed=1.6)), (G.SPLAT + .30, dict(nod=3)), (G.TURN + .25, dict(mood="panic", to=(18, 20, -6), nod=0, tilt=-6, at=(OZ[0] - .05, OZ[1], 0))), (S("h1", .8), dict(mood="plead", tilt=5, nod=4)), (E("h1", -.5), dict(mood="sweet", tilt=-5, nod=2)), (E("h1", .05), dict(mood="plead", tilt=0)),
            (G.BITE - .22, dict(at=OZ, mood="plead", to=(18, 20, -4))), (G.BITE, dict(mood="panic", to="us", nod=-12, tilt=-6, hop=True, shake=.8, speed=1.5, back=1)), (G.BITE + .45, dict(tilt=8, nod=-6)), (G.GULP - .05, dict(mood="shock", to=(18, 20, -8), tilt=-4, nod=4)), (G.GULP + .45, dict(mood="panic", tilt=5)), (E("h2", .12), dict(mood="sad", nod=8, back=0)),
            (G.PAPER, dict(at=(-1.3, .16, 0))),
            (G.LAST, dict(at=OZ, mood="sad", to=(10, 6, -14), nod=8, tilt=5, back=0)), (G.BURP + .06, dict(mood="shock", to=(18, 20, 6), nod=-4)), (G.BURP + .70, dict(mood="greedy", to=(18, 20, -12), nod=5, tilt=-4)), (G.BURP + 1.25, dict(mood="sulk", to=(10, 6, -14), nod=10, tilt=5)), (END - .75, dict(mood="sad", to="us", nod=6, tilt=-5)),
        ],
        miso=[
            (0, dict(mood="bored", at=CAT, to=(10, 8, -10), nod=5)), (E("a1", -.1), dict(mood="dry", nod=2)), (G.WAITER, dict(mood="bored", to="pip", nod=3)), (G.SCAN, dict(mood="calm", to=(16, 12, -8), nod=5)), (S("c1", 1.0), dict(mood="dry", to=(6, 6, -6))), (G.CHEESE, dict(mood="dry", to="pip")), (G.SNAP + .1, dict(mood="wide", nod=6)),
            (G.READ, dict(mood="calm", to=(18, 12, -6), nod=5)), (E("e1", -.4), dict(mood="dry", tilt=5)),
            (G.WINK, dict(mood="dry", to=(-20, -10, 0), tilt=-4, nod=0)), (S("g1", -.06), dict(to="us", mood="calm", tilt=3)), (S("g1", .8), dict(tilt=-4, nod=4)),
            (G.HUNGRY, dict(mood="calm", to=(-10, -4, -14), nod=8, tilt=0)), (G.TURN + .4, dict(mood="dry", to="pip", nod=5)), (G.BITE, dict(mood="wide", to="pip", nod=2)), (G.GULP + .6, dict(mood="dry", to=(-10, -6, -10))),
            (G.PAPER, dict(mood="calm", to=(18, 14, -2), nod=2, paw="out")), (S("i1", .9), dict(mood="kind", tilt=5)), (E("i1", .30), dict(paw="rest")),
            (G.FULL, dict(mood="dry", to=(0, 0, -16), nod=9, tilt=0, paw="rest")), (S("j1", -.05), dict(to="us", nod=0, tilt=-4)), (S("j1", .7), dict(mood="kind", tilt=4, nod=3)),
            (G.LAST, dict(mood="dry", to=(-10, -4, -12), nod=5)), (G.BURP + .1, dict(mood="wide", to=(0, 0, -6), nod=0)), (G.BURP + 1.2, dict(mood="asleep", nod=8)),
        ],
        tips=[(S("c1", .05), E("d1", -.1), "Clue: a menu that wants your bank password"), (E("j1", .55), END, "Read the address before you pay")],
        cues=[(.12, "squeak", .5), (.44, "squeak", .5), (.80, "splat", .5), (E("a1", .02), "splat", .5), (G.WAITER, "cut"), (G.WAITER + .05, "ting"), (G.SCAN, "cut"), (G.OPEN, "pop"), (G.OPEN + .08, "chomp", .6), (G.CHEESE, "cut"), (G.SNAP, "chomp"), (G.READ, "cut"), (S("e1", .5), "squeak", .4), (G.ADDR, "cut"), (G.WORDS[0] - .04, "pop", .7), (G.WORDS[1] - .04, "pop", .7), (G.WORDS[2] - .04, "pop", .7), (E("e2", .1), "shock"),
              (G.FRENCH, "cut"), (E("f1", .1), "creak", .6), (G.WINK, "cut"), (G.RIP, "creak"), (G.RIP + .34, "pop"), (G.HUNGRY + .05, "purr"), (G.HUNGRY, "cut"), (G.SPLAT, "splat"), (G.TURN + .15, "purr", .7), (G.BITE, "chomp", .8), (G.BITE + .5, "boing", .5), (G.FREE + .05, "pop", .6), (G.GULP + 0.09, "coin", .36), (G.GULP + 0.18, "coin", .36), (G.GULP + 0.27, "coin", .36), (G.GULP + 0.36, "coin", .36), (G.GULP + 0.45, "coin", .36), (G.GULP + 0.54, "coin", .36), (G.GULP + .80, "chomp", .8),
              (G.PAPER, "cut"), (E("i1", -.2), "ting", .8), (G.FULL, "cut"), (G.LAST, "cut"), (G.BURP, "boing"), (G.BURP + .02, "squeak"), (G.BURP + .46, "coin"), (G.BURP + .9, "coin", .5), (E("j1", 1.5), "big", .8)],
        moods=[(0, 2), (G.WAITER, 0), (G.SCAN, 2), (G.CHEESE, 0), (G.READ, 1), (G.FRENCH, 0), (G.WINK, 1), (G.HUNGRY, 0), (G.PAPER, 2), (G.LAST, 1)],
        silent=[(G.OFF, G.SPLAT)],
    )


# ------------------------------------------------------------------ the cafe

def table(x, y, r=.42, h=TOP):
    return [cyl((x, y, h - .018), r, .036, "#F6EAD3", "marble", bevel=.014), tube([(a, b, h - .020) for a, b in circle(r + .002, 64, x, y)], .015, "#C99A3B", "brass", closed=True), cyl((x, y, h / 2), .030, h - .04, "#2E3A3A", "metal"), lathe((x, y, 0), [(.20, 0), (.20, .014), (.06, .034), (.032, .07)], "#2E3A3A", "metal")]


def stool(x, y, h=.455):
    lathe((x, y, h - .075), [(.17, 0), (.215, .012), (.225, .045), (.205, .070), (.02, .075)], "#D9573F", "velvet")
    cyl((x, y, h / 2 - .04), .024, h - .08, "#C99A3B", "brass"); lathe((x, y, 0), [(.17, 0), (.17, .012), (.05, .032), (.026, .06)], "#C99A3B", "brass")
    tube([(a, b, .15) for a, b in circle(.13, 40, x, y)], .011, "#C99A3B", "brass", closed=True)


def cafe():
    """A small cafe in the morning: a window to the street, a counter with a coffee machine and cakes, two round tables, two stools, and a board without prices.

    Free for other episodes: nothing in here belongs to one story. The counter's front is at y .98, its top at z .70, and there is room behind it."""
    X, cream, green, wood, brass, dark = CAFE, "#F3DDB4", "#3E7F6B", "#9A6238", "#C99A3B", "#2E3A3A"
    wall = 2.30
    box((X, wall, 1.75), (7, .1, 3.7), cream, "plaster", r=0)
    for i in range(36):                                                    # boards along the lower wall
        box((X - 3.15 + i * .18, wall - .06, .46), (.172, .03, .92), green, "matt", r=.008)
    box((X, wall - .07, .94), (7, .07, .05), "#2F6555", "matt", r=.010)
    for i in range(-9, 10):                                                # a floor of large tiles
        for j in range(-6, 7):
            box((X + i * .42, -.3 + j * .42, -.03), (.412, .412, .06), "#E9D3AE" if (i + j) % 2 else "#B5593F", "terrazzo", r=.005)
    # the window, and the street in the sun
    w = X - 1.02
    g = box((w, wall - .045, 1.72), (1.30, .02, 1.24), "#FFFFFF", r=0); g.data.materials[0] = gradient("#FFE9C4", "#7CC4EE")
    for x, h, c, roof in ((-.50, .46, "#F2A47A", "#B5513F"), (-.20, .62, "#F7D98B", "#8A5A3A"), (.13, .50, "#9CCFC0", "#3F7568"), (.47, .68, "#F0B5B0", "#A8524E")):
        box((w + x, wall - .062, 1.10 + h / 2), (.30, .012, h), c, "soft", r=0); plate([(-.18, 0), (0, .13), (.18, 0)], .008, roof, "soft", (w + x, wall - .066, 1.10 + h), r=0)
        for k in (-1, 1):
            box((w + x + k * .065, wall - .072, 1.10 + h * .66), (.055, .006, .085), "#FFF6D8", "lit", r=0)
    for x in (-.35, .32):
        ball((w + x, wall - .075, 1.18), (.10, .02, .13), "#6FAF5E", "soft")
    for z in (1.08, 2.36):
        box((w, wall - .09, z), (1.44, .09, .07), wood, "woodx", r=.012)
    for x in (-.68, 0, .68):
        box((w + x, wall - .09, 1.72), (.06 if x else .035, .08, 1.24), wood, "wood", r=.010)
    box((w, wall - .17, 1.045), (1.52, .22, .045), wood, "woodx", r=.012)
    for i in range(9):                                                     # a striped awning over it
        sheet(lambda u, v, i=i: (w - .76 + (i + u) * .169, wall - .09 - .30 * v, 2.66 - .20 * v - .035 * np.sin(u * math.pi) * (v > .99)), 9, 6, "#D9573F" if i % 2 else "#FFF3DC", "fabric", thick=.008)
    for x in (-.48, .50):                                                  # plants on the sill
        lathe((w + x, wall - .17, 1.068), [(.050, 0), (.066, .09), (.070, .10), (.055, .10)], "#D9573F", "matt")
        for i in range(8):
            a = i * 2.4
            tube([(w + x, wall - .17, 1.16), (w + x + .05 * math.cos(a), wall - .17 + .03 * math.sin(a), 1.27), (w + x + .11 * math.cos(a), wall - .18 + .05 * math.sin(a), 1.27 - .03 * (i % 3))], .014, "#4FA56B", "leafy", taper=(.5, 1.2, .1))
    # the counter
    a, b, front = X - .42, X + 2.30, .98
    m, n = (a + b) / 2, b - a
    box((m, front + .22, .34), (n - .06, .40, .68), green, "matt", r=.012); box((m, front + .21, .685), (n + .04, .50, .045), wood, "woodx", r=.016)
    for i in range(int(n / .34)):
        box((a + .21 + i * .34, front + .012, .36), (.27, .020, .48), "#4C9480", "matt", r=.008)
    box((m, front + .01, .045), (n - .04, .05, .09), dark, "matt", r=.006)
    tube([(a, front - .05, .17), (b, front - .05, .17)], .016, brass, "brass")
    # on it: a coffee machine, cakes under glass, cups
    k = X + 1.00
    box((k, 1.24, .90), (.56, .30, .36), "#D9573F", "shiny", r=.045); box((k, 1.24, 1.10), (.60, .34, .035), "#DDE3E8", "metal", r=.012); box((k, 1.07, .90), (.46, .03, .22), "#DDE3E8", "metal", r=.014); box((k, 1.06, .742), (.50, .16, .03), dark, "metal", r=.008)
    for s in (-1, 1):
        cyl((k + s * .12, 1.03, .865), .034, .05, dark, "metal"); box((k + s * .12, .97, .868), (.026, .12, .022), "#2A1B14", "shiny", r=.008); lathe((k + s * .12, 1.03, .757), [(.022, 0), (.034, .045), (.036, .05), (.028, .05)], "#FFF8EA", "shiny")
        for q in range(3):
            lathe((k - .17 + q * .17, 1.20 + .07 * s, 1.118), [(.028, 0), (.044, .055), (.046, .060), (.036, .060)], ("#FFF8EA", "#9CCFC0", "#F7D98B")[q], "shiny")
    cyl((k, 1.045, .965), .026, .012, "#FFF8EA", "matt", rot=(90, 0, 0)); tube([(k - .30, 1.16, 1.0), (k - .345, 1.12, .96), (k - .35, 1.10, .80)], .009, "#DDE3E8", "metal")
    q = X + .46
    lathe((q, 1.20, .708), [(.07, 0), (.02, .02), (.02, .07), (.17, .085), (.17, .10), (.01, .10)], "#FFF8EA", "shiny")
    cyl((q, 1.20, .855), .125, .09, "#8A4B2E", "matt", bevel=.012); cyl((q, 1.20, .908), .130, .028, "#FF9DB5", "shiny", bevel=.012)
    for i in range(7):
        u = i * 2 * math.pi / 7; ball((q + .09 * math.cos(u), 1.20 + .09 * math.sin(u), .932), .018, "#E0382F", "shiny")
    lathe((q, 1.20, .810), [(.160, 0), (.160, .12), (.13, .19), (.06, .225), (.01, .23)], "#EAF6FF", "glass"); ball((q, 1.20, 1.055), .020, brass, "brass")
    for i in range(3):                                                     # bread in a basket
        ball((X + 1.72 + i * .10, 1.18, .79 + .02 * (i % 2)), (.055, .13, .050), "#D99A4E", "matt", rot=(0, 0, 14 - 12 * i))
    lathe((X + 1.82, 1.18, .708), [(.17, 0), (.22, .09), (.225, .10), (.20, .10)], "#B98A4E", "linen")
    # the shelf and the board behind it
    box((X + 1.10, wall - .17, 1.42), (1.90, .24, .045), wood, "woodx", r=.01)
    for i in range(9):
        x, c = X + .27 + i * .205, ("#FFF8EA", "#D9573F", "#9CCFC0", "#F7D98B")[i % 4]
        lathe((x, wall - .17, 1.443), [(.040, 0), (.058, .07), (.060, .08), (.05, .08)] if i % 3 else [(.055, 0), (.060, .02), (.060, .15), (.045, .17), (.045, .20), (.01, .20)], c, "shiny")
    d = X + 1.02
    box((d, wall - .065, 2.13), (1.42, .05, .86), wood, "woodx", r=.014); box((d, wall - .093, 2.13), (1.30, .02, .74), "#26332F", "matt", r=.004)
    chalk = lambda p, c="#F4F1E4", r=.008, closed=False: tube([(d + x, wall - .106, 2.13 + z) for x, z in p], r, c, "soft", closed=closed, smooth=not closed)  # noqa: E731
    chalk([(-.52, .10), (-.47, .17), (-.36, .20), (-.25, .17), (-.20, .10)], "#F7D98B", .011); chalk([(-.54, .07), (-.47, .04), (-.40, .08), (-.33, .04), (-.26, .08), (-.18, .05)], "#8FD08A", .011); chalk([(-.51, .01), (-.36, -.01), (-.21, .01)], "#F7D98B", .013)      # a sandwich
    chalk([(-.50, -.14), (-.47, -.26), (-.33, -.26), (-.30, -.14)], r=.010); chalk([(-.52, -.14), (-.28, -.14)], r=.010); chalk([(-.30, -.16), (-.23, -.17), (-.24, -.23), (-.32, -.23)], r=.008)                                       # a cup
    for z, l in ((.17, .44), (.10, .36), (.03, .40), (-.14, .38), (-.21, .44), (-.28, .30)):
        chalk([(.02 + l * i / 14, z + .012 * math.sin(i * 2.1 + z * 30)) for i in range(15)], r=.006)
    # lamps over the counter
    for x in (.30, 1.02, 1.74):
        tube([(X + x, 1.30, 3.4), (X + x, 1.30, 1.99)], .006, dark); lathe((X + x, 1.30, 1.80), [(.150, 0), (.130, .06), (.07, .13), (.03, .19)], "#E9B23E", "shiny"); ball((X + x, 1.30, 1.80), .050, "#FFE3A6", "glow"); light((X + x, 1.28, 1.72), 4, "#FFC27E", .08)
    # where the guests sit
    stool(X, .64); stool(X + 1.02, .64)
    table(X + TABLE[0], TABLE[1]); table(X - 1.62, 1.10)
    lathe((X - 1.62, 1.10, TOP), [(.030, 0), (.042, .05), (.022, .11), (.026, .13)], "#FFF8EA", "shiny")
    for i, c in enumerate(("#FF9DB5", "#F7D98B", "#FFFFFF")):
        tube([(X - 1.62, 1.10, TOP + .10), (X - 1.66 + .04 * i, 1.10, TOP + .24)], .005, "#4FA56B"); ball((X - 1.66 + .04 * i, 1.09, TOP + .25), (.030, .022, .030), c, "matt")
    return {"normal": [light((X - 1.9, -2.6, 2.6), 88, "#FFE9CF", 1.2, aim=(X, 0, .8)), light((X + 2.3, -2.4, 1.6), 30, "#CFE2FF", 1.6, aim=(X, 0, .8)),
                       light((X + 1.5, .75, 2.7), 58, "#FFC98E", .6, aim=(X, 0, .8)), light((X - 1.5, .80, 2.5), 62, "#FFF0CC", .6, aim=(X, 0, .8))],
            "spot": light((X + .6, -1.8, 2.8), 0, "#FFE2B8", .35, aim=(X, .6, .9))}


locations.SETS["cafe"] = (CAFE, cafe)
locations.LIGHT["day"]["cafe"] = [(88, "#FFE9CF"), (30, "#CFE2FF"), (58, "#FFC98E"), (62, "#FFF0CC")]
locations.LIGHT["day"]["sky"]["cafe"] = ("#B9C4D8", .26)
locations.LIGHT["night"]["cafe"] = [(50, "#FFD8AE"), (26, "#86A9FF"), (74, "#FFAE62"), (52, "#8FA6FF")]
locations.LIGHT["night"]["sky"]["cafe"] = ("#6E7EB8", .20)


# ------------------------------------------------------------------ what a waiter wears

def waiter(root, body):
    """A white apron, a black bow tie, and the smallest chef's hat in the world."""
    wardrobe.collar(root, "#FFFFFF", .030)
    y = body(0, .43) - .050
    tie = trio.empty("bow", (0, y, .455), root); tie["bone"] = "body"
    for s in (-1, 1):
        trio.put(plate([(s * .004, .012), (s * .075, .046), (s * .088, 0), (s * .075, -.046), (s * .004, -.012)], .022, "#20202B", "fabric", (0, 0, 0), r=.008), tie)
    trio.put(box((0, -.008, 0), (.036, .040, .040), "#20202B", "fabric", r=.012), tie)
    z = np.linspace(.415, .130, 14)
    low = np.minimum.accumulate(np.array([min(body(x, v) for x in (-.10, 0, .10)) for v in z])) - .022
    wide = lambda v: np.interp(v, (0, .3, .5, 1), (.088, .100, .165, .180))  # noqa: E731
    cloth = lambda u, v: ((u * 2 - 1) * wide(v), np.interp(v, np.linspace(0, 1, 14), low) + .10 * (u * 2 - 1) ** 2 * (.5 + .5 * v) + .008 * np.sin(u * 15) * v, np.interp(v, (0, 1), (.415, .130)))  # noqa: E731
    trio.put(sheet(cloth, 21, 20, "#FFFDF6", "fabric", thick=.010), root, "body")
    trio.put(tube([tuple(q) for q in np.array(cloth(np.linspace(0, 1, 15), np.full(15, .99))).T + (0, -.010, 0)], .007, "#D9573F", "fabric"), root, "body")
    pocket = [tuple(q) for q in np.array(cloth(np.linspace(.28, .72, 9), np.full(9, .56))).T + (0, -.012, 0)]
    trio.put(tube(pocket, .005, "#D9573F", "fabric"), root, "body")
    hat = trio.empty("hat", (.015, .10, 1.225), root); hat["bone"] = "bulb"; hat.rotation_euler = (math.radians(-6), math.radians(9), 0)
    trio.put(lathe((0, 0, 0), [(.066, -.01), (.070, .0), (.070, .062), (.064, .066), (.01, .066)], "#FFFFFF", "fabric"), hat)
    for i in range(6):
        a = i * math.pi / 3
        trio.put(ball((.048 * math.cos(a), .048 * math.sin(a), .098), (.046, .046, .042), "#FFFFFF", "fabric"), hat)
    trio.put(ball((0, 0, .118), (.056, .056, .042), "#FFFFFF", "fabric"), hat)


wardrobe.COSTUME["waiter"] = waiter


# ------------------------------------------------------------------ the menu

RED, DEEP, PAGE, GOLD = "#E2382E", "#7A1020", "#FFF1CF", "#FFC63A"
WIDE, DEPTH, FOOT, LIP, HEAD = .35, .17, .026, .245, .185                  # LIP: how high the mouth is, HEAD: how high the part above it
ROUND = dict(low=(.235, .195, .150), top=(.20, .135, .10))                 # half sizes when it is full


class Block:
    """A thick card: red covers, pages at the sides, and the inside of a mouth on one end. It can swell into a ball."""

    def __init__(self, half, full, end, n=12):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=n, use_grid_fill=True)
        me = bpy.data.meshes.new("card"); bm.to_mesh(me); bm.free()
        p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", p); p = p.reshape(-1, 3).astype(float)
        h, r = np.array(half), .022
        inner = np.clip(p * h, r - h, h - r); d = p * h - inner
        self.flat = inner + d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * r
        side = np.abs(p[:, 0]) > .999                                      # the pages lie a little deeper than the covers
        self.flat[side & (np.abs(p[:, 1]) < .78) & (np.abs(p[:, 2]) < .93), 0] *= .955
        self.ball = p / np.linalg.norm(p, axis=1, keepdims=True) * np.array(full)
        self.o = add(me, RED, "shiny", name="card")
        for c, f in ((PAGE, "matt"), (DEEP, "matt")):
            me.materials.append(paint(c, f))
        for q in me.polygons:
            x, y, z = q.center
            q.material_index = 2 if z * end > .999 else 1 if abs(x) > .999 and abs(y) < .78 else 0

    def swell(self, k, lift):
        v = self.flat * (1 - k) + (self.ball + (0, 0, lift)) * k
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); self.o.data.update()


def sandwich(k=1.0):
    """What the cafe really sells, as a picture."""
    flat = lambda p, c, y: plate([(a * k, b * k) for a, b in p], .003, c, "matt", (0, y, 0), r=.001)  # noqa: E731
    top = [(-.060, .012), *[(-.060 * math.cos(a), .016 + .036 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 12)], (.060, .012)]
    wave = [(-.066 + i * .0110, .010 - .008 * (i % 2)) for i in range(13)]
    return [flat(top, "#E39A45", -.004), flat([*wave, (.066, -.006), (-.066, -.006)], "#5DAA4E", -.006), flat([(-.060, -.004), (.060, -.004), (.040, -.016), (.030, -.006), (.012, -.018), (-.050, -.014)], "#FFD23E", -.008), flat([(-.058, -.016), (.058, -.016), (.050, -.040), (-.050, -.040)], "#D08A3A", -.005)]


class Menu:
    """The hungry menu: a folded card on a wooden foot. Its upper part is hinged at the back, so it opens like a mouth. All it feels is in MENU."""
    KEYS = dict(at=9, yaw=8, look=14, lids=13, brow=10, open=15, tongue=12, nod=10, tilt=9, full=8, drool=5, sniff=14, up=14, growl=12, chew=12)

    def __init__(self):
        half = (WIDE / 2, DEPTH / 2, (LIP - FOOT) / 2)
        self.low, self.top = Block(half, ROUND["low"], 1), Block((WIDE / 2, DEPTH / 2, HEAD / 2), ROUND["top"], -1)
        self.low.o.location = (0, 0, FOOT + half[2]); self.top.o.location = (0, -.075, HEAD / 2)
        self.foot = box((0, 0, FOOT / 2), (WIDE * .86, DEPTH * 1.10, FOOT + .006), "#9A6238", "woodx", r=.010)
        # the picture on its belly, for whoever looks under the sticker
        self.picture = holder("picture", [cyl((0, 0, 0), .080, .005, PAGE, "matt", rot=(90, 0, 0), bevel=.002), *sandwich()])
        tooth = lambda x, z, s, y: plate([(-.021, 0), (.021, 0), (0, s * .042)], .012, "#FFFDF2", "shiny", (x, y, z), r=.003)  # noqa: E731
        self.teeth = holder("teeth", [tooth(-.126 + i * .063, 0, 1, -.066) for i in range(5)])
        self.throat = ball((0, 0, 0), 1, "#4A0712", "matt"); self.tongue = bits.Cable(.030, "#FF6E8C", 20)
        self.tongue.o.data.splines[0].points.foreach_set("radius", np.interp(np.linspace(0, 1, 20), (0, .6, .9, 1), (1, 1.1, .95, .55)))
        self.drop = ball((0, 0, 0), (.010, .010, .018), "#BFE9FF", "shiny")
        # above the mouth: the name, the nose, the eyes
        f = -.075 - DEPTH / 2
        self.face = holder("face", [text("MENU", (0, f - .001, .100), .088, GOLD, "lit", depth=.004), *[box((s * (WIDE / 2 - .022), f + .001, .158), (.028, .008, .028), GOLD, "shiny", r=.006) for s in (-1, 1)]])
        self.nose = [ball((s * .020, f - .002, .032), (.010, .006, .012), DEEP, "matt") for s in (-1, 1)]
        self.eyes = []
        for s in (-1, 1):
            e = holder("eye", [ball((0, 0, 0), .060, "#FFFFFF", "shiny")])
            p = holder("pupil", [ball((0, -.047, 0), (.029, .016, .032), "#17131C", "shiny"), ball((.010, -.062, .012), (.009, .004, .010), "#FFFFFF", "glow")]); p.parent = e
            a = np.linspace(0, math.pi / 2, 10)
            lid = lathe((0, 0, 0), [(.0655 * math.cos(q), .0655 * math.sin(q)) for q in a[:-1]] + [(.002, .0655)], "#B8221F", "shiny"); lid.parent = e
            tube([(a_, b_, .001) for a_, b_ in circle(.066, 40)], .0042, "#4A0712", closed=True).parent = lid
            brow = holder("brow", [tube([(-.050, 0, -.004), (0, -.006, .006), (.050, 0, -.004)], .012, DEEP, "matt")]); brow.parent = e; brow.location = (0, -.052, .078)
            self.eyes.append((e, p, lid, brow, s)); e.location = (s * .083, f + .055, HEAD + .022)
        self.jaw = holder("jaw", [self.top.o, self.face, *self.nose, *[e[0] for e in self.eyes]])
        up = holder("upper teeth", [tooth(-.0945 + i * .063, 0, -1, f + .014) for i in range(4)]); up.parent = self.jaw
        self.root = holder("menu", [self.low.o, self.foot, self.picture, self.teeth, self.throat, self.tongue.o, self.drop, self.jaw])

    def get(self, k, t):
        v = None
        for t0, b in MENU:
            if t < t0 - 1e-6:
                break
            if k in b:
                to = np.atleast_1d(np.array(b[k], float))
                s = 1.0 if v is None or any(abs(t0 - c) < .02 for c in self.cuts) else spring(t - t0, self.KEYS[k] * b.get("speed", 1))
                v = to if v is None else v * (1 - s) + to * s
        return np.zeros(2) if v is None else v

    def lay(self, t, cuts, bite=None, swing=0.0):
        """Put it where MENU says, or hang it by its teeth from the point `bite`. Returns its matrix."""
        self.cuts = cuts
        g = lambda k: float(self.get(k, t)[0])  # noqa: E731
        hop = sum(math.sin(math.pi * min(1, (t - a) / .26)) for a, b in MENU if "hop" in b and a < t < a + .26)
        open_, full = max(0, g("open")), max(0, g("full"))
        open_ = max(open_, .16 * g("chew") * (.5 + .5 * math.sin(t * 26)))
        sniff, growl = g("sniff"), g("growl")
        beat = max(0, math.sin(t * 19.5)) * sniff
        shake = growl * .006 * math.sin(t * 52)
        yaw, nod, tilt = g("yaw") + 2 * math.sin(t * 1.9), g("nod") + 5 * beat + 1.5 * math.sin(t * 2.3), g("tilt") + 1.6 * math.sin(t * 1.5 + 1)
        tall = 1 + .014 * math.sin(t * 3.1) + .10 * hop - .05 * beat + .05 * growl * math.sin(t * 13) + .10 * min(1, g("up") / .13)
        x, y = self.get("at", t)
        at = Vector((CAFE + SPOT[0] + x + shake, SPOT[1] + y, TOP + g("up") + .05 * hop + .004 * max(0, full)))
        R = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(tilt + swing), 4, "Y") @ Matrix.Rotation(math.radians(nod * .55), 4, "X")
        size = Matrix.Diagonal((1 / math.sqrt(tall), 1 / math.sqrt(tall), tall, 1))
        if bite is not None:
            at = Vector(bite) - (R @ size).to_3x3() @ Vector((0, -.045, LIP + .012))
        M = Matrix.Translation(at) @ R @ size
        self.root.rotation_mode = "QUATERNION"
        self.root.location, self.root.rotation_quaternion, self.root.scale = at, R.to_quaternion(), size.to_scale()
        # the belly
        b = min(1.2, full)
        self.low.swell(b, .035); self.top.swell(.42 * b, 0)
        self.face.location.y = -(ROUND["top"][1] - DEPTH / 2) * .42 * b - .006 * b
        lift = .070 * b
        self.picture.location = (0, -DEPTH / 2 * (1 - b) - ROUND["low"][1] * b - .004, FOOT + .108 + .032 * b)
        self.foot.hide_render = False
        # the mouth
        a = math.radians(46 * open_ + nod * .25)
        self.jaw.location, self.jaw.rotation_mode, self.jaw.rotation_euler = (0, .075, LIP + lift + .030 * open_), "XYZ", (-a, 0, 0)
        self.teeth.location = (0, 0, LIP + lift - .004)
        self.throat.location, self.throat.scale = (0, .030, LIP + lift + .020), (WIDE * .46, .062, .012 + .075 * min(1.2, open_))
        q = g("tongue") * (1 if open_ > .08 else 0)
        z, lick = LIP + lift + .030, math.sin(t * 11)
        self.tongue.lay([(0, .040, z), (0, -.03, z + .006), (.02 * lick * q, -.06 - .05 * q, z + .010 + .01 * q), (.045 * lick * q, -.07 - .13 * q, z + .004 + (.022 * lick - .01) * q)])
        self.tongue.o.hide_render = open_ < .10
        d = g("drool")
        fall = (t * 1.1) % 1
        self.drop.location = (-.125, -DEPTH / 2 - .008, LIP + lift - .012 - .05 * fall) if d > .3 else (0, 0, .15)
        self.drop.scale = (.6 + .5 * fall,) * 2 + (.5 + 1.4 * fall,)
        # the face
        for o in self.nose:
            o.scale = (1 + .7 * beat, 1, 1 + .7 * beat)
        look, lids, brow = self.get("look", t), g("lids"), g("brow")
        lids = max(lids, stage.blink(t, [1.9 + i * 2.7 for i in range(14)]) * (lids < .5))
        for e, p, lid, br, s in self.eyes:
            p.rotation_euler = (math.radians(30 * look[1]), 0, math.radians(34 * look[0] + 3 * math.sin(t * 2.7)))
            lid.rotation_euler = (math.radians(-62 + 140 * min(1, max(0, lids)) + 14 * max(0, brow)), 0, 0)
            br.rotation_euler = (0, math.radians(s * 24 * brow), 0); br.location.z = .080 - .016 * max(0, brow) + .010 * max(0, -brow) - .030 * lids
        return M

    def mouth(self, M):
        return M @ Vector((0, -.05, LIP + .05))


def spring(dt, w):
    return 0.0 if dt <= 0 else 1 - math.exp(-.8 * w * dt) * (math.cos(w * dt) + .8 * math.sin(w * dt))


# ------------------------------------------------------------------ the code that is only a sticker

class Sticker:
    """White paper with eight big squares, so nobody can scan it. lay(matrix, part that is peeled, how round the thing below is)."""
    SIDE, N = .176, 14

    def __init__(self):
        n = self.N
        self.u, self.v = (q.ravel() for q in np.meshgrid(np.linspace(-.5, .5, n + 1), np.linspace(-.5, .5, n + 1)))
        me = bpy.data.meshes.new("sticker")
        me.from_pydata([(0, 0, 0)] * (n + 1) ** 2, [], [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)])
        for c in ("#FFFFFF", "#15151C", "#F2C75A", "#F2C75A"):
            me.materials.append(paint(c, "matt"))
        black = {(0, 0), (0, 2), (1, 1), (1, 3), (2, 0), (2, 2), (3, 1), (3, 3)} - {(3, 3)} | {(3, 2)}
        for k, f in enumerate(me.polygons):
            i, j = divmod(k, n)
            f.material_index = int(0 < i < n - 1 and 0 < j < n - 1 and ((i - 1) // 3, (j - 1) // 3) in black)
        self.o = bpy.data.objects.new("sticker", me); bpy.context.scene.collection.objects.link(self.o)
        m = self.o.modifiers.new("thick", "SOLIDIFY"); m.thickness, m.offset, m.material_offset, m.material_offset_rim = .0022, 0, 2, 2

    def lay(self, M, peel=0.0, bend=0.0, wave=0.0):
        """peel 0 to 1 rolls it up from the upper left corner, towards Pip. bend: 1 / radius of the round thing it sticks to."""
        x, z, y = -self.u * self.SIDE, self.v * self.SIDE, np.zeros(len(self.u))
        d = (x + z) / math.sqrt(2)                                         # towards the corner that comes off first
        e = (z - x) / math.sqrt(2)
        L, r = self.SIDE / math.sqrt(2), .020
        s0 = L - peel * 2.05 * L
        over = np.maximum(d - s0, 0)
        a = np.minimum(over / r, math.pi * .86)
        far = np.maximum(over - r * math.pi * .86, 0)
        along = np.where(over > 0, s0 + r * np.sin(a) + far * math.cos(math.pi * .86), d)
        y = y - r * (1 - np.cos(a)) - far * math.sin(math.pi * .86) + wave * np.sin(d * 40)
        x, z = (e - along) / math.sqrt(2), (along + e) / math.sqrt(2)
        if bend:
            y = y + (1 - np.cos(x * bend)) / bend + (1 - np.cos(z * bend * .7)) / (bend * .7)
        self.o.data.vertices.foreach_set("co", np.c_[x, y, z].astype(np.float32).ravel()); self.o.data.update()
        self.o.matrix_world = M
        return M @ Vector((-float(s0 * .7), -.05, float(s0 * .7)))


# ------------------------------------------------------------------ small things

def page():
    """What the code opens: first only a mouth and a row of dots, then the address, one word at a time. Hangs on Pip's phone."""
    back = box((0, -.0118, 0), (.0785, .0024, .1585), "#FFF6DC", "lit", r=.008)
    a = np.linspace(0, math.pi, 14)
    mouth = holder("mouth", [plate([*[(-.029 * math.cos(q), .010 * math.sin(q)) for q in a], *[(.029 * math.cos(q), -.030 * math.sin(q)) for q in a[1:-1]]], .002, "#C4162C", "soft", (0, -.0145, 0), r=.0006), plate([(.014 * math.cos(q), -.020 + .008 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 16, endpoint=False)], .001, "#FF7C95", "soft", (0, -.0158, 0), r=.0003),
                             *[plate([(-.0062, .0), (.0062, .0), (0, -.011)], .001, "#FFFFFF", "glow", (x, -.0162, .0085 - abs(x) * .10), r=.0003) for x in (-.0165, -.0055, .0055, .0165)]])
    dots = holder("dots", [box((0, -.0142, 0), (.066, .002, .020), "#FFFFFF", "lit", r=.006), *[ball((-.021 + i * .014, -.0158, 0), (.0046, .0015, .0046), "#20202B", "matt") for i in range(4)]])
    words = [text(w, (0, -.0142, z), s, c, "soft", depth=.0008) for w, z, s, c in (("OZ", .044, .056, "#6A3FC4"), ("EATS", -.006, .0335, "#20202B"), ("MONEY", -.046, .0232, "#E0382F"))]
    return [back, mouth, dots, *words]


def cheese():
    gold = "#FFC928"
    return holder("cheese", [plate([(-.070, -.040), (.075, -.040), (.075, .010), (-.070, .045)], .060, gold, "shiny", r=.008), *[cyl((x, -.040, z), r, .008, "#E59A12", "matt", rot=(90, 0, 0), bevel=.002) for x, z, r in ((-.030, .004, .017), (.030, -.018, .013), (.045, .002, .008), (-.045, -.024, .010))]])


def jar():
    """Otto's tips."""
    e = holder("jar", [lathe((0, 0, 0), [(.066, .002), (.074, .014), (.074, .125), (.062, .145), (.062, .160), (.066, .164)], "#DDF3FF", "glass"), box((0, -.074, .068), (.108, .006, .056), "#FFFDF2", "matt", r=.004), text("TIPS", (0, -.079, .068), .036, "#6A3FC4", depth=.002)])
    return e


def paper():
    """A menu as it should be: paper, with a picture."""
    flat = sandwich(1.25)
    for o in flat:
        o.location.z = .010
    return holder("paper", [box((0, 0, 0), (.215, .008, .290), "#FFFDF4", "matt", r=.003), box((0, -.005, .118), (.19, .002, .010), "#3E7F6B", "matt", r=0), box((0, -.005, -.122), (.19, .002, .010), "#3E7F6B", "matt", r=0), *flat, *[box((0, -.006, -.068 - i * .020), (.13 - .03 * i, .002, .007), "#9C8F7A", "matt", r=0) for i in range(2)], text("MENU", (0, -.006, .086), .040, "#3E7F6B", depth=.001)])


def tray():
    """A silver tray with a dome."""
    steel = "#DDE6F0"
    return holder("tray", [lathe((0, 0, 0), [(.15, 0), (.175, .010), (.178, .016), (.15, .010)], steel, "metal"), lathe((0, 0, .010), [(.140, 0), (.138, .03), (.115, .085), (.06, .122), (.01, .130)], "#EEF4FA", "metal"), ball((0, 0, .150), .018, GOLD, "metal")])


def things():
    def cafe_():
        th = dict(menu=Menu(), sticker=Sticker(), page=page(), cheese=cheese(), jar=jar(), paper=paper(), tray=tray(), coins=[stage.coin() for _ in range(7)], burp=stage.coin(), sore=ball((0, 0, 0), .040, "#FF4B3E", "shiny"))
        th["puff"] = [ball((0, 0, 0), .018, "#FFFFFF", "soft") for _ in range(3)]
        for o in th["tray"].children:
            o.visible_shadow = False                                       # its shadow looked like a hole in his forehead
        return th
    return {"cafe": cafe_}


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


SHOULDER = (.12, -.05, .44)                                                # every arm goes over the edge of the table, not through it
PRESENT = [SHOULDER, (.20, -.22, .46), (.30, -.37, .55), (.40, -.53, .53), (.45, -.60, .56)]           # "our new menu": the tip beside the sticker
TRAY = [(-.13, .03, .44), (-.42, -.04, .40), (-.60, -.14, .66), (-.50, -.24, .94), (-.35, -.30, 1.00)]
FEED = [SHOULDER, (.21, -.20, .46), (.34, -.36, .57), (.43, -.50, .70), (.42, -.55, .84)]
PAT = [SHOULDER, (.21, -.20, .47), (.33, -.41, .68), (.43, -.49, .84), (.53, -.52, .87)]
GIVE = [SHOULDER, (.20, -.22, .46), (.27, -.40, .55), (.36, -.50, .64), (.48, -.50, .69)]
SHAKE = [SHOULDER, (.20, -.22, .47), (.26, -.42, .66), (.36, -.50, .86), (.49, -.50, .92)]
BLOW = [SHOULDER, (.27, -.13, .34), (.21, -.34, .31), (.13, -.52, .37), (.12, -.55, .50)]
REACH = [SHOULDER, (.20, -.22, .46), (.32, -.40, .54), (.42, -.55, .50), (.47, -.62, .50)]


def act(t, c, show):
    th, G = show.th, type("G", (), CUT)
    x, pip, miso = show.x["otto"], show.x["pip"], show.x["miso"]
    S, E = show.S, show.E
    at = lambda who, p: who.arm.matrix_basis @ Vector(p)  # noqa: E731
    bump = lambda a, n: math.sin(math.pi * min(1, max(0, (t - a) / n)))  # noqa: E731
    menu, phone = th["menu"], th["pip_phone"]
    bits.away(th["otto_phone"])
    wob = lambda k=1.0, f=5: (.010 * k * math.sin(t * f), 0, .014 * k * math.sin(t * f * 1.3))  # noqa: E731

    # ---- the menu. While it bites, it hangs on Otto's arm
    hang = G.BITE <= t < G.FREE
    if hang:
        d = t - G.BITE
        up = min(1, d / .22)
        p = steer(x, "arm1", np.array(GIVE) * (1 - up) + np.array(SHAKE) * up, 1, wave=(.07 * math.sin(d * 24) * up, 0, .05 * math.sin(d * 31) * up))
        tip = at(x, p[-1])
        M = menu.lay(t, show.cuts, tip + Vector((.02, 0, -.01)), 16 * math.sin(d * 24 - .7) * up)
    else:
        lead = None
        if t >= G.FREE and t < G.FREE + .24:                               # it lets go and drops back on the table
            k = (t - G.FREE) / .24
            lead = k
        M = menu.lay(t, show.cuts)
        if lead is not None:
            off = Vector((-.10, -.02, .42)) * (1 - lead * lead)
            menu.root.location += off; M = Matrix.Translation(off) @ M

    # ---- the sticker
    st = th["sticker"]
    belly = M @ Matrix.Translation((.004, -DEPTH / 2 - .020, FOOT + .108)) @ Matrix.Rotation(math.radians(5), 4, "Y")
    if t < G.PEEL:
        st.lay(belly, .07 + .015 * math.sin(t * 3))
    elif t < G.HUNGRY:
        k = float(np.clip((t - G.RIP) / .34, 0, 1))
        corner = st.lay(belly, .07 + .10 * min(1, max(0, (t - G.RIP + .30) / .3)) + .83 * k * k)
        if k >= 1:                                                         # and it is off: a wing holds it up
            q = pop(t, G.RIP + .34, .30)
            hand = Vector((CAFE + .13, -.45, .43)).lerp(Vector((CAFE + .30, -.43, .61)), q)
            st.lay(Matrix.Translation(hand + Vector((-.015, -.02, .07))) @ Matrix.Rotation(math.radians(14 + 8 * math.sin(t * 9)), 4, "Y"), .12, 0, .004 * math.sin(t * 12))
            corner = hand
        edge = M @ Vector((WIDE / 2 + .060, -DEPTH / 2, FOOT + .13))        # until then the wing waits at the edge of the card, never inside it
        wing(pip, "R", corner + Vector((.02, .02, -.01)) if k >= 1 else edge, pop(t, G.PEEL + .05, .25))
    else:
        k = (t - G.SPLAT + .30) / .30                                      # Pip throws it away, and it finds a forehead
        m = x.arm.matrix_basis @ x.b["bulb"].matrix @ x.rest["bulb"].inverted() @ Matrix.Translation((.02, wardrobe.front(.02, .935) - .012, .935)) @ Matrix.Rotation(math.radians(-9), 4, "X") @ Matrix.Rotation(math.radians(-9), 4, "Y")
        if k < 0:
            bits.away(st.o)
        elif k < 1:
            a, b = Vector((CAFE + .42, -.55, .95)), m.to_translation()
            st.lay(Matrix.Translation(a.lerp(b, k) + Vector((0, 0, .16 * math.sin(math.pi * k)))) @ Matrix.Rotation(math.radians(-400 * (1 - k)), 4, "Y"), .05, 0, .006)
        else:
            st.lay(m, .05 + .10 * bump(G.SPLAT, .3), 3.3)

    # ---- the phone
    here = None
    if t < G.WAITER:
        here, turn, size = Vector((CAFE + .275, -.40, .66 + .006 * math.sin(t * 3))), (-6, 6 + 3 * math.sin(t * 2.1), -34), 1.5
        here += Vector((.03, 0, .01)) * bump(.80, .5)
    elif G.SCAN <= t < G.CHEESE:
        k = pop(t, G.OPEN - .08, .30)
        here = Vector((CAFE + .20, -.47, .58)).lerp(Vector((CAFE + .30, -.47, .595)), k)
        turn, size = (-4, 4 * math.sin(t * 2.4) * k, -82 * (1 - k) + 2), 1.55 + .15 * k
    elif G.READ <= t < G.ADDR:
        here, turn, size = Vector((CAFE + .52 + .17, -.38, .665 + .008 * math.sin(t * 2))), (-10, -4, 200), 1.5
    elif G.ADDR <= t < G.FRENCH:
        here, turn, size = Vector((CAFE - .332 + .004 * math.sin(t * 1.7), -1.10, .885 + .004 * math.sin(t * 2.3))), (-2, 2.5 + 1.5 * math.sin(t * 1.3), 0), 2.08
    if here is None:
        bits.away(phone, th["shine"])
    else:
        bits.put(phone, here, turn, size)
        th["shine"].location = here + Vector((.02, -.12, .02))
        low = here + Vector((.01, .036, -.060 * size))
        if G.READ <= t < G.ADDR:
            wing(pip, "L", low + Vector((.03, -.01, .0)), 1)
            wing(pip, "R", M @ Vector((WIDE / 2 + .035, -.03, LIP + HEAD * .5)), 1, drop=.0)     # the other wing keeps the menu away, flat on its cheek
        else:
            wing(pip, "R", low, 1)
    back, mouth, dots, *words = th["page"]
    for o in th["page"]:
        if o.parent is None:
            o.parent = phone
    on = t >= G.OPEN and here is not None
    read = t >= G.ADDR
    back.hide_render = not on
    for o, z in ((mouth, .022), (dots, -.050)):
        o.location = (0, 0, z) if on and (not read or o is dots and t < G.WORDS[0] - .05) else (0, 0, -40)
    q = .55 + .45 * math.sin((t - G.OPEN) * 9)
    mouth.scale = (1 + .08 * q, 1, .45 + .75 * q)
    dots.location.x = .003 * math.sin(t * 15)
    for o, a in zip(words, G.WORDS):
        k = pop(t, a - .05, .22)
        o.scale = (max(k, .001),) * 3
        o.hide_render = not read or k <= 0

    # ---- Otto: the tray, the cheese, the sore arm
    if G.WAITER <= t < G.SCAN:
        p = steer(x, "arm6", TRAY, 1, ((0, 0, -1), (0, 0, 1)), wob(.8, 3))
        bits.put(th["tray"], at(x, p[-1]) + Vector((.0, .0, .030)), (4 * math.sin(t * 3.1), 5 * math.sin(t * 2.7), 0), 1.0)
        steer(x, "arm1", PRESENT, pop(t, G.WAITER + .10, .40), wave=(.02 * math.sin(t * 7), 0, .02 * math.sin(t * 6)))
    else:
        bits.away(th["tray"])
    if G.CHEESE <= t < G.READ:
        sprinkle = .020 * math.sin(t * 13) * (t < G.SNAP)
        gone = pop(t, G.SNAP + .06, .22)
        p = steer(x, "arm1", np.array(FEED) + np.linspace(0, 1, 5)[:, None] * np.array((-.01, .04, .10)) * gone, 1, wave=(.02 * math.sin(t * 6), 0, sprinkle))
        if t < G.SNAP:
            bits.put(th["cheese"], at(x, p[-1]) + Vector((.055, -.030, .012)), (0, 10 + 300 * sprinkle, 0), 1.15)
        else:
            bits.away(th["cheese"])
    else:
        bits.away(th["cheese"])
    if G.FRENCH <= t < G.WINK:                                             # one arm on his chest, as if it hurt him
        steer(x, "arm1", [SHOULDER, (.26, -.14, .32), (.18, -.35, .34), (.08, -.42, .40), (.04, -.36, .45)], pop(t, S("f1", -.12), .35), wave=wob(.6))
    if G.HUNGRY <= t < G.BITE - .22:
        k = pop(t, G.TURN + .30, .40)
        pat = .05 * max(0, math.sin((t - S("h1")) * 9)) * (t > S("h1"))
        steer(x, "arm1", PAT, k, wave=(.0, 0, -pat))
        steer(x, "arm6", [(-.12, -.05, .44), (-.36, -.16, .36), (-.48, -.30, .56), (-.40, -.36, .80), (-.34, -.34, .90)], k, wave=wob(1.5, 8))
    elif G.BITE - .22 <= t < G.BITE:
        steer(x, "arm1", GIVE, 1, wave=wob(1, 20))
    elif G.FREE <= t < G.PAPER:
        k = pop(t, G.FREE, .28)
        steer(x, "arm1", np.array(SHAKE) * (1 - k) + np.array([SHOULDER, (.20, -.20, .47), (.32, -.32, .66), (.30, -.34, .86), (.34, -.34, 1.00)]) * k, 1, wave=(.03 * math.sin(t * 30) * (1 - .5 * k), 0, .02 * math.sin(t * 23)))
    elif t >= G.LAST:                                                      # it still hurts
        want = pop(t, G.BURP + .70, .32) * (1 - pop(t, G.BURP + 1.22, .22))
        p = np.array(BLOW) * (1 - want) + np.array(REACH) * want
        steer(x, "arm1", p, 1, ((0, 0, -1), (0, -.4, 1)), wob(.5, 3))
    if t >= G.FREE and not G.PAPER <= t < G.LAST:
        k = pop(t, G.FREE + .05, .30) * (1 + .16 * math.sin(t * 9))
        bits.put(th["sore"], at(x, x.tip["arm1"][-1]), (0, 0, 0), max(.01, k))
    else:
        bits.away(th["sore"])
    breath = (t - G.LAST) % .95
    blow = t >= G.LAST and not G.BURP - .05 < t < G.BURP + 1.35 and t < E("j1", 3.3) - .7
    for i, o in enumerate(th["puff"]):
        d = breath - .28 - i * .10
        if blow and 0 < d < .34:
            bits.put(o, bits.on(x, "head", (.02 + .05 * (i - 1) * d, -.29 - .45 * d, .555 + .02 * i - .10 * d)), (0, 0, 0), .5 + 2.2 * d)
        else:
            bits.away(o)
    if blow:
        k = min(1, max(0, (breath - .18) / .12)) * min(1, max(0, (.85 - breath) / .12))
        x.face(round=1.0 * k, open=.26 * k, smile=-.3)

    # ---- the tips, and where they go
    jar_ = Vector((CAFE + JAR[0], JAR[1], TOP))
    if G.ADDR <= t < G.FRENCH or G.PAPER <= t < G.LAST:
        bits.away(th["jar"], *th["coins"])
    else:
        rattle = (G.GULP - .05 < t < G.GULP + .65) * 7 * math.sin(t * 50)
        bits.put(th["jar"], jar_, (0, rattle, 8))
        m = menu.mouth(M)
        for i, o in enumerate(th["coins"]):
            k = (t - G.GULP - .085 * (6 - i)) / .24
            rest = jar_ + Vector((.022 * math.cos(i * 2.4), .022 * math.sin(i * 2.4), .022 + .0155 * i))
            if k <= 0:
                bits.put(o, rest, (82 + 9 * math.sin(i * 3), 9 * math.cos(i * 2), 40 * i), .95)
            elif k < 1:
                bits.put(o, rest.lerp(m, k) + Vector((0, 0, .34 * math.sin(math.pi * k))), (82 + 300 * k, 200 * k, 40 * i), .95)
            else:
                bits.away(o)

    # ---- paper
    if G.PAPER <= t < G.FULL:
        k = pop(t, E("i1", -.30), .42)
        paw = at(miso, miso.tip["paw"][-1])
        held = Vector((CAFE + .345, -.30, .59))
        bits.put(th["paper"], (paw + Vector((.03, -.05, -.08))).lerp(held, min(1, k)), (-6, 6 * (1 - k) + 3 * math.sin(t * 2.6), 8 * (1 - k)), .98)
        wing(pip, "R", Vector(held) + Vector((.045, .012, -.10)), pop(t, E("i1", -.50), .40))
    else:
        bits.away(th["paper"])

    # ---- a coin comes back
    d = t - G.BURP
    if d < 0:
        bits.away(th["burp"])
    else:
        a, b = Vector((CAFE + .05, -.42, .76)), Vector((CAFE - .17, -.50, TOP + .046))
        k = min(1, d / .46)
        p = a.lerp(b, k) + Vector((0, 0, .40 * 4 * k * (1 - k)))
        if k >= 1:                                                         # it spins, and then lies down
            q = d - .46
            p += Vector((-.05 * min(1, q / .5), 0, .05 * max(0, math.sin(math.pi * min(1, q / .20)))))
            flat = min(1, max(0, (q - .25) / .55))
            p.z -= .038 * flat ** 2
            bits.put(th["burp"], p, (88 * flat ** 2, 0, 900 * q * (1 - .55 * min(1, q))if flat < 1 else 20), 1.0)
        else:
            bits.put(th["burp"], p, (0, 620 * k, 20), 1.0)
