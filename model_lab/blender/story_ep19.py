"""Season 1, episode 19, "The Subscription That Wouldn't Die": Otto's club has one glittering door in, and a maze full of signs that say EXIT.

How the trick comes out: the door that swallowed Pip is only painted on from the inside, and behind every EXIT there is a wall. Pip stops
looking for a door and turns off the money instead: his bank shuts the coin pipe that feeds the maze, the cardboard walls fall like dominoes,
away from him, and the last four stand up round Otto. Miso lies on a wall the whole time, and hers is the only one that stays. Run it with show.py.
"""

import math

import bits
import bpy
import locations
import numpy as np
import rig
import stage
import trio
import wardrobe
from bits import away, put
from fox_model import material
from kit import circle, gradient, lin
from mathutils import Matrix, Vector
from stage import ball, box, cyl, holder, lathe, light, plate, pop, tube

PAUSES = {"a1": .55, "b1": .25, "c1": 1.20, "d1": .45, "e1": .40, "e2": .50, "f1": .60, "g1": .60, "h1": .35, "h2": .15, "i1": .40, "j1": 2.25, "j2": 2.35, "k1": .28}
MOVES = ("otto_phone", "pip_phone")                                        # Pip only needs his phone once
GATE, HALL, MAZE = 300.0, 330.0, 400.0
CUT = {}
CARD, EDGE, RED, GOLD, CREAM = "#D9A262", "#FFF0CC", "#E0202E", "#FFC62E", "#FFF8EA"
TALL = 1.62                                                                # the walls of the hall: a cat on top still fits in the picture
STEP = 3.0                                                                 # from one station of the hall to the next
PAINTED, FIRST, SMALL, LOUD, LIVING = (i * STEP for i in range(5))
H, CELL, WIDE = 1.40, 1.20, 2.40                                           # the walls of the maze, its cells, and half its width
GONE = (0, -40.0, 0)                                                       # where somebody waits who is not in this picture


def script(S, E):
    c = CUT
    W = lambda k, f: S(k) + (E(k) - S(k)) * f  # noqa: E731
    c |= dict(FREE=S("b1", -.20), SLURP=E("b1", .02), SLAM=E("b1", .52), IN=E("b1", .74), LEAVE=S("c1", -.10), UP=E("c1", .12), HORN=S("d1", -.18), D1=S("e1", -.42), D2=S("e2", -.46), D3=S("f1", -.52), LIVE=S("g1", -.55), CAT=S("h1", -.24), CLUE=S("h2", -.10),
              CALL=S("i1", -.30), VALVE=E("i1", .08), FALL=E("i1", 1.02), NOTWALLS=S("j1", -.16), WAVE=E("j1", .08), BOX=S("j2", -.34), DRY=S("k1", -.22), LAST=E("k1", .06), END=E("k1", 2.10))
    c |= dict(OPEN1=c["D1"] + .10, OPEN2=c["D2"] + .12, OPEN3=c["D3"] + .10, SHUT=c["VALVE"] + .32)
    G = type("G", (), c)
    at = lambda s, x, y, h=0: (s + x, y, h)  # noqa: E731
    return dict(
        end=G.END, wear="showman", light="day", cast={"gate": ("pip", "otto"), "hall": ("pip", "miso"), "maze": ("pip", "otto", "miso")},
        shots=[
            (0, ("gate", (.06, -4.60, 1.05), (.06, -4.30, 1.07), (.05, 0, 1.50), (.05, 0, 1.50), 42, 5.0)),               # a door that is hungry for members
            (G.FREE, ("gate", (.30, -3.20, .84), (.10, -3.45, .96), (.22, 0, .88), (.06, 0, 1.00), 42, 3.6)),
            (G.IN, ("hall", (.06, -3.55, .98), (.06, -3.25, .98), (.03, 0, .98), (.03, 0, .96), 42, 4.0)),                 # paint
            (G.UP, ("maze", (-.55, -7.4, 4.6), (.35, -6.3, 14.2), (-.58, -2.9, .5), (.35, -.85, 0), 46, 9.0)),              # one way in, no way out
            (G.D1, ("hall", (FIRST + .14, -3.25, .98), (FIRST + .14, -3.02, .98), (FIRST + .13, 0, 1.04), (FIRST + .13, 0, 1.03), 42, 4.0)),
            (G.D2, ("hall", (SMALL + .16, -2.95, .50), (SMALL + .14, -2.66, .46), (SMALL + .17, 0, .78), (SMALL + .15, 0, .74), 42, 4.0)),
            (G.D3, ("hall", (LOUD + .12, -3.45, 1.00), (LOUD + .11, -3.20, 1.00), (LOUD + .10, 0, 1.00), (LOUD + .10, 0, 1.00), 42, 4.0)),
            (G.LIVE, ("hall", (LIVING - .06, -3.85, .96), (LIVING - .04, -3.55, 1.00), (LIVING - .06, 0, 1.14), (LIVING - .04, 0, 1.16), 42, 5.0)),
            (G.CAT, ("hall", (LIVING + .10, -2.05, 1.55), (LIVING + .12, -1.75, 1.62), (LIVING + .26, .55, 1.92), (LIVING + .24, .55, 1.95), 46, 3.0)),
            (G.CLUE, ("hall", (LIVING - .45, -3.35, .66), (LIVING - .35, -3.10, .70), (LIVING + .16, 0, 1.28), (LIVING + .18, 0, 1.29), 42, 4.0)),
            (G.CALL, ("hall", (LIVING - .10, -2.45, 1.22), (LIVING - .08, -2.20, 1.20), (LIVING - .01, 0, .78), (LIVING - .01, 0, .79), 46, 2.8)),
            (G.VALVE, ("maze", (-.90, -9.0, 2.45), (-.60, -8.6, 2.35), (2.20, -4.95, 1.42), (2.28, -4.90, 1.48), 42, 6.0)),     # the bank shuts the pipe
            (G.FALL, ("maze", (-.95, -6.50, 2.75), (-.75, -6.10, 3.05), (-.12, -2.3, .62), (-.10, -2.0, .52), 36, 8.0)),      # away from Pip
            (G.NOTWALLS, ("maze", (.20, .20, 1.30), (.12, .50, 1.28), (.02, 3.0, .88), (.02, 3.0, .89), 46, 3.0)),
            (G.WAVE, ("maze", (.30, -7.6, 10.2), (.18, -5.2, 9.0), (.05, .2, .2), (.02, 1.5, .4), 42, 9.0)),
            (G.BOX, ("maze", (.25, .55, 5.00), (.15, .85, 4.70), (0, 2.90, .55), (0, 2.90, .60), 46, 5.0)),
            (G.DRY, ("maze", (.12, -5.00, 1.30), (.18, -4.75, 1.36), (.32, -2.4, 1.66), (.32, -2.4, 1.68), 46, 3.4)),
            (G.LAST, ("maze", (.0, .90, 5.6), (.0, .80, 7.4), (0, 3.15, .50), (0, 3.02, .30), 46, 6.0)),
        ],
        pip=[
            (0, dict(at=(.46, -.45, -8), phone=0, L="down", R="down", mood="happy", to=(-20, -16, 6), nod=-3, tilt=-5)), (.45, dict(tilt=5, mood="joy", to=(-10, -14, 12))), (S("a1", .3), dict(to=(-24, -18, 2), tilt=-5, L="chest")), (W("a1", .6), dict(mood="joy", to="us", hop=True, tilt=5)),
            (G.FREE, dict(mood="joy", to="us", L="up", R="up", nod=-4, tilt=-5, hop=True, at=(.20, -.55, 0))), (S("b1", .45), dict(tilt=6, nod=2)), (G.SLURP, dict(mood="shock", L="up", R="up", nod=-6, tilt=0, to="us", speed=1.8)),
            (G.IN, dict(at=at(PAINTED, .44, -.10, -128), mood="calm", to=(0, 0, 0), L="down", R="up", nod=0, tilt=0)), (G.LEAVE - .25, dict(at=at(PAINTED, .42, -.16, 6), mood="unsure", to="us", R="down", L="chest", speed=1.3)), (S("c1", .25), dict(tilt=-6, L="talk")), (S("c1", .8), dict(tilt=5, mood="worried", nod=3)),
            (G.UP, dict(at=(-.60, -2.95, 0), mood="worried", to="us", nod=-34, tilt=0, L="out", R="out")), (G.HORN + .15, dict(to=(24, 16, 10), nod=-26)), (S("d1", .9), dict(to=(-24, -16, 10), nod=-22)),
            (G.D1, dict(at=at(FIRST, .52, -.20, -6), mood="happy", to=(-24, -18, 0), nod=0, tilt=-4, L="down", R="out")), (G.OPEN1 + .25, dict(mood="calm", tilt=0, nod=3)), (S("e1", -.05), dict(mood="doubt", to="us", tilt=4, nod=5)),
            (G.D2, dict(at=at(SMALL, .50, -.12, -10), mood="unsure", to=(-20, -14, -14), nod=14, tilt=-6, L="down", R="low")), (G.OPEN2 + .25, dict(mood="calm", nod=20)), (S("e2", .05), dict(mood="doubt", to="us", nod=4, tilt=5)), (E("e2"), dict(nod=8)),
            (G.D3, dict(at=at(LOUD, .62, -.10, -14), mood="doubt", to=(-22, -16, 2), nod=0, tilt=-3, L="down", R="out")), (G.OPEN3 + .16, dict(mood="shock", nod=-14, tilt=9, L="up", R="up", lean=-9, speed=1.9)), (S("f1", .6), dict(mood="scared", to=(-10, -14, 0), tilt=6, L="ear", R="ear")), (E("f1", -.2), dict(mood="sad", to="us", nod=3)),
            (G.LIVE, dict(at=at(LIVING, .02, -.22, 6), lean=0, mood="sad", to="us", L="hug", R="hug", nod=8, tilt=-7)), (S("g1", .1), dict(nod=3, tilt=5)), (E("g1", -.1), dict(nod=12, tilt=-4)),
            (G.CAT, dict(at=GONE)), (G.CLUE, dict(at=at(LIVING, .02, -.22, 6), to=(24, 18, 14), mood="unsure", nod=-16, tilt=6, L="down", R="down")), (E("h2", -.3), dict(mood="happy", nod=-12, tilt=-4)),
            (G.CALL, dict(at=at(LIVING, .02, -.22, 0), phone=1, R="ear", L="chest", mood="brave", to="us", nod=4, tilt=6)), (S("i1", .5), dict(tilt=-5, nod=0, L="up")), (S("i1", 1.0), dict(nod=-6, L="talk", tilt=4, hop=True)), (E("i1", -.1), dict(mood="brave", nod=4)),
            (G.VALVE, dict(at=GONE)),
            (G.FALL, dict(at=(-.55, -3.05, 0), phone=1, R="ear", L="hip", mood="brave", to="us", nod=0, tilt=-4)), (G.FALL + .45, dict(mood="calm", to=(24, 18, 4), tilt=5)), (G.FALL + .85, dict(at=(-.55, -3.05, 24), mood="shock", to=(34, 18, 4), L="up", nod=-4, hop=True, speed=1.2)),
            (G.NOTWALLS, dict(at=GONE)), (G.WAVE, dict(at=(-.55, -3.05, 170), phone=0, L="up", R="up", mood="joy", to=(0, 0, 0), nod=-10, hop=True)), (G.WAVE + .7, dict(hop=True)), (G.WAVE + 1.35, dict(hop=True)),
            (G.BOX, dict(at=GONE)),
        ],
        otto=[
            (0, dict(at=(0, .98, 0), phone=0, front="floor", side="floor", back=0, mood="greedy", to=(8, 10, -14), nod=10, tilt=-6)), (.30, dict(tilt=5, mood="sweet")), (S("a1", -.06), dict(mood="greedy", to="us", nod=-7, tilt=-7, hop=True)), (S("a1", .55), dict(tilt=7, nod=5)), (W("a1", .60), dict(mood="sweet", to=(10, 12, -14), tilt=-7, nod=10)), (E("a1"), dict(mood="smug", tilt=4)),
            (G.FREE, dict(mood="greedy", to=(4, 4, -16), nod=12)), (G.SLURP + .05, dict(mood="proud", nod=-4)), (G.SLAM, dict(to="us", mood="smug", hop=True, tilt=6)),
            (G.UP, dict(at=(0, 3.0, 0), back=0, front="mic", side="floor", mood="sweet", to="us", nod=-22, tilt=0)), (S("d1", .6), dict(tilt=7)), (S("d1", 1.2), dict(tilt=-6)),
            (G.NOTWALLS, dict(front="up", side="up", back=0, mood="panic", to="us", nod=-3, tilt=-6, shake=.9)), (S("j1", .45), dict(mood="shock", tilt=7, nod=3, hop=True)), (S("j1", .95), dict(mood="panic", tilt=-5, nod=-5)),
            (G.WAVE, dict(nod=-16, front="up", side="up", mood="panic")), (G.WAVE + 1.1, dict(front="hug", side="hug", small=.8, nod=6, mood="shock", hop=True)),
            (G.BOX, dict(at=(-.20, 3.00, 0), small=.25, front="chin", side="floor", mood="think", to=(-20, -18, 8), nod=-16, tilt=3)), (S("j2", .55), dict(mood="sad", to=(20, 18, 12), nod=-17, tilt=-6, lean=-3)), (S("j2", 1.1), dict(mood="plead", to=(0, 0, 14), nod=-19, tilt=5, front="up")), (E("j2"), dict(tilt=-4)),
            (G.LAST, dict(at=(-.20, 3.01, 0), small=.1, front="give", side="floor", mood="plead", to=(10, 8, 12), nod=-18, tilt=4)), (G.LAST + .55, dict(mood="sulk", to=(20, 16, 2), nod=-15, tilt=-6)), (G.LAST + 1.25, dict(mood="sad", to="us", nod=-20, tilt=6)), (G.LAST + 1.75, dict(tilt=-4)),
        ],
        miso=[
            (0, dict(mood="bored", to=(0, 0, 0), at=(FIRST + .10, 1.95, 1.98, 0))), (G.UP, dict(at=(.60, -2.40, H, -66), mood="bored", to="us", nod=-24)), (G.D1, dict(at=(FIRST + .62, .55, TALL, -62), nod=0)), (G.D3, dict(at=(LOUD - .50, .55, TALL, 62), mood="bored")),
            (G.LIVE, dict(nod=0, at=(LIVING + .55, .55, TALL, -66), mood="bored", to=(0, 0, -4), tilt=0)),
            (G.CAT, dict(mood="bored", to="us", tilt=-4, nod=2)), (S("h1", .1), dict(mood="dry", tilt=4)), (W("h1", .5), dict(tilt=-5, nod=5)), (E("h1", -.1), dict(nod=0, mood="calm")),
            (G.CLUE, dict(mood="dry", to=(-10, -14, -12), tilt=5, nod=6)), (E("h2", -.25), dict(mood="bored", to="us", nod=2)),
            (G.CALL, dict(at=(0, -40, 1, -66))), (G.VALVE, dict(at=(.60, -2.40, H, -66), mood="bored", to="us", tilt=0, nod=0)),
            (G.FALL + .3, dict(mood="dry", to=(-14, -12, 0))), (G.WAVE, dict(mood="bored", to="us", nod=-14)),
            (G.DRY, dict(at=(.60, -2.40, H, -62), mood="dry", to="us", nod=0, tilt=-4)), (S("k1", .1), dict(tilt=4, nod=3)), (S("k1", .8), dict(tilt=-4, nod=0)), (E("k1", -.1), dict(mood="bored", nod=4)),
            (G.LAST, dict(at=(0, -40, 1, 0))),
        ],
        tips=[(S("h1", .15), E("h2", .30), "Clue: easy to join, hard to leave"), (E("k1", .45), G.END, "Look for the exit before you join")],
        cues=[(.05, "tada", .6), (.48, "chomp", .5), (W("a1", .58), "coin", .7), (G.FREE, "cut"), (G.SLURP, "rush"), (G.SLAM, "open", .9), (G.SLAM + .05, "lock", .7), (G.IN + .12, "knock", .9), (G.UP, "rush", .7), (G.HORN - .05, "pop", .6), (G.D1, "cut"), (G.OPEN1, "creak", .5), (G.OPEN1 + .22, "splat", .6),
              (G.D2, "cut"), (G.OPEN2, "squeak", .5), (G.D3, "cut"), (G.OPEN3 + .10, "boing"), (G.LIVE, "cut"), (G.CAT, "cut"), (G.CLUE, "cut"), (G.CALL, "cut"), (G.CALL + .10, "ting", .5), (G.VALVE, "cut"), (G.SHUT, "lock", 1.1), (G.SHUT + .02, "splat", .8), (G.SHUT + .45, "coin", .5), (G.FALL, "creak"),
              (G.FALL + LANDS[0] - .30, "open", .9), (G.NOTWALLS, "cut"), (G.WAVE + LANDS[0] - START_S, "open", .9), (G.WAVE + LANDS[1] - START_S, "open", .9), (G.WAVE + LANDS[2] - START_S, "open"), (G.WAVE + HITS[0] + .46 - START_S, "knock", 1.3), (G.WAVE + HITS[1] + .46 - START_S, "knock", 1.3), (G.WAVE + HITS[2] + .46 - START_S, "open", 1.2),
              (G.BOX, "cut"), (G.DRY, "cut"), (G.LAST, "cut", .7), (G.LAST + .62, "squeak", .5), (E("k1", .35), "sad", .7)],
        moods=[(0, 2), (G.IN, 0), (G.HORN, 1), (G.D1, 0), (G.LIVE, 0), (G.CALL, 2), (G.FALL, 2), (G.BOX, 0)],
        silent=[(G.SLAM + .1, G.LEAVE), (G.D2, S("e2")), (G.LIVE, S("g1")), (G.VALVE, G.FALL), (G.DRY, S("k1"))],
    )


# ------------------------------------------------------------------ what Otto wears: a hat and a bow tie, both sequins

def sequins(name, colour, cells=95):
    """Every small cell has its own brightness and looks its own way, like sewn-on sequins."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    c = np.array(lin(colour), float)
    m = material(name, c, rough=.24, metal=.55, coat=.4)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    co, z, ramp, geo, sub, mul, add_, norm = (n.new("ShaderNode" + k) for k in ("TexCoord", "TexVoronoi", "ValToRGB", "NewGeometry", "VectorMath", "VectorMath", "VectorMath", "VectorMath"))
    sub.operation, mul.operation, add_.operation, norm.operation = "SUBTRACT", "SCALE", "ADD", "NORMALIZE"
    z.inputs["Scale"].default_value, sub.inputs[1].default_value, mul.inputs["Scale"].default_value = cells, (.5, .5, .5), .9
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = .15, .85
    e[0].color, e[1].color = (*(c * .55), 1), (*np.clip(c * 1.5 + .12, 0, 1), 1)
    l.new(co.outputs["Object"], z.inputs["Vector"]); l.new(z.outputs["Color"], ramp.inputs[0]); l.new(ramp.outputs[0], b.inputs["Base Color"])
    l.new(z.outputs["Color"], sub.inputs[0]); l.new(sub.outputs[0], mul.inputs[0]); l.new(geo.outputs["Normal"], add_.inputs[0]); l.new(mul.outputs[0], add_.inputs[1]); l.new(add_.outputs[0], norm.inputs[0]); l.new(norm.outputs[0], b.inputs["Normal"])
    return m


def coat(o, mat):
    o.data.materials[0] = mat
    return o


def showman(root, body):
    """A small top hat that sits crooked, and a bow tie like a propeller."""
    gold, pink = sequins("sequin_gold", GOLD), sequins("sequin_pink", "#F0338A")
    hat = trio.empty("hat", (.05, .085, 1.155), root)
    hat["bone"], hat.rotation_euler = "bulb", (math.radians(-10), math.radians(13), 0)
    trio.put(coat(lathe((0, 0, 0), [(.01, -.01), (.205, -.005), (.215, .008), (.200, .020), (.125, .022), (.118, .10), (.135, .215), (.128, .226), (.01, .228)], "#F0338A", "matt"), pink), hat)
    trio.put(coat(lathe((0, 0, .022), [(.127, 0), (.129, .005), (.126, .052), (.120, .056)], GOLD, "matt"), gold), hat)
    low = tube(trio.ring_path(wardrobe.HEAD, (0, .16), .515, off=.012), .026, "#FFFFFF", "fabric", closed=True)
    low.location = (0, .004, -.045)
    trio.put(low, root, "body")
    tie = trio.empty("bow", (0, body(0, .41) - .055, .405), root)
    tie["bone"] = "body"
    for s in (-1, 1):
        trio.put(coat(plate([(s * .010, .026), (s * .085, .066), (s * .150, .080), (s * .165, .045), (s * .158, 0), (s * .165, -.045), (s * .150, -.080), (s * .085, -.066), (s * .010, -.026)], .028, GOLD, "matt", (0, 0, 0), (0, 0, s * 10), r=.012), gold), tie)
    trio.put(coat(box((0, -.014, 0), (.056, .056, .068), GOLD, "matt", r=.020), pink), tie)


wardrobe.COSTUME["showman"] = showman


# ------------------------------------------------------------------ parts the three places share

def copy(o):
    """The same thing once more, without new geometry."""
    q = o.copy()
    bpy.context.scene.collection.objects.link(q)
    for k in o.children:
        r = copy(k); r.parent = q
    return q


def exit_board(wide=.62):
    """EXIT, white on red. A few copies of one board stand everywhere."""
    import brand
    w = brand.word("EXIT", wide * .74, "#FFFFFF"); w.location = (0, -.030, 0)
    return holder("exit", [box((0, 0, 0), (wide, .045, wide * .36), RED, "shiny", r=.020), box((0, .006, 0), (wide + .035, .045, wide * .36 + .035), CREAM, "matt", r=.024), w])


def bricks(w, h, d=.05):
    """A wall behind a door. Its middle is at the origin's x, its foot on the floor, its face towards -Y."""
    parts, n = [box((0, d / 2, h / 2), (w, d, h), "#E9D9C0", "matt", r=0)], max(4, round(h / .105))
    tall, long_ = h / n, w / 3
    for j in range(n):
        for i in range(-1, 4):
            a, b = max(-w / 2, -w / 2 + (i + .5 * (j % 2)) * long_), min(w / 2, -w / 2 + (i + 1 + .5 * (j % 2)) * long_)
            if b - a > .03:
                parts.append(box(((a + b) / 2, -.006, (j + .5) * tall), (b - a - .014, .030, tall - .014), ("#C4553B", "#B4472F", "#D0664A")[(i * 2 + j) % 3], "matt", r=.006))
    return holder("bricks", parts)


def leaf(w, h, colour):
    """A door that turns round its left edge (the origin). Its face looks towards -Y."""
    return holder("leaf", [box((w / 2, 0, h / 2), (w, .035, h), colour, "shiny", r=.010), *[box((w / 2, -.018, z), (w * .68, .012, h * .34), "#FFFFFF" if colour == GOLD else "#3FC4A8", "matt", r=.006) for z in (h * .27, h * .72)], ball((w * .88, -.045, h * .48), .030, GOLD, "metal")])


def doorway(w, h, back):
    """Frame, sign, and what is behind. Stands in front of a wall; returns it and the leaf."""
    f = [box((s * (w / 2 + .035), -.035, h / 2), (.07, .07, h), CREAM, "matt", r=.010) for s in (-1, 1)] + [box((0, -.035, h + .035), (w + .14, .07, .07), CREAM, "matt", r=.010)]
    door = leaf(w, h, "#1FA08A")
    door.location = (-w / 2, -.050, 0)
    back.location = (0, -.012, 0)
    return holder("doorway", [*f, back, door]), door


def horn(r=.20, colour=GOLD):
    """A loudspeaker. Its mouth looks towards -Y, the origin is its small end."""
    return holder("horn", [lathe((0, 0, 0), [(.030, -.02), (.036, .03), (.050, .12), (.095, .22), (r, .30), (r + .012, .305), (r + .006, .290), (.085, .20), (.02, .10)], colour, "shiny", rot=(90, 0, 0)), cyl((0, .03, 0), .050, .09, "#23252E", "shiny", rot=(90, 0, 0)), ball((0, -.13, 0), .035, "#23252E", "shiny")])


def waves(n=3):
    """Rings of sound."""
    return [tube([(a, 0, b) for a, b in circle(1, 48)], .035, "#FFE36B", "lit", closed=True) for _ in range(n)]


def sound(rings, at, turn, t, loud, r0=.16, r1=.42, far=.40):
    """Rings fly out of a loudspeaker while it speaks. `turn` is how the horn is turned."""
    M = Matrix.Rotation(math.radians(turn[2]), 3, "Z") @ Matrix.Rotation(math.radians(turn[0]), 3, "X")
    for i, o in enumerate(rings):
        k = (t * 2.2 + i / len(rings)) % 1
        if loud < .3:
            away(o); continue
        put(o, Vector(at) + M @ Vector((0, -.34 - far * k, 0)), turn, (r0 + (r1 - r0) * k) * (1 if k < .8 else 1))
        o.data.bevel_depth = .050 * (1 - k) + .006


def face_plate(r=.20):
    """Otto as he sees himself: flat, painted, in a golden frame. The mouth is a loudspeaker and comes extra."""
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    skin = plate([(r * (1.0 + .10 * (math.sin(q) > 0)) * math.cos(q), r * 1.45 * math.sin(q) + .05) for q in a], .008, "#8A4FD8", "matt", (0, -.03, 0), r=.001)
    eyes = [q for s in (-1, 1) for q in (plate([(s * r * .44 + x, z + .07) for x, z in circle(r * .32, 24)], .008, "#FFD83D", "soft", (0, -.040, 0), r=.001), plate([(s * r * .44 + x, z + .07) for x, z in circle(r * .15, 20)], .008, "#1B1B22", "matt", (0, -.048, 0), r=.001))]
    hat = [box((0, -.045, r * 1.50), (r * 1.5, .010, .030), "#F0338A", "matt", r=.004), box((0, -.045, r * 1.84), (r * .92, .010, r * .62), "#F0338A", "matt", r=.004)]
    return [skin, *eyes, *hat]


def bulbs(points, r=.030):
    """Two sets of lamps that take turns. Each lamp is there twice, bright and dim."""
    out = []
    for i, p in enumerate(points):
        out.append((i % 2, ball(p, r, "#FFE9A0", "glow"), ball(p, r, "#B9772A", "shiny")))
    return out


def blink_bulbs(lamps, t, speed=5.0, on_=True):
    for i, a, b in lamps:
        k = on_ and int(t * speed) % 2 == i
        a.hide_render, b.hide_render = not k, k


def arch(w, h, n=26):
    """Points round a door, from the floor up, over, and down."""
    p = np.array([(-w / 2, .12), (-w / 2, h), (w / 2, h), (w / 2, .12)], float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return [(float(np.interp(a, d, p[:, 0])), float(np.interp(a, d, p[:, 1]))) for a in np.linspace(0, d[-1], n)]


# ------------------------------------------------------------------ place one: the door that says JOIN

DOOR = (.0, 1.06, 1.36)                                                    # its middle, width, and height


def backdrop(x, y, w, h, low="#6A1E8C", high="#1B1147"):
    o = box((x, y, h / 2), (w, .1, h), "#FFFFFF", r=0); o.data.materials[0] = gradient(low, high)


def gate():
    X, (d, w, h) = GATE, DOOR
    backdrop(X, 3.2, 12, 6)
    box((X, 0, -.05), (12, 8, .1), "#3A2A78", "lacquer", r=0)
    for s, a, b in ((-1, -3.2, d - w / 2), (1, d + w / 2, 3.2)):             # the maze behind it is cardboard too
        box((X + (a + b) / 2, .62, .95), (b - a, .10, 1.90), CARD, "matt", r=.004)
    box((X + d, .62, (1.90 + h) / 2), (w, .10, 1.90 - h), CARD, "matt", r=0)
    box((X, .62, 1.915), (6.4, .14, .05), EDGE, "matt", r=.008)
    box((X + d, 1.7, .8), (1.9, .05, 1.8), "#2A0E3E", "matt", r=0)            # the throat
    for i in range(3):
        tube([(X + d + a, 1.6 - .25 * i, .68 + b) for a, b in circle(.62 - .05 * i, 40)], .05, ("#F0338A", "#8A2BD0", "#F0338A")[i], "soft", closed=True)
    for s in (-1, 1):
        box((X + d + s * (w / 2 + .09), .54, h / 2 + .03), (.18, .12, h + .06), "#F0338A", "shiny", r=.03)
    box((X + d, .54, h + .12), (w + .36, .12, .20), "#F0338A", "shiny", r=.03)
    for i in range(5):                                                     # curtains on both sides
        for s in (-1, 1):
            cyl((X + s * (1.55 + i * .26), .30 + .06 * (i % 2), 1.3), .15, 2.7, "#B3202E", "velvet")
    return {"normal": [light((X - 1.9, -2.9, 2.9), 104, "#FFE9CF", 1.2, aim=(X, 0, .9)), light((X + 2.3, -2.6, 1.7), 34, "#E2CFFF", 1.6, aim=(X, 0, .9)),
                       light((X + 1.5, .2, 3.0), 60, "#FFC98E", .6, aim=(X, 0, .9)), light((X - 1.5, .2, 2.9), 60, "#FF9EE0", .6, aim=(X, 0, .9))]}


# ------------------------------------------------------------------ place two: five stations along one wall

def hall():
    X = HALL
    backdrop(X + 6, 5.5, 30, 8)
    for i in range(44):                                                    # the floor of a game
        for j in range(5):
            box((X - 3 + i * .42, -2.0 + j * .62, -.03), (.41, .61, .06), "#8FD6CC" if (i + j) % 2 else "#BDEBE2", "matt", r=.004)
    for s in range(5):                                                     # one sheet of cardboard per station, with tape over the seams
        x = X + s * STEP
        box((x, .60, TALL / 2), (STEP - .01, .10, TALL), CARD if s % 2 else "#E2AE70", "matt", r=.004)
        box((x + STEP / 2, .546, TALL / 2), (.12, .004, TALL), "#EFE0BD", "matt", r=0)
    box((X + 6, .60, TALL - .010), (STEP * 5, .17, .045), EDGE, "matt", r=.010)
    for i in range(6):                                                     # and more of the same behind it
        box((X + .4 + i * 2.55, 2.0, .98), (2.0, .10, 1.96), "#B98046", "matt", r=.004); box((X + .4 + i * 2.55, 2.0, 1.97), (2.0, .16, .045), "#EAD3A2", "matt", r=.008)
    for i in range(5):
        box((X + 1.4 + i * 3.2, 3.5, 1.25), (2.3, .10, 2.50), "#93612F", "matt", r=.004)
    return {"normal": [light((X - 1.9, -2.9, 2.9), 100, "#FFE9CF", 1.2, aim=(X, 0, .9)), light((X + 2.3, -2.6, 1.7), 34, "#CFE2FF", 1.6, aim=(X, 0, .9)),
                       light((X + 1.4, 1.5, 3.3), 60, "#FFC98E", .6, aim=(X, 0, 1.0)), light((X - 1.5, 1.4, 3.1), 50, "#D9B8FF", .6, aim=(X, 0, 1.0))]}


# ------------------------------------------------------------------ place three: all of it, from above

def maze():
    X = MAZE
    box((X, 0, -.06), (60, 60, .1), "#3A2A78", "matt", r=0)
    box((X, 0, -.004), (WIDE * 2 + .3, CELL * 6 + .3, .012), "#FFF3D0", "matt", r=0)
    for i in range(4):
        for j in range(6):
            box((X + (i - 1.5) * CELL, (j - 2.5) * CELL, .004), (CELL - .02, CELL - .02, .012), "#8FD6CC" if (i + j) % 2 else "#BDEBE2", "matt", r=0)
    backdrop(X + 8, 16, 90, 20)
    r = np.random.default_rng(3)
    for i in range(70):                                                    # confetti on the dark stage
        a, b = r.uniform(-7, 7), r.uniform(-7, 9)
        if abs(a) > 3.9 or abs(b) > 5.4:
            cyl((X + a, b, -.004), r.uniform(.04, .09), .008, (GOLD, "#F0338A", "#59D0E8")[i % 3], "matt", bevel=0)
    sun = light((X - 4, -5, 9), 2.4, "#FFF0D8", 1, aim=(X, .5, 0)); sun.data.type = "SUN"; sun.data.angle = .10
    return {"normal": [light((X - 3.2, -6.5, 6.5), 300, "#FFE9CF", 2.0, aim=(X, 0, .4)), light((X + 4.5, -4.5, 4.0), 120, "#CFE2FF", 2.2, aim=(X, 0, .4)), light((X + 2.5, 5.5, 5.0), 170, "#FFC98E", 1.2, aim=(X, 1, .4)), sun]}


locations.SETS |= {"gate": (GATE, gate), "hall": (HALL, hall), "maze": (MAZE, maze)}
locations.LIGHT["day"] |= {"gate": [(104, "#FFE9CF"), (34, "#E2CFFF"), (60, "#FFC98E"), (60, "#FF9EE0")], "hall": [(100, "#FFE9CF"), (34, "#CFE2FF"), (60, "#FFC98E"), (50, "#D9B8FF")],
                           "maze": [(300, "#FFE9CF"), (120, "#CFE2FF"), (170, "#FFC98E"), (2.4, "#FFF0D8")]}
locations.LIGHT["day"]["sky"] |= {"gate": ("#B9A4E8", .26), "hall": ("#C4BCE8", .30), "maze": ("#9A8FE0", .34)}


# ------------------------------------------------------------------ the walls of the maze and how they fall

def topple(n=5, pull=11.0, dt=.004, seconds=4.0):
    """n walls one behind the other: the first is pushed, and each knocks over the next. Returns the time step and their angles, 0 is upright."""
    a, w, low, rows = np.zeros(n), np.zeros(n), math.radians(84), []
    a[0], w[0] = .03, .30
    for _ in range(int(seconds / dt)):
        rows.append(a.copy())
        for i in range(n):
            if a[i] > 1e-6 or w[i] > 0:
                w[i] += 1.5 * pull / H * math.sin(a[i]) * dt; a[i] += w[i] * dt
        for i in range(n - 1):                                             # the upper edge of one leans on the face of the next
            y, z = H * math.sin(a[i]) - CELL, H * math.cos(a[i])
            lean = math.atan2(y, z) if y > 0 else 0
            if lean > a[i + 1]:
                w[i + 1] = max(w[i + 1], (lean - a[i + 1]) / dt * .25, .9 * w[i] * .5); a[i + 1] = lean; w[i] *= .90
        for i in range(n):
            if a[i] > low:
                a[i], w[i] = low, -.20 * w[i] if w[i] > .5 else 0
    return dt, np.array(rows)


TICK, ROWS = topple()
LANDS = [float(np.argmax(ROWS[:, i] > math.radians(83)) * TICK) for i in range(ROWS.shape[1])]                 # when each row hits the floor
START_S = LANDS[0] * .90                                                   # the view from above begins just before the first row lands
HITS = [LANDS[3] - .62, LANDS[3] - .44, LANDS[3] - .26]                     # when the last three walls are thrown round Otto


def angle(row, s):
    """How far this row has fallen s seconds after the push, in degrees."""
    if s <= 0:
        return 0.0
    return math.degrees(float(np.interp(s, np.arange(len(ROWS)) * TICK, ROWS[:, row])))


# every wall: middle x and y, heading, width, EXIT or not, row in the fall, delay, and which way it falls (1 is away from Pip)
FRONT, BACK = -3 * CELL, 3 * CELL
WALLS = [
    (-1.8, -2.4, 0, 1.2, 1, 0, .05, 1), (-.6, -2.4, 0, 1.2, 1, 0, 0, 1),
    (-.6, -1.2, 0, 1.2, 1, 1, 0, 1), (.6, -1.2, 0, 1.2, 0, 1, .03, 1), (1.8, -1.2, 0, 1.2, 1, 1, .07, 1),
    (-1.8, 0, 0, 1.2, 1, 2, .05, 1), (.6, 0, 0, 1.2, 1, 2, .0, 1), (1.8, 0, 0, 1.2, 0, 2, .05, 1),
    (-1.8, 1.2, 0, 1.2, 0, 3, .05, 1), (-.6, 1.2, 0, 1.2, 1, 3, 0, 1), (1.8, 1.2, 0, 1.2, 1, 3, .05, 1),
    (-1.57, BACK, 0, 1.68, 0, 4, .30, 1), (1.57, BACK, 0, 1.68, 0, 4, .34, 1),
    *[(-WIDE, FRONT + CELL * (j + .5), 90, 1.2, 0, max(0, j - 1), .10 * (j == 0) + .06, 1) for j in range(6)], *[(WIDE, FRONT + CELL * (j + .5), 90, 1.2, 0, max(0, j - 1), .10 * (j == 0) + .06, -1) for j in range(6)],
    (0, -1.8, 90, 1.2, 0, 1, -.10, -1), (-1.2, .6, 90, 1.2, 0, 3, -.12, 1), (1.2, 1.8, 90, 1.2, 0, 4, -.10, -1), (-1.2, 3.0, 90, 1.2, 0, 4, .12, 1),
]
GATEWALL = [(-1.8, FRONT, 0, 1.2, 0), (-.6, FRONT, 0, 1.2, 2), (.6, FRONT, 0, 1.2, 0), (1.8, FRONT, 0, 1.2, 0)]               # the front, with the door that says JOIN
SEAT = (.6, -2.4)                                                          # Miso's wall. It stays
SIDE = .70                                                                 # half of what Otto has left


def sheet(w, kind=0, board=None):
    """One wall of cardboard, standing at the origin with its face towards -Y. kind 1: a door with EXIT, and bricks behind it."""
    p = [box((0, 0, H / 2), (w - .03, .060, H), CARD, "matt", r=.006), box((0, 0, H + .008), (w, .115, .045), EDGE, "matt", r=.010)]
    if kind == 1:
        p += [box((0, -.045, .46), (.62, .035, .92), "#1FA08A", "shiny", r=.010), ball((.22, -.075, .46), .035, GOLD, "metal"), box((0, .075, .48), (.84, .10, .96), "#B4472F", "matt", r=.006)]
        p += [box((0, .075, z), (.85, .104, .014), "#E9D9C0", "matt", r=0) for z in (.16, .32, .48, .64, .80)] + [box((x, .075, .968), (.014, .10, .004), "#E9D9C0", "matt", r=0) for x in (-.21, 0, .21)]
        b = copy(board); b.location, b.rotation_euler, b.scale = (0, -.10, H + .10), (math.radians(-52), 0, 0), (1.55,) * 3; p.append(b)
    return holder("sheet", p)


def knob_door():
    """EXIT, painted on: flat colours, a brush line round it, a knob that is a yellow spot, and drips."""
    import brand
    w, h = .58, .98
    k = [box((0, 0, h / 2), (w, .006, h), "#1FA08A", "matt", r=0), *[box((0, -.005, z), (w * .66, .004, h * .32), "#3FC4A8", "matt", r=0) for z in (.28, .68)], tube([(-w / 2, -.004, .0), (-w / 2 + .01, -.004, h), (w / 2 - .005, -.004, h + .012), (w / 2, -.004, 0)], .016, CREAM, smooth=False),
         cyl((w * .36, -.010, .48), .042, .004, GOLD, "matt", rot=(90, 0, 0), bevel=0)]
    k += [tube([(x, -.006, .01 + z0), (x + .004, -.006, .01 + z0 - d)], .013, c, "matt", smooth=False) for x, z0, d, c in ((-.20, .14, .12, "#1FA08A"), (.235, .47, .20, GOLD), (.20, .46, .10, GOLD))]
    s = box((0, -.004, h + .17), (w + .10, .006, .25), RED, "matt", r=0); e = brand.word("EXIT", w * .86, "#FFFFFF"); e.location = (0, -.012, h + .17)
    return holder("painted", [*k, s, e])


def bank():
    """A small bank with a pipe out of its roof. Stands at the origin."""
    import brand
    p = [box((0, 0, .05), (1.30, .80, .10), "#D8DEE8", "matt", r=.01), box((0, .06, .45), (1.02, .56, .72), "#F4F7FB", "matt", r=.01), box((0, 0, .84), (1.24, .78, .09), "#D8DEE8", "matt", r=.01), plate([(-.64, 0), (.64, 0), (0, .30)], .66, "#F4F7FB", "matt", (0, 0, .885), r=.01)]
    p += [cyl((x, -.28, .45), .065, .72, "#FFFFFF", "matt") for x in (-.48, -.20, .20, .48)] + [box((0, -.225, .33), (.24, .02, .48), "#27408B", "matt", r=.01)]
    w = brand.word("BANK", .62, "#27408B"); w.location = (0, -.350, 1.00); p.append(w)
    return holder("bank", p)


PIPE = [(2.40, -5.4, 1.1), (2.40, -5.15, 1.72), (2.40, 2.2, 1.72), (2.05, 2.95, 1.72), (.95, 3.02, 1.60)]
GATE_Y = -4.45                                                             # where the bank can shut it


def pipe():
    """Glass, with rings. The coins in it are extra."""
    path, k = rail(), []
    for a in np.radians((20, 92, 164, 236, 308)):                          # open rods: one must see the coins on a phone
        k.append(tube([(x + .165 * math.cos(a) * (1 if y < 2.5 else .8), y - .165 * math.cos(a) * (y >= 2.5), z + .165 * math.sin(a)) for x, y, z in PIPE[1:]], .016, "#FF7FC0", "shiny", smooth=False))
    for s in np.linspace(0, 1, 15):
        q, d = path(s), path(min(1, s + .01)) - path(max(0, s - .01))
        o = lathe((0, 0, 0), [(.150, -.03), (.185, -.03), (.185, .03), (.150, .03)], "#F0338A", "shiny", n=28)
        o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); o.location = q; k.append(o)
    k += [cyl((2.40, -5.30, 1.48), .185, .86, "#F0338A", "shiny"), ball((2.40, -5.30, 1.84), .19, "#F0338A", "shiny")]                # up out of the roof
    return holder("pipe", k)


def rail():
    p = np.array(PIPE[1:], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return lambda s: np.array([np.interp(s * d[-1], d, p[:, i]) for i in range(3)])


def dust(n):
    """Soft puffs without an edge: the puffs, and how thick they all are."""
    m = bpy.data.materials.new("dust"); m.use_nodes = True
    k, l = m.node_tree.nodes, m.node_tree.links
    k.clear()
    face, less, soft, thick, clear, body, mix, out = (k.new("ShaderNode" + q) for q in ("LayerWeight", "Math", "Math", "Math", "BsdfTransparent", "Emission", "MixShader", "OutputMaterial"))
    face.inputs[0].default_value, less.operation, soft.operation, thick.operation = .5, "SUBTRACT", "POWER", "MULTIPLY"
    less.inputs[0].default_value, soft.inputs[1].default_value = 1, 1.7
    body.inputs[0].default_value, body.inputs[1].default_value = (*lin("#E8D6B4"), 1), .62
    l.new(face.outputs["Facing"], less.inputs[1]); l.new(less.outputs[0], soft.inputs[0]); l.new(soft.outputs[0], thick.inputs[0]); l.new(thick.outputs[0], mix.inputs[0])
    l.new(clear.outputs[0], mix.inputs[1]); l.new(body.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    thick.inputs[1].default_value = .55
    puffs = [ball((0, 0, 0), 1, "#FFFFFF") for _ in range(n)]
    for o in puffs:
        o.data.materials[0] = m
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return puffs


# ------------------------------------------------------------------ things

def things():
    import brand

    def at_gate():
        d, w, h = DOOR
        join = brand.word("JOIN", .98, "#FFFFFF")
        sign = holder("join", [box((0, .03, 0), (1.22, .05, .46), RED, "shiny", r=.05), box((0, .05, 0), (1.30, .05, .54), GOLD, "metal", r=.06), join])
        sign.location = (GATE + d, .50, h + .46)
        tongue = holder("tongue", [plate([(-.33, 0), (.33, 0), (.33, 1.30), *[(.33 * math.cos(a), 1.30 + .33 * math.sin(a)) for a in np.linspace(0, math.pi, 20)], (-.33, 1.30)], .012, "#E0202E", "fabric", (0, 0, 0), (-90, 0, 0), r=.006)])
        arrows = [holder("arrow", [plate([(-.16, -.055), (.03, -.055), (.03, -.13), (.19, 0), (.03, .13), (.03, .055), (-.16, .055)], .03, c, "shiny", r=.012)]) for c in (GOLD, "#FFFFFF")]
        leaves = [leaf(w / 2, h, GOLD), leaf(w / 2, h, GOLD)]
        return dict(join=sign, tongue=tongue, arrows=arrows, leaves=leaves, lamps=bulbs([(GATE + d + a, .465, b) for a, b in arch(w + .18, h + .12)]), signlamps=bulbs([(GATE + d + a, .48, h + .46 + b) for a, b in [(x, s * .245) for s in (-1, 1) for x in np.linspace(-.60, .60, 9)]], .022))

    def in_hall():
        X, th = HALL, dict(phone_hall=stage.phone("#E8483F", "#8FD9FF", 1.2))
        b = exit_board()
        th["boards"] = [b]
        for x, y, z, s in ((FIRST, .50, 1.44, 1), (SMALL - .08, .50, 1.02, 1.15), (LOUD, .50, 1.44, 1)):
            q = copy(b); q.location, q.scale = (X + x - .18 * (s == 1), y, z), (s,) * 3; th["boards"].append(q)
        for i in range(6):                                                 # all over the place, on sticks
            q = copy(b); q.location = (X + .1 + i * 2.55 + .35 * (i % 2), 1.95, 2.24); q.scale = (1.1,) * 3; cyl((X + .1 + i * 2.55 + .35 * (i % 2), 2.0, 2.05), .02, .3, "#8A5A36", "wood")
        away(b)
        d1, l1 = doorway(.74, 1.20, bricks(.74, 1.20)); d1.location = (X + FIRST - .18, .55, 0)
        d2, l2 = doorway(.74, 1.20, bricks(.74, 1.20)); d2.location, d2.scale = (X + SMALL - .08, .55, 0), (.42,) * 3
        plank = [box((0, .0, .60), (.74, .02, 1.20), "#FFE08A", "matt", r=0)]
        pic = holder("portrait", face_plate(.24)); pic.location = (0, .020, .66)
        d3, l3 = doorway(.74, 1.20, holder("inside", [*plank, pic])); d3.location = (X + LOUD - .18, .55, 0)
        th |= dict(leaf1=l1, leaf2=l2, leaf3=l3, horn=horn(.17), rings=waves(), spring=bits.Cable(.014, "#C8CED8", 60))
        # the door he came through, from the inside
        join = brand.word("JOIN", .80, "#FFFFFF"); w, h = .86, 1.16
        flat = [box((0, 0, h / 2), (w + .30, .004, h + .16), "#F0338A", "matt", r=0), box((0, -.003, h / 2 - .03), (w, .004, h), GOLD, "matt", r=0), box((0, -.006, h / 2 - .03), (.012, .004, h), "#B9772A", "matt", r=0), *[box((s * .21, -.006, z), (.28, .004, h * .33), CREAM, "matt", r=0) for s in (-1, 1) for z in (.30, .80)], *[cyl((s * .06, -.010, .56), .032, .004, "#E07A1C", "matt", rot=(90, 0, 0), bevel=0) for s in (-1, 1)],
                box((0, -.003, h + .25), (1.02, .004, .31), RED, "matt", r=0)]
        flat += [cyl((a, -.006, b), .026, .004, "#FFF3B8", "matt", rot=(90, 0, 0), bevel=0) for a, b in arch(w + .15, h + .04, 24)]
        flat += [tube([(x, -.008, z), (x + .003, -.008, z - q)], .012, c, "matt", smooth=False) for x, z, q, c in ((-.50, .02, .0, "#F0338A"), (.064, .55, .26, "#E07A1C"), (-.052, .55, .15, "#E07A1C"), (.37, 1.28, .20, RED), (-.43, 1.28, .30, RED), (-.20, 1.28, .12, RED))]
        join.location = (0, -.010, h + .25)
        th["painted"] = holder("painted", [*flat, join]); th["painted"].location = (X + PAINTED - .22, .545, 0)
        lathe((X - .62, .12, 0), [(.10, 0), (.115, .01), (.12, .21), (.126, .22), (.11, .22), (.108, .17), (.01, .17)], "#DDE3E8", "metal"); cyl((X - .62, .12, .18), .106, .02, "#F0338A", "shiny")          # whoever painted it has just left
        cyl((X - .55, .10, .33), .016, .36, "#B5713C", "wood", rot=(0, 24, 0)); ball((X - .40, -.25, .004), (.13, .08, .010), "#F0338A", "shiny"); ball((X - .22, -.34, .004), (.05, .035, .008), "#F0338A", "shiny")
        # where Pip lives now
        ink = "#6B3A1E"
        for j in range(6):
            for i in range(3):
                x0, z0 = X + LIVING - 1.02 + i * .27, 1.50 - j * .175
                for k in range(4):
                    tube([(x0 + k * .045, .543, z0), (x0 + k * .045 + .006 * math.sin(i * 5 + k * 3 + j), .543, z0 - .115)], .0075, ink, smooth=False)
                tube([(x0 - .03, .540, z0 - .095), (x0 + .17, .540, z0 - .022)], .0075, ink, smooth=False)
        box((X + LIVING + .02, -.22, .012), (.86, .62, .024), "#F0A03A", "fabric", r=.010); box((X + LIVING + .02, -.22, .016), (.74, .50, .024), "#FFF0CC", "fabric", r=.010)
        lathe((X + LIVING + .72, .05, 0), [(.10, 0), (.13, .20), (.14, .21), (.11, .21)], "#D9523F", "matt")
        for i in range(9):                                                 # a plant that has given up too
            a = i * 2.4
            tube([(X + LIVING + .72, .05, .20), (X + LIVING + .72 + .09 * math.cos(a), .05 + .07 * math.sin(a), .46), (X + LIVING + .72 + .20 * math.cos(a), .05 + .14 * math.sin(a), .30 - .04 * (i % 3))], .018, "#7FA04A", "leafy", taper=(.6, 1.2, .1))
        return th

    def in_maze():
        X = MAZE
        board = exit_board(.60)
        th = dict(phone_maze=stage.phone("#E8483F", "#8FD9FF", 1.2), walls=[sheet(w[3], w[4], board) for w in WALLS], board=board)
        th["front"] = [sheet(w[3], 0) for w in GATEWALL]
        sign = holder("join", [brand.word("JOIN", .98, "#FFFFFF"), box((0, .03, 0), (1.16, .05, .44), RED, "shiny", r=.04), box((0, .05, 0), (1.26, .05, .54), GOLD, "metal", r=.05), *[ball((a, -.01, s * .235), .030, "#FFE9A0", "glow") for s in (-1, 1) for a in np.linspace(-.56, .56, 8)]])
        sign.location, sign.rotation_euler = (X - .6, FRONT - .32, .98), (math.radians(-52), 0, 0)
        arrow = plate([(-.17, 0), (.17, 0), (.17, .62), (.40, .62), (0, 1.12), (-.40, .62), (-.17, .62)], .01, "#FFFFFF", "soft", (X - .6, FRONT - 1.30, .02), (-90, 0, 0), r=.002)
        rug = box((X - .6, FRONT - .80, .002), (.98, 1.50, .012), RED, "fabric", r=0)
        th["entrance"] = [sign, arrow, rug, box((X - .6, FRONT - .045, .50), (.78, .04, 1.0), GOLD, "metal", r=.01)]
        th["seat"] = sheet(1.2); th["seat"].location = (X + SEAT[0], SEAT[1], 0)
        th["box"] = [sheet(SIDE * 2) for _ in range(4)]                       # back, left, right, front
        th["paint"] = knob_door(); th["paint"].parent, th["paint"].location = th["box"][0], (.32, -.034, 0)
        th["bank"] = bank(); th["bank"].location = (X + 2.40, -5.45, 0)
        th["pipe"] = pipe(); th["pipe"].location = (X, 0, 0)
        c = stage.coin(); c.scale = (2.3,) * 3
        th["coins"] = [copy(c) for _ in range(44)]; away(c); th["coin0"] = c
        th["valve"] = holder("valve", [box((0, 0, .0), (.50, .07, .50), RED, "shiny", r=.03), box((0, 0, .32), (.10, .06, .22), "#D5DCE6", "metal", r=.01), box((0, 0, .45), (.34, .09, .08), "#FFB92E", "shiny", r=.02)])
        th["lock"], th["lp"] = bits.padlock()
        th["mic"], th["rings2"] = horn(.26), waves()
        th["pole"] = cyl((0, 0, 0), .035, 2.0, "#23252E", "shiny")
        th["dust"] = dust(30)
        th["heap"] = [copy(c) for _ in range(26)]
        return th
    return {"gate": at_gate, "hall": in_hall, "maze": in_maze}


# ------------------------------------------------------------------ what moves

def smooth(t, a, b):
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def steer(x, arm, pts, k=1.0, under=((0, 0, -1), (0, -1, 0))):
    """Lay one of Otto's arms along a path of this episode; k 0 leaves it where show.py put it."""
    if k <= .001:
        return
    p = rig.resample(pts, rig.CH)
    if k < 1:
        old = x.tip.get(arm)
        p = (rig.resample(rig.curl(int(arm[3])), rig.CH) if old is None else old) * (1 - k) + p * k
    x.tip[arm] = x.reach(arm, p, under=under)


def grab(x, arm, to, k=1.0, out=.16, up=.10):
    """One of Otto's arms (arm1 on our right, arm6 on our left) to a point in the world."""
    s = 1 if arm == "arm1" else -1
    a, b = np.array((s * .12, -.05, .44)), np.array(x.arm.matrix_basis.inverted() @ Vector(to))
    steer(x, arm, [a, a + (s * .17, -.11, -.02), a * .45 + b * .55 + (s * out, -.05, up), b], k)


def wing(x, side, to, k=1.0, drop=.05):
    """One of Pip's wings to a point in the world; k 0 leaves it where show.py put it."""
    s = 1 if side == "L" else -1
    a, b = np.array((s * .262, -.015, .625)), np.array(x.arm.matrix_basis.inverted() @ Vector(to))
    p = np.array([a, a * .5 + b * .5 + (s * .035, -.02, -drop), b])
    x.tip[side] = x.reach(f"wing.{side}", x.tip[side] * (1 - k) + rig.resample(p, 3) * k, under=(-1, .2, 0) if s > 0 else (1, 0, 0))


def lie(show, t, face=1.0):
    """Miso on her belly along the top of a wall: the sitting cat tipped forward, her head turned to us, a paw and the tail hanging down."""
    x, a, loud, nod, tilt, yaw, jump, shake, k = show._common("miso", t, t)
    head = float(a.get("at", t)[3])
    s = 1 if head < 0 else -1                                              # which side of her is ours
    breath = .012 * math.sin(t * 1.9)
    x.turn("body", 58, 0, 0, scale=(1, 1, 1 + breath), shift=(0, .06, -.045))
    x.turn("chest", 12, 0, s * 8)
    x.turn("head", -40 + nod, tilt + s * 60 * face, yaw + s * 40 * face)
    x.tip = {}
    sway = math.sin(t * 1.7)
    for leg, q in (("leg.L", 1), ("leg.R", -1)):
        ours = q == s                                                      # the paw on our side hangs down in front of the wall
        p = [(q * .09, -.115, .42), (q * (.20 if ours else .10), -.20, .36), (q * (.26 if ours else .10), -.26, .22), (q * (.265 if ours else .10), -.27, .06)]
        x.tip[leg] = x.reach(leg, p, under=(0, -1, 0))


def act(t, c, show):
    G = type("G", (), CUT)
    away(show.th["otto_phone"])
    {"gate": gate_, "hall": hall_, "maze": maze_}[show.place](t, show, G, show.th, show.S, show.E)


def gate_(t, show, G, th, S, E):
    oz, pip, X = show.x["otto"], show.x["pip"], GATE
    d, w, h = DOOR
    away(th["pip_phone"], th["shine"])
    gulp = smooth(t, G.SLURP, G.SLAM - .06)
    # the door snaps like a mouth, then opens wide
    wide = 24 + 20 * math.sin(t * 13) ** 2 * (t < S("a1")) + 8 * math.sin(t * 5)
    wide = wide + (105 - wide) * smooth(t, G.FREE - .5, G.FREE)
    wide *= 1 - smooth(t, G.SLAM - .10, G.SLAM)
    rattle = 3 * math.exp(-9 * (t - G.SLAM)) * abs(math.sin(40 * (t - G.SLAM))) if t > G.SLAM else 0
    for s, o in zip((-1, 1), th["leaves"]):
        o.rotation_mode = "XYZ"
        o.location, o.rotation_euler, o.scale = (X + d + s * w / 2, .60, .01), (0, 0, math.radians(-s * (wide + rattle))), (-s, 1, 1)
    # the red carpet is its tongue
    roll = pop(t, .05, .5) * (1 - gulp)
    lick = .05 * math.sin(t * 7) * (t < G.SLURP)
    o = th["tongue"]; put(o, (X + d + .12 * (1 - gulp), .66, .010)); o.scale = (1.25, -max(.01, (1.0 + lick) * roll), 1); o.rotation_euler = (0, 0, math.radians(7 + 3 * math.sin(t * 3.1)))
    blink_bulbs(th["lamps"], t, 9 if t > G.SLURP else 5); blink_bulbs(th["signlamps"], t + .1, 9 if t > G.SLURP else 5)
    bump = 1 + .10 * math.exp(-7 * (t - G.SLAM)) * math.cos(30 * (t - G.SLAM)) * (t >= G.SLAM)
    th["join"].scale = (bump,) * 3; th["join"].rotation_euler = (0, math.radians(2.2 * math.sin(t * 4)), 0)
    if t >= G.SLURP:
        k = (t - G.SLURP) / (G.SLAM - .08 - G.SLURP)
        k = min(1, k)
        y = -.55 + 2.0 * k ** 2.0
        pip.arm.location = (X + .20 * (1 - smooth(k, 0, .6)), y, .05 * abs(math.sin(k * 14)))
        pip.turn("body", -16 * math.sin(math.pi * min(1, k * 1.2)), 6 * math.sin(k * 16), 0)
        for s, side in ((0, "L"), (2.2, "R")):
            pip.turn(f"foot.{side}", -30 + 26 * math.sin(t * 24 + s), 0, 0)
        if k >= 1:
            pip.arm.location = (X, -40, 0)
    oz.arm.location.z += 1.76                                               # he looks over the wall, his arms hang down in front of it
    for o, arm, s in zip(th["arrows"], ("arm1", "arm6"), (1, -1)):         # this way, please
        q = .05 * math.sin(t * 7 + s)
        tip = Vector((s * (.66 + q), -.64, -.62 + .03 * math.sin(t * 5 + 2 * s)))
        steer(oz, arm, [(s * .12, -.05, .44), (s * .34, -.30, .50), (s * .60, -.54, .36), (s * .80, -.58, -.14), tip], 1, ((0, 0, -1), (0, 1, 0)))
        put(o, oz.arm.matrix_basis @ tip + Vector((-s * .03, -.05, -.03)), (0, (150 if s > 0 else 30) + 8 * math.sin(t * 7 + s), 0), 1.25)
    for i in (0, 2, 3, 4, 5, 7):                                           # the others stay behind the wall
        oz.reach(f"arm{i}", [np.array(p) * (.6, .6, 1) for p in rig.curl(i, far=.30, tight=.07)])


def phone(th, name, seen):
    """show.py makes one phone for all places, so each place has its own copy that goes where that one is."""
    a, b = th["pip_phone"], th[name]
    b.rotation_mode = "QUATERNION"
    b.location, b.rotation_quaternion = (a.location.copy(), a.rotation_quaternion.copy()) if seen else ((0, 0, -9), (1, 0, 0, 0))
    away(a, th["shine"])


def hall_(t, show, G, th, S, E):
    pip, cat, X = show.x["pip"], show.x["miso"], HALL
    station = PAINTED if t < G.D1 else FIRST if t < G.D2 else SMALL if t < G.D3 else LOUD if t < G.LIVE else LIVING
    for o, x in zip(show.lights["hall"]["normal"], (-1.9, 2.3, 1.4, -1.5)):
        o.location.x = X + station + x
    phone(th, "phone_hall", G.CALL <= t < G.VALVE)
    lie(show, t)
    swing = lambda o, a, deg, w=.20: setattr(o, "rotation_euler", (0, 0, math.radians(-deg * (pop(t, a, w) if t > a else 0))))  # noqa: E731
    swing(th["leaf1"], G.OPEN1, 112); swing(th["leaf2"], G.OPEN2, 112); swing(th["leaf3"], G.OPEN3, 118, .14)
    # knocking on a painted door
    if G.IN <= t < G.LEAVE - .2:
        k = abs(math.sin((t - G.IN) * 11))
        wing(pip, "L", (X + PAINTED + .06, .48 - .07 * k, .74), 1, 0)
    if G.D1 <= t < G.OPEN1 + .3 or G.D3 <= t < G.OPEN3 + .12:
        x = FIRST if t < G.D2 else LOUD
        wing(pip, "R", (X + x + .06, .36, .62), 1 - smooth(t, (G.OPEN1 if t < G.D2 else G.OPEN3) + .04, (G.OPEN1 if t < G.D2 else G.OPEN3) + .25), 0)
    # the loudspeaker on its spring
    k = pop(t, G.OPEN3 + .06, .22) if t > G.OPEN3 else 0
    loud = show.talk("otto", t)
    root = Vector((X + LOUD - .18, .50, .50))
    at = root + Vector((.05 * k, -.34 * k - .03, -.06 * k + .015 * math.sin(t * 31) * loud))
    turn = (-4, 6 * math.sin(t * 9) * loud, 24 * k)
    put(th["horn"], at if k > 0 else (0, 0, -9), turn, 1 + .05 * loud * math.sin(t * 38))
    n = np.linspace(0, 1, 30)
    q = np.array(at + Matrix.Rotation(math.radians(turn[2]), 3, "Z") @ Vector((0, .06, 0))) - np.array(root)
    th["spring"].o.hide_render = k <= 0
    th["spring"].lay([tuple(np.array(root) + q * s + np.array((.055 * math.cos(s * 31), 0, .055 * math.sin(s * 31)))) for s in n])
    sound(th["rings"], at, turn, t, loud if t > G.D3 else 0, .17, .30, .35)
    if G.D3 <= t < G.LIVE:                                                 # so loud that it blows him backwards
        pip.turn("tuft", -46 * loud + 5 * math.sin(t * 40) * loud, 20 * loud, 0)


def maze_(t, show, G, th, S, E):
    oz, pip, cat, X = show.x["otto"], show.x["pip"], show.x["miso"], MAZE
    at = lambda x, y, z=0.0: Vector((X + x, y, z))  # noqa: E731
    phone(th, "phone_maze", G.FALL <= t < G.NOTWALLS)
    cat.place(at(SEAT[0], SEAT[1], H + .02) if t < G.LAST else at(0, -40), -66, .86)
    lie(show, t, .9)

    # ---- the fall: first seen from beside Pip, then a little later from above
    if t < G.FALL:
        s = -1.0
    elif t < G.NOTWALLS:
        s = t - G.FALL + .30
    elif t < G.WAVE:
        s = -1.0                                                           # he sees it before it gets to him
    elif t < G.BOX:
        s = t - G.WAVE + START_S
    else:
        s = 9.0
    for o, (x, y, turn, w, kind, row, late, way) in zip(th["walls"], WALLS):
        y -= .52 * (t >= G.BOX and (x, y) == (-.6, 1.2))                   # or its EXIT would lie inside Otto's four walls
        put(o, at(x, y, .01 + .012 * (row % 3)), (-way * angle(row, s - late), 0, turn))
    for i, (o, (x, y, turn, w, kind)) in enumerate(zip(th["front"], GATEWALL)):  # the front falls out of the picture
        put(o, at(x, y, .01), (angle(0, s - .05 * i), 0, 0))
    gone = t >= G.FALL
    if gone:
        away(*th["front"])
    sign, arrow, rug, door = th["entrance"]
    for o in (sign, door):
        o.location.z = -9 if gone else {sign: .98, door: .50}[o]
    put(th["seat"], at(*SEAT))

    # ---- four walls for Otto
    back, left, right, front = th["box"]
    put(back, at(0, BACK, 0))
    hit = HITS
    for o, (p, h0), (q, h1), a in zip((left, right, front), (((-1.51, 2.4), 0), ((1.51, 2.4), 0), ((0, 2.36), 0)), (((-SIDE, 3.0), 90), ((SIDE, 3.0), -90), ((0, 2.38), 0)), hit):
        k = min(1, max(0, (s - a) / .46))
        u = k * k * (3 - 2 * k)
        land = s - a - .46
        wob = 7 * math.exp(-6 * land) * math.sin(land * 24) if land > 0 else 0
        place = at(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, (.006 if o is not front else 0) + .75 * 4 * k * (1 - k))
        put(o, place, (-16 * math.sin(math.pi * k) + wob, 0, h0 + (h1 - h0) * u))
    if G.NOTWALLS <= t < G.WAVE:
        away(front, *[o for o, w in zip(th["walls"], WALLS) if w[1] >= 1.0 and w[1] < 2.0 and abs(w[0]) < 2])
    front.scale.z = .62                                                    # torn in half, so we can look in
    for o in (left, right):                                                # they tremble before they are hit
        o.rotation_euler.y += math.radians(.8 * math.sin(t * 47)) * (G.NOTWALLS <= t < G.BOX)

    if G.NOTWALLS <= t < G.BOX:
        show.x["otto"].face(lids=60, worry=18)                             # eyes wide open: real alarm, also between two moods

    # ---- the ground shakes, and dust
    if G.FALL <= t < G.BOX:
        for j, a in enumerate([*LANDS[:5], hit[0] + .46, hit[1] + .46, hit[2] + .46]):
            q = s - a
            if 0 <= q < .35:
                show.cam.location.z += .05 * math.exp(-11 * q) * math.cos(q * 42)
    for i, o in enumerate(th["dust"]):
        j = i // 6
        q = s - LANDS[j] - .01 * (i % 6) if G.FALL <= t < G.BOX else -1
        if 0 <= q < .75:
            g = 1 - math.exp(-5 * q)
            put(o, at(-2.0 + .8 * (i % 6) + .15 * math.sin(i * 7), -2.4 + CELL * (j + 1) + .30 * g, .10 + .16 * g), (0, 0, 0), (.15 + .28 * g) * (1 - smooth(q, .45, .75)) + .001)
        else:
            away(o)

    # ---- the money pipe
    path = rail()
    p = th["pipe"]
    d = s - LANDS[1]
    drop = min(1, max(0, d / .5)) ** 2
    put(p, at(.0 + .75 * drop, 0, -1.55 * drop), (0, 0, 0))
    if t >= G.BOX:
        away(p)
    flow = t * .16 if t < G.SHUT else G.SHUT * .16
    n = len(th["coins"])
    for i, o in enumerate(th["coins"]):
        k = (flow + i / n) % 1
        if t >= G.SHUT:                                                    # what is past the gate runs out
            k += (t - G.SHUT) * .9 * (1 + .3 * math.sin(i * 5))
        if t >= G.SHUT + .9 or k > 1 or t >= G.BOX:
            away(o); continue
        q = path(k)
        put(o, at(q[0], q[1], q[2] - .04 + .03 * math.sin(i * 9)), (0, t * 200 + i * 77, 60 + 40 * math.sin(i * 3)), 2.1)
    shut = pop(t, G.SHUT - .10, .16) if t > G.SHUT - .1 else 0
    jolt = .03 * math.exp(-8 * (t - G.SHUT)) * math.sin(50 * (t - G.SHUT)) if t > G.SHUT else 0
    v = at(PIPE[1][0], GATE_Y - .05, PIPE[1][2] + .62 * (1 - shut) + jolt)
    put(th["valve"], v, (0, 0, 0), 1.0)
    jump = .16 * math.sin(math.pi * min(1, max(0, (t - G.SHUT + .42) / .34)))
    put(th["lock"], v + Vector((0, 0, .49 + jump)), (0, 4 * math.sin(t * 5), 0), 1.35)
    bits.lock_face(th["lp"], (-.2, -.3), .9, 0, 1 - shut, 0, t)
    if t >= G.FALL:
        away(th["valve"], th["lock"])
    put(th["bank"], at(2.40, -5.45))

    # ---- his money, and his loudspeaker
    for i, o in enumerate(th["heap"]):
        if t < G.BOX and not G.NOTWALLS <= t < G.BOX:
            r = .30 * math.sqrt((i % 13) / 13)
            put(o, at(.45 + r * math.cos(i * 2.4) * .5, 3.15 + r * math.sin(i * 2.4) * .7, .05 + .05 * (i // 5)), (80 + 9 * math.sin(i), 20 * math.sin(i * 3), i * 50), 2.0)
        else:
            away(o)
    loud = show.talk("otto", t) if t < G.D1 else 0
    if t < G.D1:
        k = pop(t, G.HORN - .10, .3)
        turn = (-38, 0, 30)
        spot = at(-2.15, -3.05, 1.20 + .70 * k)
        put(th["mic"], spot, turn, (1.25 + .10 * loud * math.sin(t * 38)) * max(k, .01)); put(th["pole"], at(-2.15, -3.03, .25 + .65 * k)); sound(th["rings2"], spot, turn, t, loud, .28, .62, .7)
    elif G.DRY <= t < G.LAST:
        away(*th["rings2"], th["mic"], th["pole"])
    else:
        away(th["mic"], th["pole"], *th["rings2"])
    # ---- a painted knob
    if t >= G.LAST:
        k = smooth(t, G.LAST + .25, G.LAST + .55)
        knob = at(.53, BACK - .07, .48)
        slip = .05 * math.sin((t - G.LAST) * 16) * (G.LAST + .55 < t < G.LAST + 1.3)
        grab(oz, "arm1", knob + Vector((slip, -.02, .03)), k, .10, .10)
