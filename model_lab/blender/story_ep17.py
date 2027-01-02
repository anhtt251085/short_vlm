"""Season 1, episode 17, "Free Wi-Fi, Free Trouble": a free signal jumps out of Otto's router and wants to hug everything that Pip has.

How the trick comes out: Pip asks the staff for the name of the Wi-Fi, and there is none. Everything stops, all three look at the signal, then
at the corner, where Otto has become a lamp. His antenna still blinks. The signal is a silent fourth character, see `Signal` and FEEL.
The place is the cafe of episode 4, in the evening and seen from other sides. Run it with show.py.
"""

import math

import bits
import bpy
import locations
import numpy as np
import rig
import stage
import story_ep04
import trio
import wardrobe
from kit import ball, box, circle, cyl, gradient, lathe, light, lin, paint, plate, sheet, tube
from mathutils import Euler, Matrix, Vector
from stage import holder, pop
from story_ep04 import CAFE, TOP, steer, wing
from story_ep11 import moth

PAUSES = {"a1": .80, "b1": .50, "c1": .42, "d1": .45, "e1": .42, "f1": 2.92, "g1": .55, "h1": 1.75, "i1": .95, "j1": 1.75, "k1": .55, "l1": .55}
MOVES = ("otto_phone", "pip_phone")
CUT, FEEL = {}, []
OZ, PIP = (-.56, .16, 0), (.57, .14, 0)
DESK, CAT = (-.72, .60, 0), (.06, 1.72, .50, 0)                            # where Pip asks, and where Miso works
CORNER, LAMP = (-2.26, 1.00, 0), (-3.06, 1.02)                             # two lamps
BLUE = "#1F86FF"


def ride(t, a, b):
    """The same ease as the camera's, so whoever runs stays in the picture."""
    k = min(1.0, max(0.0, (t - a) / (b - a)))
    return k * .5 + .5 * (k * k * (3 - 2 * k))


def ease(t, a, b):
    k = min(1.0, max(0.0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def script(S, E):
    c = CUT
    c |= dict(OUT=.16, RUN=S("b1", -.38), PASS=S("c1", -.28), ASKS=S("d1", -.32), MAIL=S("e1", -.28), SLIDE=E("e1", .38))
    c |= dict(FINS=c["SLIDE"] + 1.15, DESK=S("f1", -.26), WINK=S("g1", -.34), STOP=E("g1", .08))
    c |= dict(THAW=c["STOP"] + .95, TURN=E("h1", -.25), LAMP=S("i1", -.62), CLICK=E("i1", .30), FOUND=E("i1", .95), TIP=S("j1", -.34), CAKE=S("k1", -.36), HUG=S("l1", -.36), SHUT=E("l1", .10))
    G, END = type("G", (), c), E("l1", 2.45)
    wide, reach, rest, up = "wide", "reach", "rest", "up"
    FEEL[:] = [
        # out of the router, with open arms
        (0, dict(at=(.02, -.26, TOP + .05), yaw=6, size=.30, L=up, R=up, look=(0, .6), lids=.1, grin=.5, run=0, pitch=0, tilt=0, legs=0)), (G.OUT, dict(size=.66, at=(.02, -.26, TOP + .09), L=wide, R=wide, grin=1.1, look=(0, 0), lids=0, hop=1, speed=1.2)), (S("a1", .35), dict(tilt=-8, L=up)), (S("a1", .7), dict(tilt=7, L=wide, R=up)),
        (E("a1", -.62), dict(yaw=42, look=(.8, .2), tilt=0, L=reach, R=reach, grin=1.2, hop=1)), (E("a1", -.05), dict(pitch=16, at=(.10, -.28, TOP + .12), hop=1)),
        (G.RUN, dict(size=.92, yaw=52, pitch=14, L=reach, R=reach, look=(.5, .1), grin=1.1, run=1, tilt=0, legs=1)),
        (G.PASS, dict(yaw=-52, look=(-.5, .1))),
        (G.ASKS, dict(yaw=0, pitch=10, L="card", R=wide, look=(-.5, .2), grin=1.2, size=1.0)), (S("d1", .9), dict(look=(0, 0), tilt=8)),
        (G.MAIL, dict(run=0, at=(0, 0, -9))),
        (G.SLIDE, dict(yaw=58, pitch=18, L=reach, R=reach, look=(.6, 0), size=.92, tilt=0, run=1)), (G.FINS, dict(yaw=-50, look=(-.6, 0))),
        (G.DESK, dict(at=(-2.3, .62, 0), yaw=46, pitch=14, L=reach, R=reach, look=(.6, .1), run=1, size=1.0, grin=1.0)),
        (G.STOP, dict(at=(-1.40, .50, .05), yaw=30, pitch=5, L="grab", R="grab", look=(.6, .2), run=0, grin=1.15)),
        (S("h1", -.40), dict(look=(.1, .3))), (S("h1", .05), dict(pitch=0, at=(-1.36, .50, 0), yaw=18, L="shy", R="shy", grin=.45, look=(.5, .3), lids=.1)), (S("h1", .75), dict(L="hello", look=(0, .1), tilt=7)), (G.TURN, dict(R="there", L="shy", look=(-.9, .1), yaw=-14, tilt=-5, grin=.8)),
        (G.LAMP, dict(at=(-.9, .80, 0), size=.80, yaw=-50, pitch=10, L=reach, R=reach, look=(-.7, .3), grin=1.2, tilt=0, run=0, lids=0)),
        (G.TIP, dict(at=(0, 0, -9))),
        (G.HUG, dict(at=(-.03, .12, .36), size=.80, yaw=-16, pitch=0, tilt=-15, look=(-.5, 0), lids=1, grin=1.0, legs=0)), (S("l1", .55), dict(tilt=-19)), (E("l1", -.1), dict(tilt=-13)), (G.SHUT + .5, dict(tilt=-18)), (G.SHUT + 1.2, dict(tilt=-14, lids=.5, look=(.3, 0))), (G.SHUT + 1.55, dict(lids=1)),
    ]
    far = dict(at=(4.6, .1, 0))
    return dict(
        end=END, wear="router", light="evening", cast={"evening cafe": ("pip", "otto", "miso")},
        shots=[
            (0, ("evening cafe", (.04, -3.60, 1.08), (.03, -3.34, 1.05), (.01, 0, .82), (.01, 0, .82), 41, 4.5)),                # it comes out of a toy
            (G.RUN, ("evening cafe", (-1.50, -3.75, .72), (1.24, -3.75, .76), (-1.50, -1.05, .72), (1.24, -1.05, .72), 37, 4.5)),      # along with them
            (G.PASS, ("evening cafe", (.26, -2.90, 1.08), (.30, -2.70, 1.08), (.34, .1, .88), (.36, .1, .88), 46, 3.6)),
            (G.ASKS, ("evening cafe", (-.62, -2.20, .86), (-.62, -3.80, .86), (-.64, .3, .80), (-.64, -1.2, .80), 41, 4.0)),             # towards us
            (G.MAIL, ("evening cafe", (.35, -2.55, 1.02), (.45, -2.30, 1.00), (.98, 0, .84), (.98, 0, .84), 50, 3.0)),                      # hugging the post
            (G.SLIDE, ("evening cafe", (-.30, -3.55, .66), (.42, -3.45, .66), (-.42, -.28, .74), (.52, -.28, .74), 40, 4.5)),            # over the table
            (G.FINS, ("evening cafe", (1.55, -1.75, 1.20), (.66, -1.75, 1.20), (1.42, 1.5, .98), (.56, 1.5, .98), 46, 5.0)),               # behind the counter, like a shark
            (G.DESK, ("evening cafe", (-.42, -2.40, 1.20), (-.44, -2.25, 1.20), (-.58, 1.0, .88), (-.58, 1.0, .88), 42, 5.0)),
            (G.WINK, ("evening cafe", (-.16, -.55, 1.32), (-.13, -.39, 1.32), (.06, 1.70, 1.19), (.06, 1.70, 1.19), 50, 3.0)),
            (G.STOP, ("evening cafe", (-.82, -2.75, .98), (-.82, -2.75, .98), (-.80, 1.0, .78), (-.80, 1.0, .78), 41, 6.0)),             # nobody moves
            (G.LAMP, ("evening cafe", (-2.50, -2.20, 1.00), (-2.46, -2.05, 1.00), (-2.58, 1.0, .82), (-2.52, 1.0, .82), 43, 4.5)),
            (G.TIP, ("evening cafe", (.42, -.70, 1.30), (.38, -.58, 1.30), (.10, 1.70, 1.12), (.10, 1.70, 1.12), 46, 3.0)),
            (G.CAKE, ("evening cafe", (.30, -2.10, .90), (.26, -1.92, .90), (.44, 0, .80), (.44, 0, .80), 50, 3.2)),
            (G.HUG, ("evening cafe", (.02, -3.55, 1.00), (.02, -3.30, 1.00), (.02, 0, .80), (.02, 0, .80), 37, 4.5)),
        ],
        pip=[
            (0, dict(at=PIP, phone=1, R="high", screen=1, L="chest", mood="happy", to=(-24, -18, 2), tilt=-5)), (G.OUT + .06, dict(mood="joy", hop=True, L="up", nod=-4, tilt=4)), (S("a1", .5), dict(mood="happy", tilt=-5, L="high")), (E("a1", -.55), dict(mood="unsure", tilt=4, L="chest", nod=3)), (E("a1", -.05), dict(mood="shock", tilt=0, nod=-6, hop=True, L="up")),
            (G.RUN, dict(mood="scared", to=(-52, -20, 0), L="high", R="out", phone=0, tilt=0, nod=0)), (S("b1", .35), dict(to=(-24, -8, 0), mood="scared")), (S("b1", .95), dict(to=(-56, -22, 2), tilt=5)),
            (G.PASS, dict(mood="shock", to=(20, 14, 0), L="up", R="high", tilt=0)),
            (G.ASKS, dict(mood="shock", to=(14, 16, 4), L="down", R="high", tilt=-3)), (S("d1", .55), dict(mood="scared", to="us", nod=-4, tilt=4)), (S("d1", 1.1), dict(to=(12, 16, 2), tilt=-5)), (E("d1", -.1), dict(to="us", mood="shock")),
            (G.MAIL, far), (G.SLIDE, dict(mood="joy", to=(0, 0, 0), L="up", R="up", nod=-52, tilt=0)), (G.FINS, dict(mood="scared", to=(8, 14, 0), nod=-4, L="up", R="up")),
            (G.DESK, dict(at=(*DESK[:2], 30), mood="worried", to=(-24, 16, 4), L="talk", R="down", nod=0, tilt=-4)), (S("f1", .35), dict(mood="happy", tilt=5, nod=5)), (S("f1", .95), dict(tilt=-4, nod=0)), (E("f1", -.05), dict(mood="happy", tilt=3)),
            (G.WINK, far), (G.STOP, dict(at=(-.78, .60, 26), mood="shock", to=(-26, 18, 4), L="talk", R="down", nod=-3, tilt=3)),
            (S("h1", -.45), dict(to=(-62, -22, 0), mood="doubt", tilt=0, L="chest", speed=.6)), (S("h1", .30), dict(mood="unsure", tilt=6, nod=2)), (S("h1", .8), dict(mood="doubt", tilt=-5, R="out")), (G.TURN + .22, dict(to=(-58, -26, 2), mood="shock", tilt=0, nod=-2)),
            (G.LAMP, far), (G.CAKE, dict(at=(.46, .10, 0), phone=0, mood="joy", to=(-6, -4, -12), L="down", R="down", nod=6, tilt=-8)), (S("k1", .1), dict(mood="happy", to="us", tilt=6, nod=0)), (S("k1", .8), dict(tilt=-6, nod=3)), (E("k1", -.3), dict(tilt=4)),
            (G.HUG, dict(at=(.66, .12, 0), mood="happy", to=(-24, -18, 2), tilt=-4)), (S("l1", .7), dict(to=(-20, -14, 0), tilt=4)), (E("l1", -.05), dict(to=(-6, -4, -14), mood="joy", nod=7)), (G.SHUT + .45, dict(to="us", nod=0, tilt=5)), (G.SHUT + 1.05, dict(mood="sly", tilt=-5)), (G.SHUT + 1.7, dict(mood="happy", tilt=3)),
        ],
        otto=[
            (0, dict(at=OZ, phone=0, front="up", side="up", mood="proud", to="us", tilt=-5, nod=-4)), (S("a1", -.05), dict(mood="greedy", hop=True, tilt=6, nod=-8)), (S("a1", .45), dict(mood="proud", tilt=-6, nod=2, front="give")), (E("a1", -.65), dict(front="up", side="up", tilt=7, nod=-6, hop=True)), (E("a1", .02), dict(mood="smug", to=(18, 18, 0), tilt=0, nod=2)),
            (G.RUN, far), (G.PASS, dict(at=(.66, .06, 0), mood="sweet", to=(14, 14, 4), front="give", side="chin", tilt=6, nod=0)), (S("c1", .25), dict(to="us", tilt=-7, nod=3)), (S("c1", .75), dict(mood="smug", to=(-20, -18, 2), tilt=5, nod=-2)), (E("c1", -.2), dict(mood="sweet", to="us", tilt=-4, nod=2)),
            (G.ASKS, far), (G.MAIL, dict(at=(.98, .05, 0), mood="sweet", to=(-4, 0, -12), front="hug", side="hug", tilt=-8, nod=6)), (S("e1", .1), dict(to="us", tilt=8, nod=-2)), (S("e1", .7), dict(tilt=-9, nod=4, mood="greedy")), (E("e1", -.25), dict(tilt=6, mood="sweet")), (E("e1", .03), dict(mood="shock", to=(0, 0, -16), nod=6, tilt=0)),
            (G.SLIDE, far),
            (G.LAMP, dict(at=CORNER, mood="shock", to=(18, 18, 0), nod=0, tilt=0, front="floor", side="floor")), (G.LAMP + .30, dict(to="us", mood="calm")), (S("i1", -.02), dict(mood="calm")), (E("i1", .08), dict(to=(0, 20, 4), mood="sneaky")), (G.CLICK, dict(to="us", mood="proud")), (G.FOUND, dict(mood="shock", to=(0, 20, 0))), (G.FOUND + .45, dict(to=(0, 0, 0), mood="panic")),
            (G.TIP, far), (G.HUG, dict(at=(-.50, .18, 0), mood="panic", to="us", nod=0, tilt=-4, shake=.5)), (S("l1", .5), dict(tilt=5, nod=-3)), (S("l1", 1.0), dict(tilt=-5, nod=2)), (G.SHUT, dict(mood="panic", to=(0, 18, 4), tilt=0, nod=0)), (G.SHUT + .6, dict(to=(0, -18, 2))), (G.SHUT + 1.1, dict(to="us", mood="sad")), (G.SHUT + 1.7, dict(to=(0, 12, 8), mood="sulk")),
        ],
        miso=[
            (0, dict(at=CAT, mood="bored", to=(-14, -10, -6), nod=6)), (G.DESK, dict(mood="bored", to=(-18, -8, -8), nod=7, tilt=0)), (S("f1", .5), dict(mood="dry", to="pip", nod=3)),
            (G.WINK, dict(mood="dry", to=(-24, -12, 0), nod=2, tilt=-3)), (S("g1", .15), dict(tilt=3, nod=4)), (S("g1", .75), dict(mood="calm", to="us", tilt=-3, nod=2)), (E("g1", -.05), dict(mood="bored", tilt=2)),
            (G.STOP, dict(mood="dry", to=(-26, -12, 0), nod=2, tilt=0)), (S("h1", -.20), dict(to=(-44, -16, 0), mood="wide", nod=3, speed=.6)), (G.TURN + .30, dict(to=(-48, -20, 2), mood="dry", tilt=-5)),
            (G.TIP, dict(mood="calm", to="us", tilt=-4, nod=0)), (S("j1", .5), dict(tilt=4, nod=5, mood="kind")), (S("j1", 1.15), dict(tilt=-3, nod=2, mood="calm")), (E("j1", .0), dict(mood="dry", nod=4)),
            (G.CAKE, dict(at=(4.6, 1.7, .4, 0))),
        ],
        tips=[(S("d1", .02), E("e1", -.15), "Clue: Wi-Fi that wants your email password"), (S("j1", -.05), E("j1", .42), "Ask the staff for the network name")],
        cues=[(G.OUT - .02, "boing"), (G.OUT + .25, "ting", .6), (E("a1", -.05), "shock", .5), (G.RUN, "rush"), (S("b1", .6), "step", .6), (G.PASS, "cut"), (G.PASS + .45, "rush", .5), (G.ASKS, "cut"), (G.ASKS + .15, "pop"), (G.MAIL, "cut"), (E("e1", -.10), "squeak", .5),
              (G.SLIDE, "rush"), (G.SLIDE + .22, "slide"), (G.SLIDE + .62, "pop", .7), (G.SLIDE + .80, "splat", .7), (G.FINS, "cut"), (G.FINS + .10, "step", .8), (G.FINS + .62, "step", .8), (G.DESK, "cut"), (G.WINK, "cut", .6), (S("g1", -.12), "freeze", .9),
              (G.TURN + .15, "ting", .5), (G.LAMP, "cut", .5), (G.LAMP + .25, "pulse", .5), (G.CLICK, "lock", .7), (G.CLICK + .5, "pulse", .5), (G.FOUND, "squeak", .5), (G.TIP, "cut"), (E("j1", -.1), "ting", .5), (G.CAKE, "cut"), (G.HUG, "splat"), (G.HUG + .05, "squeak", .6), (G.SHUT, "boing", .6), (G.SHUT + .55, "chomp", .6), (G.SHUT + 1.25, "pulse", .4)],
        moods=[(0, 2), (G.RUN, 2), (G.TIP, 1), (G.HUG, 2)],
        silent=[(S("g1", -.10), G.TIP)],
        places=[(0, END, "cafe", True)],
    )


# ------------------------------------------------------------------ the cafe, in the evening

def evening():
    """The cafe of episode 4 after sunset: a dark blue street, candles, a string of lights, side walls, and a corner for a lamp."""
    X, wall = CAFE, 2.30
    old = set(bpy.context.scene.collection.objects)
    keep, story_ep04.stool = story_ep04.stool, lambda x, y: None             # the stools stood where the chase runs
    try:
        out = story_ep04.cafe()
    finally:
        story_ep04.stool = keep
    dusk = {"#F2A47A_soft": "#5E5A86", "#F7D98B_soft": "#6E6A93", "#9CCFC0_soft": "#4F6A8C", "#F0B5B0_soft": "#735C8C", "#B5513F_soft": "#332F58", "#8A5A3A_soft": "#2F2C50", "#3F7568_soft": "#28365A", "#A8524E_soft": "#3A2F58", "#6FAF5E_soft": "#2E4A5C", "#FFF6D8_lit": None}
    glass = gradient("#F08A6C", "#22306E")
    for o in set(bpy.context.scene.collection.objects) - old:
        for s in getattr(o, "material_slots", ()):
            if s.material and s.material.name.startswith("sky"):
                s.material = glass
            elif s.material and s.material.name in dusk:
                n = dusk[s.material.name]
                s.material = paint(n, "matt") if n else paint("#FFC65A", "glow")
    ball((X - 1.36, wall - .060, 2.13), (.075, .006, .075), "#FFF4D0", "glow")
    for x, z in ((-1.56, 1.96), (-1.18, 1.98), (-1.10, 2.26), (-.86, 2.06), (-.50, 2.22)):
        ball((X + x, wall - .060, z), (.012, .004, .012), "#FFFFFF", "glow")
    for s in (-1, 1):                                                      # side walls, so the camera may turn
        box((X + s * 3.5, .4, 1.75), (.1, 4.2, 3.7), "#F3DDB4", "plaster", r=0); box((X + s * 3.44, .4, .46), (.03, 4.2, .92), "#3E7F6B", "matt", r=.006); box((X + s * 3.42, .4, .94), (.07, 4.2, .05), "#2F6555", "matt", r=.01)
    p = [(X - 3.4 + i * .17, wall - .16 - .02 * (i % 2), 2.93 - .16 * math.sin(math.pi * ((i * .17) % 1.36) / 1.36)) for i in range(41)]
    tube(p, .006, "#2E3A3A", smooth=False)
    for i, q in enumerate(p[1::2]):
        ball((q[0], q[1], q[2] - .045), .030, ("#FFC46B", "#FF8F6B", "#FFE08A")[i % 3], "glow")
    # a picture over the corner: a sea shell
    f = X - 2.62
    box((f, wall - .07, 1.90), (.62, .05, .62), "#9A6238", "woodx", r=.014); box((f, wall - .10, 1.90), (.50, .02, .50), "#FFF1D6", "linen", r=.004)
    for i in range(7):
        a = math.radians(-54 + 18 * i)
        tube([(f, wall - .115, 1.74), (f + .24 * math.sin(a) * .95, wall - .118, 1.74 + .30 * math.cos(a))], .020, ("#F0826A", "#F7B08A")[i % 2], "matt")
    for x, y, z in ((X - 1.48, 1.02, TOP), (X + 2.15, 1.10, .708)):           # candles in a glass
        cyl((x, y, z + .03), .034, .06, "#FFF6E0", "lamp"); lathe((x, y, z), [(.050, 0), (.054, .10), (.056, .105), (.050, .10)], "#FFD9A0", "glass"); ball((x, y, z + .080), (.010, .010, .022), "#FFC24A", "glow")
    light((X - 1.48, .95, TOP + .22), 1.6, "#FFB060", .05)
    return out


locations.SETS["evening cafe"] = (CAFE, evening)
locations.LIGHT["evening"] = {"evening cafe": [(74, "#FFD2A0"), (30, "#8FA8FF"), (74, "#FFAA5E"), (58, "#A79BFF")], "sky": {"evening cafe": ("#8C86C0", .24)}}


# ------------------------------------------------------------------ what Otto wears: a router with an antenna

def glowing(name, colour, glow, finish="shiny"):
    """A paint whose own light can be turned up and down."""
    m = paint(colour, finish).copy(); m.name = name
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (*lin(glow), 1)
    return m, b.inputs["Emission Strength"]


LIT = {}


def router_hat(root, body):
    hat = trio.empty("hat", (0, .095, 1.235), root); hat["bone"] = "bulb"; hat.rotation_euler = (math.radians(-9), math.radians(-5), 0)
    trio.put(box((0, 0, .035), (.34, .24, .085), "#F7FAFC", "shiny", r=.026), hat); trio.put(box((0, -.118, .030), (.26, .012, .040), "#26304A", "shiny", r=.006), hat)
    for i, c in enumerate(("#55F08A", "#55F08A", "#FFC533")):
        trio.put(ball((-.07 + i * .07, -.126, .030), (.011, .006, .011), c, "glow"), hat)
    trio.put(cyl((.105, .03, .080), .022, .03, "#26304A", "matt"), hat); trio.put(tube([(.105, .03, .08), (.108, .03, .36)], .0125, "#26304A", "shiny"), hat)
    tip = ball((.108, .03, .385), .037, "#FF3B30", "shiny")
    m, LIT["tip"] = glowing("antenna tip", "#C4201C", "#FF4B3A"); tip.data.materials[0] = m
    trio.put(tip, hat)
    LIT["strap"] = tube(trio.ring_path(wardrobe.HEAD, (0, .18), 1.10, off=.006), .012, "#26304A", "leather", closed=True); trio.put(LIT["strap"], root, "bulb")


wardrobe.COSTUME["router"] = router_hat


# ------------------------------------------------------------------ the signal

def spring(dt, w):
    return 0.0 if dt <= 0 else 1 - math.exp(-.85 * w * dt) * (math.cos(w * dt) + .85 * math.sin(w * dt))


HAND = dict(wide=(.66, -.18, .72), up=(.50, -.10, 1.02), reach=(.24, -.66, .62), rest=(.40, -.10, .20), card=(.56, -.20, .66), grab=(.17, -.70, .66), shy=(.11, -.34, .17), hello=(.50, -.22, .84), there=(.72, -.12, .62))      # the hand on our right; the other one is its mirror
R_, MID = .225, .42                                                        # the head is the dot of the sign, and so high


class Signal:
    """Three arcs and a dot, as on every phone: the dot is a grinning head, the arcs stand on it like hair. Arms like rubber, red shoes."""
    KEYS = dict(at=8, yaw=9, size=10, L=10, R=10, look=13, lids=14, grin=12, run=20, pitch=9, tilt=8, legs=20)

    def __init__(self):
        skin, self.power = glowing("signal", BLUE, BLUE)
        self.power.default_value = .30

        def blue(o, m=skin):
            o.data.materials[0] = m
            return o
        r = R_
        parts = [blue(ball((0, 0, 0), r, BLUE, "shiny"))]
        on = lambda x, z, d=.004: -math.sqrt(max(r * r - x * x - z * z, .0004)) - d  # noqa: E731
        # a grin that lies on the round head
        low, high = lambda u: -.145 + .105 * (2 * u - 1) ** 2, lambda u: -.040 + .018 * (2 * u - 1) ** 2  # noqa: E731

        def skinny(x0, lo, hi, d, colour, finish="matt", nu=25, nv=9):
            def f(u, v):
                x = (2 * u - 1) * x0; z = lo(u) * (1 - v) + hi(u) * v
                return x, -np.sqrt(np.maximum(r * r - x * x - z * z, .0004)) - d, z
            return sheet(f, nu, nv, colour, finish, thick=.004)
        self.mouth = holder("mouth", [skinny(.150, low, high, .004, "#14204F"), skinny(.138, lambda u: high(u) - .036 * (1 - .8 * (2 * u - 1) ** 4), lambda u: high(u) - .004, .009, "#FFFFFF", "shiny"), skinny(.075, lambda u: low(u) + .006, lambda u: low(u) + .034 * (1 - (2 * u - 1) ** 2) + .007, .008, "#FF6E8C")])
        self.small = holder("small mouth", [tube([(x, on(x, -.085 + .5 * x * x * 4) - .004, -.085 + 2.0 * x * x) for x in np.linspace(-.075, .075, 9)], .011, "#14204F")])
        for s in (-1, 1):
            parts.append(ball((s * .165, on(.165, -.03) + .030, -.030), (.032, .022, .022), "#FF8FB0", "soft"))
        self.eyes = []
        for s in (-1, 1):
            e = holder("eye", [ball((0, 0, 0), .078, "#FFFFFF", "shiny")])
            p = holder("pupil", [ball((0, -.060, 0), (.038, .022, .044), "#10142E", "shiny"), ball((.013, -.081, .018), (.012, .005, .014), "#FFFFFF", "glow"), ball((-.012, -.080, -.014), (.006, .004, .007), "#FFFFFF", "glow")]); p.parent = e
            a = np.linspace(0, math.pi / 2, 10)
            lid = lathe((0, 0, 0), [(.0845 * math.cos(q), .0845 * math.sin(q)) for q in a[:-1]] + [(.002, .0845)], "#1668D8", "shiny"); lid.parent = e
            e.location = (s * .082, -.160, .078); self.eyes.append((e, p, lid))
        self.head = holder("head", [*parts, self.mouth, self.small, *[e[0] for e in self.eyes]])
        self.arcs, self.glow = [], []
        for i, q in enumerate((.37, .525, .68)):
            m, k = glowing(f"arc {i}", BLUE, "#3FA0FF")
            a = np.radians(np.linspace(-45, 45, 33))
            o = blue(tube([(q * math.sin(x), 0, q * math.cos(x)) for x in a], .056, BLUE, "shiny", smooth=False), m)
            ends = [blue(ball((s * q * math.sin(a[-1]), 0, q * math.cos(a[-1])), .056, BLUE, "shiny"), m) for s in (-1, 1)]
            self.arcs.append(holder("arc", [o, *ends])); self.glow.append(k)
        self.arms, self.hands, self.legs, self.shoes = [], [], [], []
        for s in (-1, 1):
            a = bits.Cable(.030, BLUE, 26); blue(a.o); self.arms.append(a)
            g = "#FFFFFF"
            self.hands.append(holder("hand", [ball((0, 0, 0), (.062, .046, .060), g, "shiny"), *[ball((.030 * (i - 1), -.004, .062 - .008 * abs(i - 1)), (.020, .020, .034), g, "shiny") for i in range(3)], ball((-s * .062, -.006, .012), (.030, .020, .020), g, "shiny"), cyl((0, 0, -.052), .044, .022, "#E8483F", "shiny")]))
            a = bits.Cable(.026, BLUE, 12); blue(a.o); self.legs.append(a)
            self.shoes.append(holder("shoe", [ball((0, -.030, .034), (.050, .088, .040), "#E8403A", "shiny"), box((0, -.030, .010), (.096, .176, .022), "#FFFFFF", "shiny", r=.010)]))
        self.coil = [bits.Cable(.044, BLUE, 170) for _ in range(2)]
        for q in self.coil:
            blue(q.o)
        self.root = holder("signal", [self.head, *self.arcs, *[a.o for a in self.arms + self.legs], *self.hands, *self.shoes])
        self.lamp = light((CAFE, 0, -5), 3, "#4FA4FF", .10)

    def get(self, k, t, cuts):
        v = None
        for t0, b in FEEL:
            if t < t0 - 1e-6:
                break
            if k in b:
                to = np.array(HAND[b[k]] if isinstance(b[k], str) else b[k], float)
                s = 1.0 if v is None or any(abs(t0 - c) < .02 for c in cuts) else spring(t - t0, self.KEYS[k] * b.get("speed", 1))
                v = to if v is None else v * (1 - s) + to * s
        return v

    def lay(self, t, cuts, at=None, hug=False, phase=None, hands=None):
        """Put it where FEEL says, or at `at`. phase: where in a step the feet are; hands: world points for (left, right) on the screen."""
        g = lambda k: self.get(k, t, cuts)  # noqa: E731
        size, yaw, pitch, tilt, run = (float(g(k)) for k in ("size", "yaw", "pitch", "tilt", "run"))
        hop = sum(math.sin(math.pi * (t - a) / .30) for a, b in FEEL if "hop" in b and a < t < a + .30)
        p = np.array(g("at") if at is None else at, float)
        step = t * 17 if phase is None else phase
        run = run if phase is None else 1.0
        up = .07 * abs(math.sin(step)) * run + .10 * hop + .010 * math.sin(t * 5) * (1 - run)
        R = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(tilt + 1.5 * math.sin(t * 2.1) + 5 * math.sin(step) * run), 4, "Y") @ Matrix.Rotation(math.radians(pitch), 4, "X")
        o = self.root; o.rotation_mode = "QUATERNION"
        tall = 1 + .07 * hop + .05 * math.sin(2 * step) * run + .012 * math.sin(t * 5)
        o.location, o.rotation_quaternion, o.scale = (CAFE + p[0], p[1], p[2] + up * size), R.to_quaternion(), (size / math.sqrt(tall), size / math.sqrt(tall), size * tall)
        M = Matrix.Translation(o.location) @ R @ Matrix.Diagonal((*o.scale, 1))
        c = np.array((0, 0, MID))
        self.head.location = c
        for i, a in enumerate(self.arcs):                                  # the sign stays readable: it turns less than the head, and sways after it
            a.location, a.rotation_euler = c + (0, .02, 0), (math.radians(-pitch * .7), math.radians((3 + 2.5 * i) * math.sin(t * 6 - .8 * i) * (.5 + run)), math.radians(-yaw * .55))
            wave_ = max(0, math.sin(t * 7.5 - 1.1 * i)) ** 2
            a.scale = (1 + .05 * wave_,) * 3; self.glow[i].default_value = .18 + 1.0 * wave_
        # the face
        look, lids, grin = g("look"), float(g("lids")), float(g("grin"))
        lids = max(lids, stage.blink(t, [.9 + i * 2.9 for i in range(14)]))
        for e, q, lid in self.eyes:
            q.rotation_euler = (math.radians(28 * look[1]), 0, math.radians(32 * look[0] + 2 * math.sin(t * 3)))
            lid.rotation_euler = (math.radians(-58 + 135 * min(1, max(0, lids))), 0, 0)
        big = grin > .6
        self.mouth.scale = (1, 1, 1) if big else (.001,) * 3
        self.small.scale = (.001,) * 3 if big else (1, 1, 1)
        if big:
            self.mouth.rotation_euler = (math.radians(3 * math.sin(t * 9) * (grin - .6)), 0, 0)
        # arms and legs
        for i, (s, k) in enumerate(((-1, "R"), (1, "L"))):
            a = np.array((s * .195, -.03, MID - .06))
            h = g(k) * (s, 1, 1) + (.03 * math.sin(t * 6 + s), .05 * math.sin(step + s) * run, .035 * math.sin(t * 7.3 + 2 * s) + .05 * math.sin(step * 2) * run)
            if hands is not None and hands[i] is not None:
                h = np.array(M.inverted() @ Vector(hands[i]))
            if hug:
                self.arms[i].o.hide_render = True; self.hands[i].location = (0, 0, -60)
            else:
                self.arms[i].o.hide_render = False
                mid = (a + h) / 2 + (s * .10, 0, -.10 + .05 * math.sin(t * 8 + s))
                self.arms[i].lay([a, a + (s * .06, -.01, -.03), mid, h - (h - mid) * .12, h])
                d = Vector(h - mid).normalized()
                self.hands[i].rotation_mode = "QUATERNION"
                self.hands[i].location, self.hands[i].rotation_quaternion = h + np.array(d) * .045, (Vector((0, 0, 1)).rotation_difference(d))
            q = step + (math.pi if s > 0 else 0)
            f = np.array((s * .105, -.02, 0)) + (0, -.17 * math.sin(q) * run, .13 * max(0, math.cos(q)) * run)
            if float(g("legs")) < .5:                                      # no feet on the router, and none in a hug
                f = np.array((s * .05, .05, .16))
            self.legs[i].lay([(s * .09, 0, MID - .17), (s * .11, f[1] * .5 - .02, (MID - .17 + f[2]) / 2), f + (0, 0, .05)])
            self.shoes[i].location, self.shoes[i].rotation_euler = f, (math.radians(-26 * math.sin(q) * run), 0, 0)
            self.shoes[i].scale = (1 if float(g("legs")) >= .5 else .001,) * 3
        self.lamp.location = M @ Vector((0, -.55, MID + .1)); self.lamp.data.energy = 2.2 * size
        if not hug:
            bits.away(*[q.o for q in self.coil])
        return M


# ------------------------------------------------------------------ small things

def toy():
    """The toy router the signal lives in."""
    return holder("toy", [box((0, 0, .030), (.30, .20, .055), "#F7FAFC", "shiny", r=.018), box((0, -.099, .030), (.22, .010, .026), "#26304A", "shiny", r=.005), *[ball((-.06 + i * .06, -.106, .030), (.009, .005, .009), ("#55F08A", "#FFC533", "#FF5A4A")[i], "glow") for i in range(3)],
                          *[q for s in (-1, 1) for q in (tube([(s * .13, .07, .05), (s * .15, .08, .25)], .010, "#26304A", "shiny"), ball((s * .151, .08, .262), .016, "#F0752E", "shiny"))], cyl((0, 0, .060), .085, .010, "#15365F", "matt")])


def post(w=.36, h=.25):
    """A letter with a heart on it: somebody's email."""
    heart = [(.055 * math.sin(a) ** 3 * 1.05, .0034 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    return holder("letter", [box((0, 0, 0), (w, .030, h), "#FFF6E2", "matt", r=.012), tube([(-w * .47, -.018, h * .46), (0, -.022, -h * .04), (w * .47, -.018, h * .46)], .006, "#D9B98A", "matt", smooth=False), plate(heart, .014, "#E8403A", "shiny", (0, -.024, -.008), r=.004)])


def form():
    """What the signal wants: a letter, and under it a row of dots. Held up like a sign."""
    w = .30
    letter = [box((0, -.016, .065), (.20, .010, .135), "#FFD24A", "soft", r=.010), tube([(-.092, -.024, .122), (0, -.026, .052), (.092, -.024, .122)], .007, "#9A5B12", smooth=False)]
    dots = [ball((-.078 + i * .052, -.025, -.082), (.017, .008, .017), "#14204F", "matt") for i in range(4)]
    e = holder("form", [box((0, 0, 0), (w + .03, .016, .37), BLUE, "shiny", r=.022), box((0, -.007, 0), (w, .010, .34), "#FFFFFF", "lit", r=.016), *letter, box((0, -.015, -.082), (.245, .008, .070), "#D9E6F7", "lit", r=.014), *dots])
    return e, dots


def slice_(eaten):
    """A piece of cake on its side, with 0, 1, or 2 bites gone."""
    edge = (.090, .022, -.035)[eaten]

    def layer(z0, z1, colour, y=0.0, finish="matt", deep=.11):
        right = [(edge - (.020 * abs(math.sin(math.pi * z / .050)) if eaten else 0), z) for z in np.linspace(z0, z1, 8)]
        return plate([(-.090, z1), (-.090, z0), *right], deep, colour, finish, (0, y, 0), r=.004)
    parts = [layer(0, .050, "#E8B36A"), layer(.050, .068, "#FFF8E8", deep=.114), layer(.068, .112, "#E8B36A"), layer(.112, .140, "#FF8FB0", finish="shiny", deep=.122)]
    return holder("cake", [*parts, ball((-.050, 0, .165), .026, "#E0182F", "shiny")])


def shade(name):
    """A lampshade whose light can be switched on."""
    o = lathe((0, 0, 0), [(.380, 0), (.384, .004), (.262, .330), (.255, .330), (.370, .006)], "#FFE2A8", "fabric")
    m, k = glowing(name, "#F3CF8E", "#FFC36A", "matt"); o.data.materials[0] = m
    rim = [tube([(a, b, z) for a, b in circle(r, 56)], .010, "#D9573F", "fabric", closed=True) for r, z in ((.382, .004), (.260, .328))]
    return holder("shade", [o, *rim]), k


def chain():
    return [ball((0, 0, 0), .0085 if i else .022, "#E9B23E", "metal") for i in range(9)]


def things():
    def build():
        th = dict(signal=Signal(), toy=toy(), post=post(), plate=lathe((0, 0, 0), [(.07, 0), (.14, .012), (.15, .020), (.10, .012), (.01, .010)], "#FFF8EA", "shiny"))
        th["form"], th["dots"] = form()
        th["cake"] = [slice_(i) for i in range(3)]
        th["shade"], LIT["shade"] = shade("his shade"); s, k = shade("real shade"); k.default_value = 1.9
        x, y = CAFE + LAMP[0], LAMP[1]
        s.location = (x, y, .99); lathe((x, y, 0), [(.20, 0), (.20, .018), (.06, .040), (.03, .07)], "#C99A3B", "brass"); cyl((x, y, .55), .020, 1.02, "#C99A3B", "brass"); ball((x, y, 1.33), .024, "#C99A3B", "brass"); light((x, y - .05, 1.06), 7, "#FFC27E", .10)
        th["shine2"] = light((CAFE, 0, -5), 0, "#FFC27E", .10)
        th["chain"], real = chain(), chain()
        for i, o in enumerate(real):
            o.location = (x + .17, y - .27, .985 - .024 * (8 - i) if i else .985 - .024 * 8.6)
        th["cup"] = holder("cup", [lathe((0, 0, -.055), [(.030, 0), (.050, .03), (.058, .11), (.052, .11), (.044, .03)], "#FFF8EA", "shiny"), tube([(.052, 0, .03), (.088, 0, .025), (.082, 0, -.020), (.046, 0, -.030)], .010, "#FFF8EA", "shiny")])
        th["cloth"] = sheet(lambda u, v: ((u - .5) * .15, -.012 * np.sin(u * 7) - .02 * np.sin(v * 5), (v - .7) * .17 + .012 * np.sin(u * 9)), 12, 12, "#E8483F", "fabric", thick=.008)
        th["puffs"] = [ball((0, 0, 0), .05, "#FFF3E0", "soft") for _ in range(12)]
        th["notes"] = [holder("note", [box((0, 0, 0), (.075, .006, .052), "#FFFFFF", "matt", r=.004), tube([(-.032, -.005, .022), (0, -.006, 0), (.032, -.005, .022)], .0028, "#8A93A6", smooth=False)]) for _ in range(5)]
        th["cream"] = ball((0, 0, 0), (.026, .016, .018), "#FFF8E8", "shiny")
        th["moth"], th["moth_w"] = moth()
        # what Miso wears at work: an apron with a strap
        cloth = lambda u, v: ((2 * u - 1) * np.interp(v, (0, 1), (.125, .165)), -.232 - .03 * np.sin(np.pi * v) + .11 * (2 * u - 1) ** 2, np.interp(v, (0, 1), (.475, .17)))  # noqa: E731
        th["apron"] = [sheet(cloth, 19, 15, "#3FA58C", "fabric", thick=.014), tube([(-.125, -.120, .474), (-.06, -.212, .474), (0, -.240, .474), (.06, -.212, .474), (.125, -.120, .474)], .011, "#FFF3DC", "fabric"), *[tube([(s * .112, -.145, .47), (s * .125, -.165, .54), (s * .130, -.10, .625)], .014, "#FFF3DC", "fabric") for s in (-1, 1)]]
        return th
    return {"evening cafe": build}


# ------------------------------------------------------------------ what moves

def move(x, at, yaw=0.0, pitch=0.0, roll=0.0, carry=()):
    """Put a whole actor somewhere, also lying down, with what it carries."""
    old = x.arm.matrix_basis.copy()
    x.arm.rotation_mode = "XYZ"
    x.arm.location = (CAFE + at[0], at[1], at[2]); x.arm.rotation_euler = [math.radians(a) for a in (pitch, roll, yaw)]
    new = Matrix.LocRotScale(x.arm.location, x.arm.rotation_euler, x.arm.scale)
    for o in carry:
        m = new @ old.inverted() @ Matrix.LocRotScale(o.location, o.rotation_quaternion, None)
        o.location, o.rotation_quaternion = m.to_translation(), m.to_quaternion()


def sprint(pip, t, at, yaw, lean=11, rate=17):
    """Pip runs: short legs, big steps, the whole body swings."""
    s = t * rate
    move(pip, (at[0], at[1], at[2] + .055 * abs(math.sin(s))), yaw)
    pip.turn("body", lean, 9 * math.sin(s), 0); pip.squash(1 + .045 * math.sin(2 * s))
    pip.turn("bag", 10, 20 * math.sin(s), 0); pip.turn("tuft", -14 + 8 * math.sin(2 * s), 6 * math.sin(s), 0)
    for p, side in ((0, "L"), (math.pi, "R")):
        pip.turn(f"foot.{side}", -24 * math.sin(s + p), 0, 0, shift=(0, -.12 * math.sin(s + p), .11 * max(0, math.cos(s + p))))


def dust(th, t, where, start, every=.15, life=.42):
    """Small clouds behind the runners. where(time) gives their feet."""
    n = len(th["puffs"])
    for i, o in enumerate(th["puffs"]):
        k = math.floor((t - start) / every) - i
        b = start + k * every
        d = (t - b) / life
        w = where[k % len(where)](b) if k >= 0 and d < 1 else None
        if w is None:
            bits.away(o)
        else:
            bits.put(o, (CAFE + w[0] + .05 * math.sin(k * 2.3), w[1] + .05 * math.cos(k * 1.7), w[2] + .04 + .10 * d), (0, 0, 0), max(.05, (.5 + 1.3 * d) * (1 - d) ** .6))


def act(t, c, show):
    t += 2e-6                                                              # a picture exactly on a cut belongs to the new view, as in show.py
    th, G = show.th, type("G", (), CUT)
    x, pip, miso = show.x["otto"], show.x["pip"], show.x["miso"]
    S, E = show.S, show.E
    cuts, off = show.cuts, show.off["evening cafe"]
    for who, col in zip(show.s.cast["evening cafe"], show.show["evening cafe"][2:]):
        x0 = show.a[who].get("at", t)[0]
        col.hide_render = bool(x0 > 4) and not (who == "pip" and G.SLIDE <= t < G.DESK)      # who waits outside need not be drawn
    sig = th["signal"]
    if "apron" in th:
        for o in th.pop("apron"):
            rig.hang(o, miso.arm, "chest")
    bits.away(th["otto_phone"], th["toy"], th["post"], th["form"], th["plate"], *th["cake"], th["shade"], *th["chain"], th["cup"], th["cloth"], *th["puffs"], *th["notes"], th["cream"], th["moth"], th["shine2"])
    th["shine2"].data.energy = 0
    if t >= G.RUN:
        bits.away(th["pip_phone"], th["shine"])
    blink = (t % .66) < .36
    LIT["tip"].default_value = 5.0 if blink else .05
    LIT["strap"].hide_render = t >= G.LAMP                                 # it would show through the shade
    table = Vector((CAFE, -.28, TOP))
    me = lambda who, p: who.arm.matrix_basis @ Vector(p)  # noqa: E731

    def polish(speed=1.0, k=1.0):
        """Miso's paws: one holds the cup, one goes round in it with a cloth."""
        a = t * 5.2 * speed
        left = [(.090, -.115, .42), (.165, -.27, .33), (.120, -.37, .37), (.045, -.395, .43)]
        q = (-.045 + .018 * math.cos(a), -.400, .520 + .020 * math.sin(a))
        right = [(-.090, -.115, .42), (-.175, -.27, .38), (-.140, -.37, .45), q]
        miso.tip["paw"] = miso.reach("leg.L", np.array(left), under=((0, 1, 0), (0, .3, 1))); miso.reach("leg.R", np.array(right), under=((0, 1, 0), (0, .3, -1)))
        bits.put(th["cup"], me(miso, (.0, -.455, .485)), (8, 6 * math.sin(a * .5), 0), .95)
        bits.put(th["cloth"], me(miso, (q[0] + .01, -.45, q[2] + .035)), (0, 14 * math.sin(a), 0), .9)

    # ---------------------------------------- it comes out of a toy
    if t < G.RUN:
        bits.put(th["toy"], table + Vector((.02, .02, 0)), (0, 3 * math.sin(t * 40) * (t < G.OUT + .3), 0), 1.15)
        sig.lay(t, cuts)
        return
    # ---------------------------------------- along the tables
    if t < G.PASS:
        u = lambda q: -1.62 + 2.70 * ride(q, G.RUN, G.PASS)  # noqa: E731
        sprint(pip, t, (u(t) + .40, -1.02, 0), 38)
        sig.lay(t, cuts, (u(t) - .46 + .07 * math.sin(t * 5), -1.00, 0), phase=t * 17 + 1)
        dust(th, t, (lambda q: (u(q) + .30, -.98, 0), lambda q: (u(q) - .60, -.95, 0)), G.RUN)
        return
    # ---------------------------------------- behind Otto's back
    if t < G.ASKS:
        u = lambda q: .98 - 1.50 * (q - G.PASS)  # noqa: E731
        sprint(pip, t, (u(t), .78, 0), -56)
        sig.lay(t, cuts, (u(t) + .88, .80, 0), phase=t * 17 + 1)
        pat = .07 * max(0, math.sin((t - G.PASS) * 9))
        steer(x, "arm1", [(.12, -.05, .44), (.26, -.22, .44), (.38, -.40, .60), (.50, -.46, .74), (.58, -.48, .72)], 1, wave=(0, 0, -pat))
        return
    # ---------------------------------------- towards us
    if t < G.MAIL:
        v = lambda q: .35 - 1.60 * ride(q, G.ASKS, G.MAIL)  # noqa: E731
        sprint(pip, t, (-.92, v(t), 0), 6, lean=8)
        M = sig.lay(t, cuts, (-.34, v(t) + .42, .02), phase=t * 17 + 1)
        k = pop(t, G.ASKS + .12, .30)
        at = Vector((CAFE - .40, v(t) + .02, 1.02 + .03 * math.sin(t * 9)))
        bits.put(th["form"], at, (0, 5 * math.sin(t * 7), 0), max(.01, 1.10 * k))
        sig.lay(t, cuts, (-.34, v(t) + .42, .02), phase=t * 17 + 1, hands=(None, at + Vector((.17, .03, -.10))))
        for i, o in enumerate(th["dots"]):
            o.scale = (1 + .5 * max(0, math.sin(t * 10 - i * .9)),) * 3
        dust(th, t, (lambda q: (-.92, v(q) + .25, 0), lambda q: (-.34, v(q) + .6, 0)), G.ASKS)
        _ = M
        return
    # ---------------------------------------- so it can hug your emails
    if t < G.SLIDE:
        sig.lay(t, cuts)
        sq = .5 + .5 * math.sin((t - G.MAIL) * 8.5)
        sq = max(sq * .8, pop(t, E("e1", -.22), .16) * 1.25)
        h = th["post"]
        at = bits.on(x, "body", (.02, -.400, .400), (0, 7 * math.sin(t * 4.2), 0), h)
        h.scale = (1.06 - .30 * sq, 1 + .9 * sq, 1.02 + .14 * sq)
        for arm, s in (("arm1", 1), ("arm6", -1)):
            e = .185 - .050 * sq
            steer(x, arm, [(s * .12, -.05, .44), (s * .34, -.17, .38), (s * (e + .11), -.38, .36), (s * (e - .02), -.475, .40), (s * (e - .12), -.480, .46)], 1, wave=(0, 0, .012 * math.sin(t * 9)))
        for i, o in enumerate(th["notes"]):                                # it was too much love
            d = t - E("e1", -.14) - .03 * i
            if d > 0:
                a = -.9 + .45 * i
                bits.put(o, at + Vector((.55 * a * d + .05 * a, -.05 - .25 * d, .12 + 1.9 * d - 3.2 * d * d)), (200 * d, 90 * d * a, 50 * i), 1.0)
        return
    # ---------------------------------------- over the table, as penguins do
    if t < G.FINS:
        k = (t - G.SLIDE) / (G.FINS - G.SLIDE)
        u = lambda q: -1.30 + 2.9 * ride(q, G.SLIDE, G.FINS)  # noqa: E731
        up = ease(k, .06, .26)
        down = ease(k, .74, 1.0)
        px = u(t) - .25
        move(pip, (px - .30 * up, -.30, .74 * up - .46 * down + .10 * math.sin(math.pi * up)), 56 - 8 * math.sin(t * 9) * up, 78 * up - 30 * down, 0)
        pip.turn("head", -56 * up, -34 * up, -20 * (1 - up))
        for p, side in ((0, "L"), (math.pi, "R")):
            pip.turn(f"foot.{side}", 40 * math.sin(t * 20 + p), 0, 0)
        sx = u(t) - 1.10
        on_top = ease(sx, -.66, -.40) * (1 - ease(sx, .42, .62))
        sig.lay(t, cuts, (sx, -.24, (TOP + .02) * on_top), phase=t * 17)
        q = ease(k, .44, .60)                                              # the cup in the way gets a turn of its own
        bits.put(th["cup"], table + Vector((.20 + .5 * q, -.10, .065 + .9 * q * (1 - q) * 2)), (0, 360 * q, -30), 1.1) if q < 1 else None
        dust(th, t, (lambda q: (u(q) - .9, -.1, 0),), G.SLIDE)
        return
    # ---------------------------------------- behind the counter
    if t < G.DESK:
        u = lambda q: 1.80 - 1.18 * ride(q, G.FINS, G.DESK)  # noqa: E731
        sprint(pip, t, (u(t) - .22, 1.80, .03), -38, lean=4)
        sig.lay(t, cuts, (u(t) + .62, 1.84, .07), phase=t * 17 + 1)
        return
    # ---------------------------------------- what is your Wi-Fi called?
    if t < G.WINK:
        k = ease(t, G.DESK, G.WINK)
        puff = math.sin(t * 13)
        pip.squash(1 + .022 * puff)
        sig.lay(t, cuts, (-1.95 + .50 * k, .58, 0), phase=t * 15)
        polish()
        return
    if t < G.STOP:
        sig.lay(t, cuts, (-2.6, .6, 0))
        polish(.75)
        return
    if t < G.LAMP:
        T = G.STOP + .03 if t < G.THAW else t
        if t < G.THAW:                                                     # nobody moves
            show._pip(T, T, off)
        else:
            polish(0)
        thaw = ease(t, G.THAW, S("h1", .15))
        sig.lay(T, cuts, phase=1.05 if t < S("h1", -.1) else None)
        polish(0) if t < G.THAW else None
        _ = thaw
        return
    # ---------------------------------------- two lamps
    if t < G.TIP:
        d = t - G.LAMP
        x.squash(1.13); x.turn("body", 0, 0, 0)                            # a lamp does not nod, and it does not breathe
        fright = .8 * math.sin(t * 40) * pop(t, G.FOUND, .2)
        x.turn("head", 0, fright, 0); x.turn("bulb", 0, fright, 0)
        for i in range(8):
            if i not in (1,):
                a = np.array(rig.curl(i, far=.30, tight=.07))
                x.reach(f"arm{i}", a)
        bpy.context.view_layer.update()                                    # the shade must know where the head is now
        at = bits.on(x, "bulb", (0, .11, .99), (-4, 0, 0), th["shade"])
        pull = pop(t, G.CLICK - .22, .18) * (1 - pop(t, G.CLICK + .05, .25))
        on = t > G.CLICK
        LIT["shade"].default_value = 1.9 if on and not (G.CLICK + .10 < t < G.CLICK + .18) else .04
        bits.put(th["shine2"], at + Vector((0, -.10, -.02)))
        th["shine2"].data.energy = 6 if on else 0
        top = at + Vector((.17, -.30, .0))
        for i, o in enumerate(th["chain"]):
            o.location = top + Vector((0, 0, -.024 * ((8 - i) if i else 8.6) * (1 + .20 * pull)))
        end = np.array(x.arm.matrix_basis.inverted() @ (th["chain"][0].location + Vector((.035, .01, -.02))))
        reach = pop(t, G.CLICK - .50, .25) * (1 - pop(t, G.CLICK + .30, .30))
        low = np.array(rig.resample(np.array(rig.curl(1, far=.30, tight=.07)), rig.CH))
        high = rig.resample(np.array([(.12, -.05, .44), (.30, -.14, .36), (.40, -.26, .58), end + (.06, -.01, -.10), end]), rig.CH)
        x.tip["arm1"] = x.reach("arm1", low * (1 - reach) + high * reach, under=((0, 0, -1), (-1, 0, 0)))
        # a moth believes him
        a = t * 3.4
        goal = bits.on(x, "bulb", (.125, .05, 1.66))
        near = ease(t, G.CLICK + .1, G.CLICK + .8)
        m = Vector((CAFE + LAMP[0], LAMP[1] - .20, 1.42)).lerp(goal, near)
        m += Vector((.24 * math.cos(a), -.10 + .10 * math.sin(a), .10 * math.sin(a * 1.7))) * (1 - .25 * near)
        bits.put(th["moth"], m, (0, 20 * math.sin(t * 7), 0), 1.15)
        for s, w in zip((-1, 1), th["moth_w"]):
            w.rotation_euler = (0, 0, math.radians(s * 55 * math.sin(t * 38)))
        # and something blue loves him
        k = ease(t, G.FOUND - .25, G.FOUND + .05)
        pat = .03 * math.sin((t - G.FOUND) * 14) * (t > G.FOUND)
        sig.lay(t, cuts, (-1.05 - .66 * k, .80, 0), hands=(Vector((CAFE + CORNER[0] + .62 - .32 * k, .70, .60 + pat)), None))
        return
    # ---------------------------------------- ask first
    if t < G.CAKE:
        sig.lay(t, cuts)
        k = .25 * pop(t, G.TIP + .15, .45) + 1.25 * ease(t, S("j1", 1.45), S("j1", 1.85))      # "then connect": here, have cake
        bits.put(th["plate"], (CAFE + .10 - .0 * k, 1.34 - .10 * k, .712), (0, 0, 0), 1.0)
        bits.put(th["cake"][0], (CAFE + .10, 1.34 - .10 * k, .724), (0, 0, -12), 1.0)
        miso.tip["paw"] = miso.reach("leg.L", np.array([(.090, -.115, .42), (.15, -.24, .40), (.13, -.34, .40), (.09, -.36 - .08 * k, .34)]), under=((0, 1, 0), (0, 0, -1)))
        return
    # ---------------------------------------- cake
    if t < G.HUG:
        sig.lay(t, cuts)
        bite = E("k1", -.05)
        at = bits.on(pip, "chest", (.0, -.47, .44 + .01 * math.sin(t * 5)), (0, 4 * math.sin(t * 3), 0), th["plate"])
        bits.put(th["cake"][0 if t < bite else 1], at + Vector((0, 0, .012)), (0, 4 * math.sin(t * 3), 0), 1.35)
        for side, s in (("L", 1), ("R", -1)):
            wing(pip, side, at + Vector((s * .135, -.01, -.005)), 1, drop=.02)
        return
    # ---------------------------------------- too friendly
    squeeze = .5 + .5 * math.sin((t - G.HUG) * 6.5)
    x.squash(1.05 + .05 * squeeze)
    bpy.context.view_layer.update()
    M = sig.lay(t, cuts, hug=True)
    sh = bits.on(x, "bulb", (0, .11, .99), (-4, 7 + 2 * math.sin(t * 3), 0), th["shade"])
    LIT["shade"].default_value = .55 + .35 * blink
    _ = sh
    shut = pop(t, G.SHUT, .30)

    def loops(z0, z1, turns, a0, rad, n=70):
        out = []
        for i in range(n):
            u = i / (n - 1); z = z0 + (z1 - z0) * u; a = a0 + turns * 2 * math.pi * u
            r = (float(np.interp(z, (.20, .34, .46, .60, .75, .90, 1.05), rad)) + .018 - .014 * squeeze)
            out.append((r * math.cos(a), float(np.interp(z, (.5, .9, 1.1), (-.01, .035, .09))) + r * math.sin(a), z))
        return out
    rad = (.42, .36, .255, .245, .275, .300, .285)
    place = lambda p: [M.inverted() @ Vector(bits.on(x, "head" if q[2] > .5 else "body", q)) for q in p]  # noqa: E731
    shoulder = lambda s: Vector((s * .195, -.03, MID - .06))  # noqa: E731
    top = .47 + .125 * shut
    for q, pts, s in ((sig.coil[0], loops(.27, top, 3.75, 0, rad), -1), (sig.coil[1], loops(.88, .94, 1.72, 0, rad, 44), 1)):
        q.o.parent = sig.root; q.o.location = (0, 0, 0)
        q.lay([shoulder(s), *place(pts)])
    for h, pts in zip(sig.hands, (loops(.27, top, 3.75, 0, rad), loops(.88, .94, 1.72, 0, rad, 44))):
        a, b = place(pts[-4:-3] + pts[-1:])
        h.rotation_mode = "QUATERNION"; h.location, h.rotation_quaternion = b, Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    # and dinner
    n = (t > E("l1", -.15)) + (t > G.SHUT + .55)
    bits.put(th["plate"], table + Vector((.30, -.10, 0)), (0, 0, 0), 1.1)
    bits.put(th["cake"][n], table + Vector((.30, -.10, .014)), (0, 0, -8), 1.25)
    bits.on(pip, "head", (.055, -.395, .775), (0, 0, 0), th["cream"])
    if t > E("l1", -.1):                                                   # he chews
        chew = .5 + .5 * math.sin(t * 15)
        pip.face(open=.16 * chew, wide=.4 * (1 - chew), round=.35 * chew)


_ = Euler, lin
