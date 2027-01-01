"""Season 1, episode 12, "The Buyer Who Paid Too Much": Otto falls in love with a crooked old lamp, pays far too much, and wants the extra back.

How the trick comes out: plain logic. Pip only wants to cancel, the lamp agrees, and Otto has no answer. Then his huge coin rolls over to
Miso and turns round: cardboard. The lamp is a silent fourth character, see `Lamp` and LAMP. Run it with show.py.
"""

import math

import bits
import bpy
import numpy as np
import stage
import wardrobe
from kit import add, lin, paint, sheet
from locations import LIGHT
from mathutils import Matrix, Vector
from rig import resample
from stage import ball, box, cyl, hold, holder, lathe, plate, pop, tube
from trio import empty, put, ring_path

PAUSES = {"a1": 1.00, "b1": .42, "c1": .50, "c2": .26, "d1": .42, "e1": .36, "f1": .45, "g1": 2.80, "g2": .42, "h1": .55, "i1": 1.62}
OTTO, STAND, PIP, SEAT = (-1.43, -.05, 8), (-.74, .06), (.00, -.05, 0), (.72, .42, .285, -6)
CUT, LAMP, NODS, WINKS = {}, [], [], []
COIN = .20                                                                 # its radius: nearly as wide as Otto's head

# The room in the evening, a little darker than "night", so that the lamp counts. `act` turns it down further when the lamp takes over.
ROOM = dict(home=[(46, "#FFD8AE"), (26, "#86A9FF"), (66, "#FFAE62"), (52, "#7C9BFF")], sky=("#6E86C4", .18))
LIGHT["ep12"] = {"home": list(ROOM["home"]), "sky": {"home": ROOM["sky"]}}


def script(S, E):
    W = lambda k, q: S(k) + q * (E(k) - S(k))  # noqa: E731               # inside a line: 0 is its start, 1 its end
    CUT.update(WHO=S("b1", -.24), PAY=S("c1", -.32), SEND=S("c2", -.16), SUM=S("d1", -.24), NO=S("e1", -.20), WHY=S("f1", -.26), HUSH=E("f1", .22), FAKE=S("g1", -.28), REAL=S("g2", -.28), KEEP=S("h1", -.36), SNEAK=S("i1", -1.25))
    c = CUT
    c.update(OLD=W("b1", .55), ROLL=c["FAKE"] - 1.35, SPIN=W("g1", .44), TURN=W("g1", .80), COIN=W("g2", .62), SWING=c["SNEAK"] + .55, DODGE=E("i1", .22), PULL=E("i1", .95))
    c.update(SLIP=c["ROLL"] - .34, HOP=c["ROLL"] + .95, CATCH=c["ROLL"] + 1.26)
    G, END = type("G", (), c), E("i1", 2.8)
    LAMP[:] = [
        # the picture in the frame, flattered and a little afraid
        (0, dict(pose="shy", glow=.55)), (.45, dict(pose="rest", glow=.9)), (S("a1", -.02), dict(pose="wince", glow=.35)), (W("a1", .55), dict(pose="rest", glow=.8)), (E("a1", -.1), dict(pose="right", glow=.6)),
        # my crooked old lamp?
        (G.WHO, dict(pose="left", glow=.6)), (S("b1", .05), dict(pose="right", glow=.8)), (W("b1", .32), dict(pose="tall", glow=.9)), (G.OLD, dict(pose="droop", glow=.25)), (E("b1", .05), dict(pose="low", glow=.35)),
        (G.PAY, dict(pose="back", glow=.9)), (G.SEND, dict(pose="left", glow=.5)), (W("c2", .5), dict(pose="peer", glow=.6)),
        # then we cancel: an idea is a lamp that lights up
        (G.SUM, dict(pose="right", glow=.45)), (W("d1", .46), dict(pose="tall", glow=1.7)), (W("d1", .75), dict(pose="left", glow=1.3)), (E("d1", .05), dict(pose="right", glow=1.2)),
        (G.NO, dict(pose="back", glow=.4)),
        (G.WHY, dict(pose="left", glow=.8)), (W("f1", .36), dict(pose="pal", glow=.9)), (W("f1", .70), dict(glow=1.3)), (E("f1", .02), dict(pose="left", glow=1.0)),
        # nobody says a word, but somebody squeaks
        (G.HUSH, dict(pose="left", glow=.6)), (G.HUSH + .28, dict(pose="peer", glow=.8)), (G.SLIP + .05, dict(pose="back", glow=.6)),
        (G.ROLL, dict(pose="floorleft", glow=.7)), (G.ROLL + .22, dict(pose="tall", glow=.8)), (G.ROLL + .42, dict(pose="floorright", glow=.7)),
        (G.REAL, dict(pose="pal", glow=.9)), (G.COIN, dict(pose="umbrella", glow=1.4)),
        # you're not for sale
        (G.KEEP, dict(pose="low", glow=.25)), (S("h1", .05), dict(pose="lookup", glow=.5)), (W("h1", .45), dict(pose="right", glow=1.0)), (W("h1", .72), dict(pose="tall", glow=1.6)), (E("h1", .02), dict(pose="proud", glow=2.3)),
        # and straight into his face
        (G.SNEAK, dict(pose="proud", glow=1.3, beam=0)), (G.SWING, dict(pose="shine", glow=2.6, beam=1, speed=1.3)), (G.PULL + .32, dict(glow=1.3, beam=.22)), (G.PULL + .80, dict(pose="nose", speed=.7)),      # the beam softens, or the black beret looks grey
    ]
    LAMP.sort(key=lambda b: b[0])
    NODS[:] = [(W("d1", .80), 1), (E("d1", .12), .9), (W("f1", .74), 1.1), (W("f1", .96), .9), (E("g1", -.1), .8), (W("g2", .80), .8), (E("i1", .05), .5)]
    WINKS[:] = [.30, .42, G.OLD + .08, G.OLD + .20, G.OLD + .40, W("c2", .62), G.HUSH + .55, W("d1", .44), W("f1", .74), W("f1", .96), S("h1", .30), E("i1", .62), E("i1", .74), E("i1", 1.75), E("i1", 1.87)]
    left = (-28, -18, 0)                                                   # where Pip sees the lamp and the buyer
    return dict(
        end=END, wear="critic", light="ep12", cast={"home": ("pip", "otto", "miso")},
        shots=[
            (0, ("home", (-1.02, -3.60, .92), (-1.02, -3.30, .92), (-1.02, 0, .79), (-1.02, 0, .81), 42, 3.6)),          # a masterpiece
            (G.WHO, ("home", (-.32, -3.18, .84), (-.32, -3.03, .84), (-.33, 0, .81), (-.33, 0, .82), 42, 3.0)),
            (G.PAY, ("home", (-1.72, -2.90, .90), (-1.70, -2.75, .92), (-1.67, 0, .82), (-1.67, 0, .83), 42, 2.6)),           # the price of a lamp
            (G.SEND, ("home", (-.95, -2.28, .78), (-1.00, -2.03, .80), (-1.34, 0, .84), (-1.36, 0, .86), 46, 2.4)),
            (G.SUM, ("home", (-.18, -3.38, .66), (-.24, -3.25, .68), (-.35, 0, .80), (-.36, 0, .81), 42, 2.8)),
            (G.NO, ("home", (-1.48, -2.15, .92), (-1.46, -1.90, .92), (-1.43, 0, .84), (-1.43, 0, .84), 44, 2.2)),
            (G.WHY, ("home", (-.84, -3.22, .58), (-.72, -3.08, .62), (-.36, 0, .82), (-.35, 0, .83), 42, 2.8)),
            (G.HUSH, ("home", (-1.54, -3.25, .92), (-1.54, -3.18, .92), (-1.54, 0, .80), (-1.54, 0, .78), 42, 2.8)),           # no answer
            (G.ROLL, ("home", (-.95, -3.05, .80), (.78, -2.95, .90), (-.98, 0, .62), (.80, 0, .74), 42, 4.5)),            # the coin leaves him
            (G.FAKE, ("home", (.90, -2.00, 1.00), (.90, -1.84, 1.00), (.905, .25, .92), (.905, .25, .92), 46, 2.8)),
            (G.REAL, ("home", (.60, -3.55, .96), (.60, -3.32, .96), (.60, .1, .71), (.60, .1, .71), 42, 6.0)),
            (G.KEEP, ("home", (-.31, -2.98, .92), (-.31, -2.68, .98), (-.29, 0, .84), (-.29, 0, .90), 42, 2.8)),
            (G.SNEAK, ("home", (-1.22, -3.55, .92), (-1.32, -3.30, .92), (-1.22, 0, .80), (-1.32, 0, .80), 42, 3.6)),          # I prefer the dark
        ],
        otto=[
            (0, dict(mood="plead", to=(26, 20, 6), front="give", side="floor", phone=0, at=OTTO, tilt=10, nod=2)), (.5, dict(mood="greedy", tilt=-4, nod=6)), (S("a1", -.04), dict(mood="greedy", to="us", side="up", nod=-8, tilt=-6, hop=True)), (S("a1", .55), dict(nod=3, tilt=6)),
            (W("a1", .55), dict(mood="sweet", to=(28, 20, 4), tilt=12, nod=3)), (E("a1"), dict(tilt=6, nod=7)),
            (G.WHO, dict(front="floor", side="floor", at=(-2.05, -.05, 8))),
            (G.PAY, dict(at=OTTO, mood="sweet", to=(-18, -18, 6), front="floor", side="give", tilt=-6, nod=0)), (S("c1", -.03), dict(mood="shock", to="us", front="chin", nod=-7, tilt=4, hop=True)), (W("c1", .40), dict(mood="sad", tilt=-9, nod=5, to=(-16, -16, 4))), (W("c1", .72), dict(mood="plead", to="us", tilt=7, nod=-2)),
            (G.SEND, dict(mood="sneaky", front="give", to=(20, 12, 0), tilt=-7, nod=5, at=(-1.43, -.05, 16))), (W("c2", .45), dict(mood="greedy", tilt=6, nod=-3)), (E("c2"), dict(mood="sneaky", nod=6)),
            (G.SUM, dict(at=(-2.05, -.05, 8), front="floor")), (G.NO, dict(at=OTTO, mood="panic", to="us", front="up", side="give", back=1, nod=-8, tilt=-6, shake=1.5, hop=True)), (W("e1", .34), dict(tilt=8, nod=2, hop=True)), (W("e1", .62), dict(mood="plead", tilt=-6, nod=-4, front="hug")), (E("e1"), dict(mood="panic", nod=5)),
            (G.WHY, dict(at=(-2.05, -.05, 8), front="floor", back=0)), (G.HUSH, dict(at=OTTO, mood="shock", to=(14, 16, 0), front="floor", side="give", back=0, nod=-2, tilt=0)), (G.HUSH + .34, dict(mood="think", to=(-4, -24, 8), tilt=5)), (G.HUSH + .62, dict(mood="sulk", to=(8, 22, 6), tilt=-4, nod=4)), (G.SLIP + .05, dict(mood="panic", to=(-20, -18, -12), side="up", nod=6, hop=True)),
            (G.ROLL, dict(mood="panic", to=(24, 20, -8), front="give")),
            (G.KEEP, dict(front="floor", at=(-1.58, -.05, 12), snap=True)), (W("h1", .55), dict(front="give", speed=.5)),                          # one arm is already on its way
            (G.SNEAK, dict(mood="sneaky", to=(20, 18, 8), front="give", side="floor", tilt=12, nod=8, at=(-1.55, -.05, 12), back=0)), (G.SWING + .10, dict(mood="shock", nod=-8, tilt=-8, hop=True, to=(10, 8, 4), front="up")), (G.SWING + .42, dict(mood="sulk", nod=3, tilt=-5, to=(4, 0, -8))),
            (S("i1", .05), dict(tilt=4, nod=-2)), (W("i1", .6), dict(tilt=-6, nod=6)), (G.DODGE, dict(at=(-1.76, -.05, 0), tilt=-10, mood="shock", to=(16, 22, 6), nod=0)), (G.DODGE + .42, dict(mood="sulk", tilt=-4, to="us")), (G.PULL, dict(nod=-4, tilt=2, to="us", side="floor", at=(-1.68, -.05, 0))), (G.PULL + .20, dict(nod=10, tilt=-3)), (G.PULL + .62, dict(mood="smug", nod=-8, tilt=7, front="hug")), (G.PULL + 1.3, dict(tilt=-5, nod=-5)),
        ],
        pip=[
            (0, dict(at=(.7, .3, 0), phone=0, R="down", L="down", mood="unsure", to=left)),
            (G.WHO, dict(at=PIP, mood="shock", to=left, nod=4, L="chest", tilt=-5)), (S("b1", .30), dict(mood="unsure", tilt=6, R="out")), (G.OLD + .12, dict(mood="worried", to=(-24, -18, -10), nod=6, R="low")), (E("b1"), dict(mood="doubt", to="us", tilt=-6, nod=0)),
            (G.SUM, dict(mood="doubt", to=(-22, -16, 0), R="down", L="chest", tilt=-7, nod=2)), (W("d1", .42), dict(mood="happy", to="us", tilt=6, L="talk", nod=-3)), (W("d1", .72), dict(tilt=-3, nod=6)), (E("d1"), dict(mood="happy", nod=0, tilt=5, to=left)),
            (G.WHY, dict(mood="calm", to=(-24, -18, 2), tilt=-10, nod=3, L="down", R="low")), (W("f1", .36), dict(mood="happy", tilt=8, L="out", to=(-14, -10, 0))), (W("f1", .74), dict(nod=8, tilt=3)), (E("f1"), dict(mood="calm", nod=0, tilt=-6, to=left)),
            (G.ROLL, dict(mood="calm", to=(-28, -20, -16), L="chest", R="down", tilt=0, nod=8)), (G.ROLL + .45, dict(mood="shock", to=(0, 0, -18), hop=True, L="chest", R="low")), (G.ROLL + .78, dict(mood="calm", to=(32, 20, -8), nod=3)),
            (G.REAL, dict(mood="worried", to=(18, 14, 0), L="hug", R="hug", tilt=4, nod=3, at=(.11, -.05, 8))), (G.COIN, dict(mood="scared", to=(0, 0, -16), nod=10, tilt=-4)), (W("g2", .92), dict(mood="sad", to="us", nod=2, tilt=6)),
            (G.KEEP, dict(mood="calm", to=(-30, -18, -8), L="down", R="out", at=PIP, tilt=-7, nod=5)), (S("h1", .15), dict(mood="happy", tilt=-3, nod=0)), (W("h1", .55), dict(mood="happy", to=(-30, -18, 6), nod=-4, tilt=5)), (E("h1", .05), dict(mood="joy", to=(-28, -16, 10), nod=-7, L="chest")),
            (G.SNEAK, dict(at=(.7, .3, 0))),
        ],
        miso=[
            (0, dict(mood="calm", to="pip", at=(1.6, *SEAT[1:]))), (G.ROLL, dict(at=SEAT, mood="bored", to=(-34, -12, -12), nod=8)), (G.ROLL + .70, dict(mood="dry", to=(-10, -4, -6), nod=3)), (G.CATCH, dict(to=(20, 12, 0), nod=0)),
            (G.FAKE, dict(mood="dry", to=(22, 14, 0), tilt=4)), (W("g1", .30), dict(tilt=-3, to=(14, 10, 2))), (G.TURN, dict(to="us", mood="calm", tilt=5, nod=4)),
            (G.REAL, dict(mood="calm", to="pip", tilt=-4, nod=2)), (W("g2", .45), dict(mood="kind", tilt=4)), (E("g2", -.1), dict(mood="dry", to="us", nod=4)),
        ],
        tips=[(G.TURN, E("g2", .15), "Clue: pays too much, wants some back"), (E("i1", .35), END, "Never pay back the \"extra\". Cancel the sale.")],
        cues=[(0, "joy"), (.45, "creak"), (S("a1", -.03), "open"), (G.WHO, "cut"), (W("b1", .32), "creak"), (G.OLD, "sad"), (G.PAY, "coin"), (S("c1", -.02), "shock"), (G.SEND, "cut"), (G.SUM, "cut"), (W("d1", .44), "pop"), (W("d1", .80), "creak"), (G.NO, "shock"), (G.WHY, "cut"), (W("f1", .74), "creak"),
              (G.HUSH + .30, "creak"), (G.SLIP, "boing"), (G.SLIP + .28, "coin"), (G.ROLL + .22, "creak"), (G.HOP, "boing"), (G.CATCH, "pop"), (G.TURN, "knock"), (G.REAL, "cut"), (G.COIN, "coin"), (G.KEEP, "cut"), (W("h1", .45), "creak"), (E("h1", .25), "joy"), (G.SWING, "beam"), (G.SWING + .05, "shock"), (G.DODGE + .18, "creak"), (G.PULL, "pop"), (E("i1", 1.75), "big")],
        moods=[(0, 2), (G.PAY, 0), (G.SUM, 2), (G.NO, 0), (G.WHY, 2), (G.HUSH, 1), (G.REAL, 1), (E("h1", -.1), 2), (G.SNEAK, 0), (G.DODGE, 1)],
        silent=[(G.HUSH, G.SLIP)],
    )


# ------------------------------------------------------------------ what an art critic wears

def critic(root, body):
    """A black beret, worn on one side, and a long yellow scarf."""
    ink, wool, pale = "#1D1B2A", "#F4B731", "#FFF0CF"
    at = np.array((0, .095, 1.085))
    b = empty("beret", tuple(at), root); b["bone"] = "bulb"
    q = ring_path(wardrobe.HEAD, (.16, -.13), 1.085, off=.008)
    put(tube(q - at, .017, "#3A3650", "fabric", closed=True), b)
    put(lathe((-.050, .010, .016), [(.215, -.020), (.262, -.030), (.312, -.014), (.332, .022), (.315, .066), (.25, .112), (.14, .150), (.01, .165)], ink, "fabric", rot=(-9, -13, 0), n=72), b)
    put(tube([(-.085, .035, .165), (-.092, .035, .205), (-.080, .035, .232)], .013, ink, "leather"), b)
    h = empty("hood", (0, 0, 0), root); h["bone"] = "head"                  # the same beret, pulled down over the eyes: see `hood`
    for o in (shell(ink, 0, paint("#100F19", "matt"), 32), tube([(0, 0, i * .01) for i in range(90)], .017, "#2A2740", "matt", closed=True)):
        put(o, h)
    put(tube(ring_path(wardrobe.HEAD, (0, .16), .522, off=.026), .042, wool, "fabric", closed=True), root)
    put(tube(ring_path(wardrobe.HEAD, (.12, .10), .470, off=.030), .040, wool, "fabric", closed=True), root, "body")
    z = np.linspace(.470, .215, 12)
    y = np.minimum.accumulate(np.array([body(.085, v) for v in z])) - .034
    for lo, hi, c in ((0, .80, wool), (.80, .90, pale), (.90, 1, wool)):
        s = sheet(lambda u, v: (.085 + (u - .5) * (.105 + .03 * v) + .018 * v, np.interp(lo + (hi - lo) * v, np.linspace(0, 1, 12), y) - .010 * np.sin(u * math.pi), np.interp(lo + (hi - lo) * v, np.linspace(0, 1, 12), z)), 7, 10, c, "fabric", thick=.018)
        put(s, root, "body")
    for i in range(6):
        x = .052 + i * .026
        put(tube([(x, y[-1] - .006, .218), (x + .004, y[-1] - .016, .172)], .008, wool, "fabric"), root, "body")


wardrobe.COSTUME["critic"] = critic
HOOD = []                                                                  # rings round his head, eyes and all, from the brow line to the top


def hood(otto, k):
    """Pull the beret down: k 0 is where it belongs, 1 is over the eyes. Its points follow his head."""
    cloth, rim = sorted((o for o in otto.arm.children_recursive if o.parent and o.parent.name.startswith("hood")), key=lambda o: o.type == "CURVE")
    cloth.hide_render = rim.hide_render = k < .01
    if k < .01:
        return
    if not HOOD:
        HOOD.extend(ring_path(wardrobe.HEAD, (0, 0), z, n=128, off=.014 + .040 * min(1, max(0, (z - .60) / .07)) - .030 * max(0, z - .85) / .4 + .004 * math.sin(z * 75)) for z in np.linspace(.60, 1.20, 31))
    z = np.linspace(1.20, 1.10 - .47 * k, 31)
    at = np.maximum(0, z - .60) / .02
    i = np.clip(at.astype(int), 0, 29); u = (at - i)[:, None, None]
    grid = np.array(HOOD)
    v = grid[i] * (1 - u) + grid[i + 1] * u
    top = v[0].mean(0) + (0, .01, .055)
    v = np.concatenate([(v[0] * .55 + top * .45 + (0, 0, .012))[None], v])
    cloth.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); cloth.data.update()
    rim.data.splines[0].points.foreach_set("co", np.c_[v[-1][np.linspace(0, 127, 90).astype(int)], np.ones(90)].ravel()); rim.data.update_tag()


# ------------------------------------------------------------------ the lamp

# Where the top of the shade is (from the middle of the foot), where its open side looks: a to our right, f towards us, in degrees.
POSES = dict(rest=(.15, -.03, 1.01, 8, 20), shy=(.17, -.03, .93, 26, 4), wince=(.15, .02, .93, 20, 2), back=(.24, .02, 1.02, 24, 10), left=(-.05, -.04, 1.03, -36, 20), right=(.07, -.04, 1.03, 36, 20), tall=(.07, -.04, 1.19, 4, 34), droop=(-.12, -.05, .79, -6, 2), low=(-.06, -.05, .86, -16, 8), peer=(-.16, -.10, 1.00, -54, 14),
             pal=(.13, -.05, 1.12, 30, 24), floorleft=(-.03, -.14, .88, -36, 32), floorright=(.24, -.12, .88, 34, 30), umbrella=(.34, -.12, 1.20, 34, 24), lookup=(.20, -.05, .92, 48, 18), proud=(.04, -.05, 1.26, 2, 42), shine=(.10, -.05, 1.10, -66, 10), nose=(-.02, -.08, 1.06, -66, 10))
SHADE = [(.070, 0), (.078, -.022), (.096, -.075), (.130, -.140), (.178, -.198), (.196, -.226)]


def skin(a, k, out=0.0):
    """A point of the shade: a is the angle round it, k from 0 at the top to 1 at the rim. Eight soft panels, and a wavy rim."""
    h = np.linspace(0, 1, len(SHADE))
    fold = .5 + .5 * np.cos(8 * a)
    r = np.interp(k, h, [p[0] for p in SHADE]) * (1 + .055 * fold) + out
    return np.stack(np.broadcast_arrays(r * np.cos(a), r * np.sin(a), np.interp(k, h, [p[1] for p in SHADE]) + .016 * (1 - fold) * k ** 4), -1)


def shell(colour, out, lit, rows=16):
    """The shade as an open skin with a light of its own; `lit` is a new material that the lamp can turn up."""
    a, k = np.meshgrid(np.linspace(0, 2 * math.pi, 128, endpoint=False), np.linspace(0, 1, rows))
    v = skin(a, k, out).reshape(-1, 3)
    me = bpy.data.meshes.new("shade")
    me.from_pydata(v.tolist(), [], [(i * 128 + j, i * 128 + (j + 1) % 128, (i + 1) * 128 + (j + 1) % 128, (i + 1) * 128 + j) for i in range(rows - 1) for j in range(128)])
    o = add(me, colour, "fabric", name="shade")
    o.data.materials[0] = lit
    return o


def lit_paint(name, colour, glow):
    m = paint(colour, "fabric").copy(); m.name = name
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (*lin(glow), 1)
    return m, b.inputs["Emission Strength"]


def ghost(name, colour, build):
    """A material that only adds light to the picture: for the beam and the halo. build(nodes, links) returns how strong it is where."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    clear, glow, both, out, power = (n.new("ShaderNode" + k) for k in ("BsdfTransparent", "Emission", "AddShader", "OutputMaterial", "Math"))
    power.operation = "MULTIPLY"; power.inputs[1].default_value = 0
    glow.inputs[0].default_value = (*lin(colour), 1)
    l.new(build(n, l), power.inputs[0]); l.new(power.outputs[0], glow.inputs[1])
    l.new(clear.outputs[0], both.inputs[0]); l.new(glow.outputs[0], both.inputs[1]); l.new(both.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m, power.inputs[1]


def unseen(o):
    """Only the camera sees it: no shadow, no light on other things."""
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return o


def spring(dt, w):
    """A neck of brass: it swings past, comes back, and settles."""
    return 0.0 if dt <= 0 else 1 - math.exp(-.52 * w * dt) * (math.cos(w * dt) + .52 * math.sin(w * dt))


class Lamp:
    """A crooked old lamp of brass with a fringed shade. It has no face: the shade is its head, and its open side is where it looks."""
    TUFTS, LEN = 26, .046

    def __init__(self):
        brass = "#D9A23C"
        self.foot = holder("foot", [lathe((0, 0, 0), [(.128, .012), (.135, .022), (.126, .036), (.080, .052), (.040, .072), (.026, .100), (.030, .112), (.018, .124)], brass, "brass"), *[ball((.128 * math.cos(a), .128 * math.sin(a), .016), (.036, .036, .020), brass, "brass") for a in np.radians((-145, -35, 90))],
                                    tube([(0, 0, .10), (-.004, 0, .19), (.034, 0, .275), (.016, 0, .37), (.030, 0, .47)], .0185, brass, "brass"), tube([(.014, 0, .225), (.032, 0, .275), (.026, 0, .325)], .028, "#F3EAD6", "linen"), *[box((.030, -.029, z), (.040, .006, .010), "#D9D0BC", r=.002, rot=(0, -20, 0)) for z in (.255, .285)],
                                    ball((.030, 0, .475), .030, brass, "brass")])
        self.neck = tube([(0, 0, i * .01) for i in range(56)], .0185, brass, "brass", smooth=False)
        self.neck.data.splines[0].points.foreach_set("radius", np.where(np.arange(56) % 2, .80, 1.0))           # rings, as in any bendy neck
        self.cloth, self.cloth_glow = lit_paint("lamp_cloth", "#D5604E", "#FF7A3C")
        self.lining, self.lining_glow = lit_paint("lamp_lining", "#FFE9C4", "#FFB54E")
        self.glass, self.glass_glow = lit_paint("lamp_glass", "#FFF3D6", "#FFE0A0")
        trim, up = "#FFE2A6", []
        rim = lambda k, out: skin(np.linspace(0, 2 * math.pi, 128, endpoint=False), np.full(128, k), out)  # noqa: E731
        outer, inner = shell("#D5604E", 0, self.cloth), shell("#FFE9C4", -.006, self.lining)
        for j in range(8):                                                 # a seam on every fold
            up.append(tube(skin(np.full(14, j * math.pi / 4), np.linspace(.02, .98, 14), .003), .0042, trim, "fabric", smooth=False))
        bulb = ball((0, 0, -.172), (.043, .043, .052), "#FFF3D6"); bulb.data.materials[0] = self.glass
        patch = sheet(lambda u, v: np.moveaxis(skin(-1.95 + u * .50, .56 + v * .30, .0065), -1, 0), 9, 7, "#F2B632", "linen", thick=.003)
        stitch = [tube(skin(np.array((-1.97 + i * .134, -1.97 + i * .134)), np.array((s, s + .07)), .011), .0035, "#6B3A22", smooth=False) for i in range(5) for s in (.52, .83)]
        for o in (outer, inner, bulb, patch):
            o.visible_shadow = False                                       # the cloth lets the light through
        self.head = holder("lamphead", [outer, inner, bulb, patch, *stitch, *up, tube(rim(1, .002), .0085, trim, "fabric", closed=True), tube(rim(0, .002), .008, trim, "fabric", closed=True), cyl((0, 0, -.004), .050, .020, brass, "brass"), ball((0, 0, .008), (.034, .034, .022), brass, "brass"), cyl((0, 0, -.10), .020, .07, brass, "brass")])
        self.fringe = self._fringe(trim)
        self.cord, self.drop = bits.Cable(.0045, brass, 12), holder("drop", [ball((0, 0, 0), (.015, .015, .021), "#8A3B2A", "shiny"), cyl((0, 0, .020), .009, .010, brass, "brass")])
        self.glow = stage.light((0, 0, 0), 0, "#FFC070", .09)
        li = bpy.data.lights.new("beam", "SPOT"); li.spot_size, li.spot_blend, li.shadow_soft_size, li.color, li.energy = math.radians(62), .45, .05, lin("#FFE3A8"), 0
        self.spot = bpy.data.objects.new("beam", li); bpy.context.scene.collection.objects.link(self.spot)

        def along(n, l):                                                   # the beam: strong at the lamp, gone at its end, soft at its edges
            co, xyz, far, edge, soft, k = (n.new("ShaderNode" + q) for q in ("TexCoord", "SeparateXYZ", "MapRange", "LayerWeight", "Math", "Math"))
            edge.inputs[0].default_value = .5
            far.inputs["From Min"].default_value, far.inputs["From Max"].default_value, far.inputs["To Min"].default_value, far.inputs["To Max"].default_value = -1.15, -.20, 0, 1
            soft.operation, k.operation = "SUBTRACT", "MULTIPLY"; soft.inputs[0].default_value = 1
            l.new(co.outputs["Object"], xyz.inputs[0]); l.new(xyz.outputs["Z"], far.inputs["Value"]); l.new(edge.outputs["Facing"], soft.inputs[1]); l.new(soft.outputs[0], k.inputs[0]); l.new(far.outputs[0], k.inputs[1])
            return k.outputs[0]

        def round_(n, l):                                                  # the halo: a soft disc of light round the shade
            co, size, ramp, sq = (n.new("ShaderNode" + q) for q in ("TexCoord", "VectorMath", "MapRange", "Math"))
            size.operation, sq.operation = "LENGTH", "POWER"; sq.inputs[1].default_value = 2.2
            ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value, ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = .05, .62, 1, 0
            l.new(co.outputs["Object"], size.inputs[0]); l.new(size.outputs["Value"], ramp.inputs["Value"]); l.new(ramp.outputs[0], sq.inputs[0])
            return sq.outputs[0]
        self.cone = self._ghost("cone", [(.185, -.20), (.50, -1.15)], *ghost("lamp_beam", "#FFC27A", along))
        self.halo = self._ghost("halo", [(.001, 0), (.62, 0)], *ghost("lamp_halo", "#FFB45A", round_))
        self.cone[0].parent = self.head

    def _ghost(self, name, p, m, power):
        n = 72
        v = [(r * math.cos(a), r * math.sin(a), z) for r, z in p for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)])
        o = add(me, "#FFFFFF", name=name); o.data.materials[0] = m
        return unseen(o), power

    def _fringe(self, colour):
        """Short threads with a small ball at each end, one of them lost long ago. Their points are moved in every picture."""
        a = np.linspace(0, 2 * math.pi, self.TUFTS, endpoint=False) + .1
        self.at = a[np.arange(self.TUFTS) != 17]
        u, w = np.meshgrid(np.linspace(0, 2 * math.pi, 9, endpoint=False), np.linspace(0, math.pi, 7))
        self.pom = np.stack([np.sin(w) * np.cos(u), np.sin(w) * np.sin(u), np.cos(w)], -1).reshape(-1, 3) * .0145
        ring = np.stack([np.cos(np.linspace(0, 2 * math.pi, 6, endpoint=False)), np.sin(np.linspace(0, 2 * math.pi, 6, endpoint=False))], -1) * .0055
        self.ring, faces, one = ring, [], len(self.pom) + 12
        for i in range(len(self.at)):
            b = i * one
            faces += [(b + r * 9 + j, b + r * 9 + (j + 1) % 9, b + (r + 1) * 9 + (j + 1) % 9, b + (r + 1) * 9 + j) for r in range(6) for j in range(9)]
            c = b + len(self.pom)
            faces += [(c + j, c + (j + 1) % 6, c + 6 + (j + 1) % 6, c + 6 + j) for j in range(6)]
        me = bpy.data.meshes.new("fringe"); me.from_pydata(np.zeros((one * len(self.at), 3)).tolist(), [], faces)
        return add(me, colour, "fabric", name="fringe")

    # -------------------------------------------- acting
    def get(self, k, t):
        v = None
        for t0, b in LAMP:
            if t < t0 - 1e-6:
                break
            if k in b or k == "pose" and "pose" in b:
                to = np.array(POSES[b["pose"]] if k == "pose" else (b[k],), float)
                snap = v is None or any(abs(t0 - c) < .02 for c in self.cuts)
                s = 1.0 if snap else spring(t - t0, (9.5 if k == "pose" else 13.0) * b.get("speed", 1))
                v = to if v is None else v * (1 - s) + to * s
        return np.zeros(1) if v is None else v

    def pose(self, t, target):
        """Where the joint on top of the shade is, and how the head is turned."""
        x, y, z, a, f = self.get("pose", t)
        nod = sum(d * math.sin(math.pi * min(1, (t - q) / .34)) for q, d in NODS if q < t < q + .34)
        x += .010 * math.sin(t * 1.7); z += .010 * math.sin(t * 2.3) - .085 * nod
        a += 3.0 * math.sin(t * 1.9 + 1); f += 2.5 * math.sin(t * 2.6) + 26 * nod
        R = Matrix.Rotation(math.radians(-a), 3, "Y") @ Matrix.Rotation(math.radians(-f), 3, "X")
        H = Vector((STAND[0] + x, STAND[1] + y, z))
        beam = float(self.get("beam", t)[0])
        if beam > .01:                              # the open side turns to a point, and stays on it
            d = (target - H).normalized()
            aim = d.to_track_quat("-Z", "Y").to_matrix()
            R = R.to_quaternion().slerp(aim.to_quaternion(), min(1, max(0, beam))).to_matrix()
        return H, R, beam

    def lay(self, t, cam, cuts, target, lift=0.0, lean=0.0):
        self.cuts = cuts
        cut = max(c for c in cuts if c <= t + 1e-6)
        H, R, beam = self.pose(t, target)
        H2, R2, _ = self.pose(max(cut, t - .09), target)
        bits.put(self.foot, (STAND[0], STAND[1], lift), (0, lean, -8))
        H = H + Vector((0, 0, lift))
        m = Matrix.Translation(H) @ R.to_4x4()
        self.head.rotation_mode = "QUATERNION"
        self.head.location, self.head.rotation_quaternion = H, R.to_quaternion()
        d = R @ Vector((0, 0, -1))
        # the neck goes up out of the stem and comes down into the shade
        p0 = Vector((STAND[0] + .030 + .47 * math.sin(math.radians(lean)), STAND[1], .48 + lift))
        up = max(.16, min(.42, (H.z - p0.z) * .8))
        p = np.array([p0, p0 + Vector((.02, .01, up)), H - d * (.24 + .10 * abs(d.x)) + Vector((0, .02, 0)), H + d * .004])
        u = np.linspace(0, 1, 56)[:, None]
        q = (1 - u) ** 3 * p[0] + 3 * u * (1 - u) ** 2 * p[1] + 3 * u ** 2 * (1 - u) * p[2] + u ** 3 * p[3]
        self.neck.data.splines[0].points.foreach_set("co", np.c_[q, np.ones(56)].ravel()); self.neck.data.update_tag()
        # the fringe hangs, and is late
        M = np.array(R); rim = skin(self.at, np.ones(len(self.at)), .002) @ M.T + np.array(H)
        was = skin(self.at, np.ones(len(self.at)), .002) @ np.array(R2).T + np.array(H2 + Vector((0, 0, lift)))
        late = np.clip((was - rim) * 5.5, -1.3, 1.3)
        flow = .48 * np.array(d) + np.array((0, 0, -.62)) + late + .10 * np.stack([np.sin(t * 3 + self.at * 2), np.cos(t * 2.3 + self.at), 0 * self.at], -1)
        flow /= np.linalg.norm(flow, axis=1, keepdims=True)
        side = np.cross(flow, (.3, 1, .2)); side /= np.linalg.norm(side, axis=1, keepdims=True); third = np.cross(flow, side)
        end = rim + flow * self.LEN
        r0 = rim[:, None] + side[:, None] * self.ring[None, :, :1] + third[:, None] * self.ring[None, :, 1:]
        v = np.concatenate([end[:, None] + self.pom[None], r0, r0 + (flow * self.LEN)[:, None]], 1)
        self.fringe.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); self.fringe.data.update()
        # the cord
        c0 = m @ Vector((.075, -.085, -.19)); sway = (m @ Vector((0, 0, -.2))) - (Matrix.Translation(H2 + Vector((0, 0, lift))) @ R2.to_4x4() @ Vector((0, 0, -.2)))
        c1 = c0 + Vector((-sway.x * .9 + .010 * math.sin(t * 3.1), -sway.y * .6, -.150 + min(.06, abs(sway.x) * .5)))
        self.cord.lay([tuple(c0), tuple(c0.lerp(c1, .5) + Vector((sway.x * -.2, 0, -.004))), tuple(c1)])
        bits.put(self.drop, c1, (0, 60 * sway.x, 0))
        # the light
        wink = max([0.0] + [1 - abs(t - w) / .055 for w in WINKS if abs(t - w) < .055])
        g = float(self.get("glow", t)[0]) * (1 - .85 * wink) * (1 + .03 * math.sin(t * 31) * math.sin(t * 7))
        g = max(g, .02); beam = max(0, beam) * (1 - .8 * wink)
        self.cloth_glow.default_value, self.lining_glow.default_value, self.glass_glow.default_value = .10 + .62 * g, .10 + .36 * g, .6 + 6 * g
        self.glow.location, self.glow.data.energy = m @ Vector((0, 0, -.17)), 7.5 * g
        self.spot.location, self.spot.rotation_mode, self.spot.rotation_quaternion = m @ Vector((0, 0, -.19)), "QUATERNION", R.to_quaternion()
        self.spot.data.energy = 7 * g * (1 - min(1, beam)) + 62 * beam
        self.cone[1].default_value = .44 * beam + .05 * max(0, g - .9)
        self.cone[0].hide_render = self.cone[1].default_value < .01
        self.halo[0].rotation_mode = "XYZ"; self.halo[0].rotation_euler = cam.rotation_euler
        mid = m @ Vector((0, 0, -.13))
        self.halo[0].location = mid + (mid - cam.location).normalized() * .16
        self.halo[1].default_value = .25 * max(0, g - .30) ** 1.1
        return m


# ------------------------------------------------------------------ props

def frame():
    """A gilded picture frame, without a picture."""
    gold, deep, w, h, b = "#FFC640", "#B97F1E", .50, .58, .062
    bars = [box((0, 0, s * (h + b) / 2), (w + 2 * b, .050, b), gold, "shiny", r=.016) for s in (-1, 1)] + [box((s * (w + b) / 2, 0, 0), (b, .050, h + 2 * b), gold, "shiny", r=.016) for s in (-1, 1)]
    inner = [box((0, -.020, s * (h + .012) / 2), (w, .030, .014), deep, "shiny", r=.004) for s in (-1, 1)] + [box((s * (w + .012) / 2, -.020, 0), (.014, .030, h), deep, "shiny", r=.004) for s in (-1, 1)]
    knobs = [ball((sx * (w + b) / 2, -.022, sz * (h + b) / 2), (.052, .030, .052), gold, "shiny") for sx in (-1, 1) for sz in (-1, 1)] + [ball((0, -.022, s * (h + b) / 2), (.070, .026, .040), gold, "shiny") for s in (-1, 1)]
    return holder("frame", bars + inner + knobs)


def payment():
    """Otto's money: gold foil with his own portrait in front, cardboard and tape behind."""
    gold, pale, dark, card, tape = "#FFC02A", "#FFDF73", "#B8730F", "#B88655", "#F4ECD4"
    r = COIN
    parts = [cyl((0, -.010, 0), r, .020, gold, "shiny", rot=(90, 0, 0), bevel=.006), cyl((0, -.021, 0), r * .84, .006, pale, "shiny", rot=(90, 0, 0), bevel=.002), cyl((0, .010, 0), r * .985, .022, card, "matt", rot=(90, 0, 0), bevel=.002)]
    parts += [ball((0, -.026, .040), (.070, .016, .082), dark, "shiny")] + [tube([(x * .30, -.025, -.018), (x * .8, -.027, -.066), (x, -.027, -.100), (x * 1.16, -.027, -.090)], .0135, dark, "shiny", taper=(1.2, 1, .6)) for x in (-.110, -.052, .052, .110)]
    parts += [ball((s * .028, -.041, .030), (.020, .006, .020), "#FFFFFF", "shiny") for s in (-1, 1)] + [ball((s * .028 + .005, -.047, .030), (.009, .004, .010), "#1B1B22", "shiny") for s in (-1, 1)]
    parts += [box((0, .024, 0), (r * 1.55, .004, .052), tape, "matt", r=.001, rot=(0, q, 0)) for q in (42, -48)]
    parts += [plate([(-.026, 0), (0, -.044), (.026, 0)], .003, gold, "shiny", (r * .965 * math.cos(a), .0235, r * .965 * math.sin(a)), (0, 90 - math.degrees(a), 0), r=.001) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    return holder("payment", parts)


def heart():
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    return holder("heart", [plate([(.0058 * 16 * math.sin(q) ** 3 * .80, .0058 * .80 * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))) for q in a], .014, "#FF3B5C", "soft", r=.0015)])


def sparkle():
    p = [(.075 if i % 2 == 0 else .018) * np.array((math.sin(i * math.pi / 4), math.cos(i * math.pi / 4))) for i in range(8)]
    return holder("sparkle", [plate([tuple(q) for q in p], .004, "#FFF6CF", "glow", r=.001)])


def dust():
    """Soft puffs of dust that fade: the puffs, and how thick they are."""
    def soft(n, l):
        edge, less, k = n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
        edge.inputs[0].default_value, less.operation, k.operation = .5, "SUBTRACT", "POWER"
        less.inputs[0].default_value, k.inputs[1].default_value = 1, 1.8
        l.new(edge.outputs["Facing"], less.inputs[1]); l.new(less.outputs[0], k.inputs[0])
        return k.outputs[0]
    m, power = ghost("dust", "#CDBFA6", soft)
    puffs = [unseen(ball((0, 0, 0), .055, "#FFFFFF")) for _ in range(12)]
    for o in puffs:
        o.data.materials[0] = m
    return puffs, power


def things():
    def home():
        for o in bpy.data.collections["home"].objects:                     # there is only one lamp in this room
            if abs(o.location.x + 1.42) < .01 and o.location.y > .9:
                o["off"] = o.hide_render = True
        return dict(lamp=Lamp(), frame=frame(), payment=payment(), hearts=[heart() for _ in range(3)], dust=dust(), piggy=stage.piggy(), coin=stage.coin(), sparkle=sparkle())
    return {"home": home}


def act(t, c, show):
    th, G = show.th, type("G", (), CUT)
    pip, otto, miso = show.x["pip"], show.x["otto"], show.x["miso"]
    at = lambda who, p: who.arm.matrix_basis @ Vector(p)  # noqa: E731
    bump = lambda a, n: math.sin(math.pi * min(1, max(0, (t - a) / n)))  # noqa: E731
    # the room gets darker when the lamp shines
    dim = .22 * min(1, max(0, (t - G.KEEP) / 2)) if t < G.SNEAK else .42 + .28 * min(1, max(0, (t - G.SWING) / .18)) - .16 * min(1, max(0, (t - G.PULL) / .6))
    LIGHT["ep12"]["home"] = [(p * (1 - dim), q) for p, q in ROOM["home"]]
    LIGHT["ep12"]["sky"]["home"] = (ROOM["sky"][0], ROOM["sky"][1] * (1 - .8 * dim))

    # ---- the lamp
    late = show.a["otto"].get("at", t - .28) - show.a["otto"].get("at", t)        # when he ducks away, the light needs a moment to find him
    face = bits.on(otto, "head", (0, -.24, .70)) + Vector((late[0], late[1], 0))
    lift = .09 * bump(G.ROLL + .16, .34) + .05 * bump(G.NO + .02, .25) * (t < G.WHY)
    th["lamp"].lay(t, show.cam, show.cuts, face, lift, 1.2 * math.sin(t * 1.3))

    # ---- love: the frame and the hearts
    if t < G.WHO:
        hand = at(otto, otto.tip["arm1"][-1])
        bits.put(th["frame"], (-.665, -.50, .905 + .012 * math.sin(t * 3)), (0, -3 + 2.5 * math.sin(t * 2.2) + 5 * bump(G.WHO - 1.9, .4), 0))
        otto.tip["arm1"] = otto.reach("arm1", np.array([(.12, -.05, .44), (.30, -.18, .34), (.42, -.34, .42), (.46, -.46, .58), (.475, -.50, .72)]) + np.array([0, 0, .2, .6, 1])[:, None] * (0, 0, .012 * math.sin(t * 3)), under=((0, 0, -1), (0, -1, 0)))
        for i, h in enumerate(th["hearts"]):
            q = (t + .30 - i * .52) % 1.56 / 1.56 if t > i * .52 - .30 else -1
            if q < 0:
                bits.away(h); continue
            bits.put(h, (-1.34 + (0, .22, .09)[i] - .04 * math.sin(7 * q + i) + .16 * q, -.20, 1.28 + .60 * q), (0, 14 * math.sin(6 * q + i), 0), max(.02, (1.35 - .2 * i) * min(1, q * 7) * min(1, (1 - q) * 5)))
    else:
        bits.away(th["frame"], *th["hearts"])
    # ---- old: it has not been dusted for years
    q, top = (t - G.OLD) / .95, th["lamp"].head.location
    th["dust"][1].default_value = .55 * max(0, 1 - max(0, q)) ** .8
    for i, o in enumerate(th["dust"][0]):
        if 0 < q < 1:
            a, far = i * 2.4 + .5 * math.sin(i * 5), (.03 + .24 * i / 11) * q ** .4
            bits.put(o, (top.x + math.cos(a) * (.06 + far), top.y - .16, top.z - .05 + math.sin(a) * (.03 + .7 * far) + .10 * q), (0, 0, 0), .9 + 1.1 * q ** .5 + .35 * math.sin(i * 7))
        else:
            bits.away(o)

    # ---- the payment
    pay = th["payment"]
    held = at(otto, otto.tip["arm6"][-1]) + Vector((-.10, -.045, COIN * .90))
    start, stop = -1.45, .42                                               # how far it rolls
    paw = Vector((1.165, .14, .70))                                        # on Miso's paw
    if t < G.PAY or t >= G.KEEP:
        bits.away(pay)
    elif t < G.SLIP:
        shiver = (G.NO < t < G.WHY) * 5 * math.sin(t * 38)
        k = pop(t, G.PAY - .12, .30)
        bits.put(pay, held, (0, 4 * math.sin(t * 2.6) + shiver, 6 * math.sin(t * 2)), max(.05, k))
    elif t < G.ROLL:                                                       # it slips out of his hand and lands on its edge
        q = (t - G.SLIP) / .28
        x = -2.02 + .55 * q
        z = COIN + max(0, .72 * (1 - q * q)) + (.06 * bump(G.SLIP + .28, .16))
        bits.put(pay, (x, -.74, z), (0, 160 * q, 0))
    elif t < G.CATCH:
        q = min(1, (t - G.ROLL) / (G.HOP - G.ROLL))
        x = start + (stop - start) * q
        p = Vector((x, -.74, COIN + .022))
        if t > G.HOP:
            k = (t - G.HOP) / (G.CATCH - G.HOP)
            p = p.lerp(paw + Vector((0, 0, COIN)), k) + Vector((.20 * math.sin(math.pi * k), 0, .30 * math.sin(math.pi * k)))
        bits.put(pay, p, (5 * math.sin(t * 9), math.degrees((x - start) / COIN) + 184.3, 0))
    else:                                                                  # Miso gives it a turn: gold in front, cardboard behind
        k = min(1, max(0, (t - G.SPIN) / (G.TURN - G.SPIN))); k = 1 - (1 - k) ** 1.8
        bits.put(pay, paw + Vector((0, 0, COIN + .006 + .07 * bump(G.SPIN, .40))), (0, 3 * math.sin(t * 2.2) + 9 * math.exp(-4 * (t - G.CATCH)) * math.sin(t * 11), 540 * k + 8 * math.sin((t - G.TURN) * 9) * math.exp(-3 * max(0, t - G.TURN)) * (t > G.TURN)))
    if G.HOP < t < G.KEEP:
        k = pop(t, G.HOP + .05, .24)
        rest = np.array([(.090, -.115, .42), (.086, -.150, .27), (.082, -.185, .12), (.082, -.235, .035)])
        up = np.array([(.090, -.115, .42), (.22, -.19, .36), (.37, -.25, .38), (.505, -.27, .475)])
        miso.reach("leg.L", rest * (1 - k) + up * k, under=((0, 1, 0), (0, 1 - k, k + .01)))

    # ---- real money: Pip's own
    if G.REAL <= t < G.KEEP:
        k = pop(t, G.COIN, .30)
        hold(th["piggy"], pip, (.01, -.45, .225 + .012 * abs(math.sin(t * 6))), (2, 5 * math.sin(t * 3), -14))
        th["piggy"].scale = (1.3,) * 3
        p = at(pip, (.01, -.45, .225)) + Vector((0, -.01, .290 + .075 * k))
        bits.put(th["coin"], p, (0, 0, -10 + 20 * math.sin(t * 5) * k), 2.0)
        q = bump(G.COIN + .05, .9)
        bits.put(th["sparkle"], p + Vector((.085, -.05, .080)), (0, 60 * (t - G.COIN), 0), max(.02, 1.0 * q))
    else:
        bits.away(th["piggy"], th["coin"], th["sparkle"])

    # ---- blinded: an arm over the eyes, then the beret
    beret = next(o for o in otto.arm.children if o.name.startswith("beret"))
    fly = sum(.10 * math.sin(math.pi * min(1, (t - h - .06) / .34)) for h in show.a["otto"].hops if h + .06 < t < h + .40)
    down = pop(t, G.PULL + .12, .30) if t > G.PULL else 0.0
    hood(otto, down)
    beret.location = (.0, .095 + .02 * down, 1.085 + fly * (1 - down) + .055 * down)
    beret.rotation_euler = (math.radians(-10 * fly / .1), math.radians(4 * fly / .1 - 9 * down), 0)
    beret.scale = (1 - .24 * down, 1 - .24 * down, 1)
    if G.SWING + .05 < t < G.PULL + .3:                                     # the light is in his eyes
        q = min(1, (t - G.SWING - .05) / .12)
        otto.face(squint=26 * q)
    else:
        otto.face(squint=0)
    k, pull = pop(t, G.SWING + .22, .26) * (t < G.PULL + .62), pop(t, G.PULL - .10, .2)
    if k > 0:
        rim = 1.02 - .34 * down
        for arm, way, s in (("arm1", "front", 1), ("arm6", "side", -1)):
            over = np.array([(.12, -.05, .44), (.35, -.15, .46), (.42, -.27, .63), (.29, -.35, .785), (.04, -.365, .812), (-.15, -.335, .80)])
            tug = np.array([(.12, -.05, .44), (.36, -.14, .44), (.46, -.24, .60), (.42, -.28, rim - .02), (.30, -.27, rim + .02), (.20, -.30, rim)])
            now, a = np.array(show.a["otto"].get(way, t)), resample(over, 23)
            if s < 0:
                a, tug = now, tug * (-1, 1, 1)
            a = a * (1 - pull) + resample(tug, 23) * pull
            otto.tip[arm] = otto.reach(arm, now * (1 - k) + a * k, under=((0, 0, -1), (0, 1, .2)))

