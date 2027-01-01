"""Season 1, episode 5, "The Biggest Prize in the Smallest Box": Otto builds an award show on Pip's porch. The prize is smaller than a thumb.

How the trick comes out: Pip asks an innocent question. If the million is real, the fee can come out of it. Nobody stops time and nobody
explains: the show simply goes out, piece by piece. Run it with show.py.
"""

import math

import bits
import bpy
import numpy as np
import rig
import trio
import wardrobe
from fox_model import lin, material
from kit import sheet, text
from locations import DOOR
from mathutils import Vector
from stage import ball, box, cyl, hold, holder, lathe, light, mic, plate, pop, tube

PAUSES = {"a1": .45, "a2": .35, "b1": .55, "c1": .42, "d1": 1.30, "e1": .50, "e2": .22, "f1": 1.20, "g1": .75, "h1": 1.45, "h2": .50, "i1": 1.55, "j1": 1.75}
OTTO, PIP, MISO = (.68, -.12, -12), (-.58, -.06, 14), (.06, .55, .372, 0)
SIGN, SIZE = (.72, .88, 1.745), .32                                        # the million, on the wall above Otto
ROLL = (-.07, .04, 1.66, .60)                                              # the bill: middle, depth, top, width
SHELF = (.485, .445, .372)                                                 # where the fallen "1" comes to rest, next to Miso
GOLD, CONFETTI = "#FFC02E", ("#FFC02E", "#FF4F9A", "#35E0D0", "#FFFFFF", "#7BE05A")
CUT = {}


def script(S, E):
    c = CUT
    c.update(BANG=S("a1", -.10), TINY=S("a2", -.18), ME=S("b1", -.34), FEE=S("c1", -.24), DROP=E("c1", .10), IDEA=S("e1", -.24), MINE=S("e2", -.12), OFF=E("e2", .42), CAUGHT=S("f1", -.30), NONE=S("g1", -.42), FALL=E("g1", .16),
             FREE=S("h1", -.34), ENTER=S("h2", -.26), PUSH=E("h2", .02), GIVE=S("i1", -.26), TOSS=S("i1", .42), OPEN=E("i1", .42), LID=E("i1", 1.00), ONE=S("j1") + .60 * (E("j1") - S("j1")))
    G, END = type("G", (), c), E("j1", 2.3)
    return dict(
        end=END, wear="host", light="night", cast={"door": ("pip", "otto", "miso")},
        shots=[
            (0, ("door", (.72, -3.00, .92), (.72, -2.62, .94), (.72, 0, .98), (.72, 0, 1.00), 44, 2.8)),             # far too much show
            (G.TINY, ("door", (.70, -2.10, 1.78), (.70, -1.86, 1.72), (.68, -.1, .78), (.68, -.1, .80), 46, 3.2)),         # for this
            (G.ME, ("door", (-.46, -2.80, .92), (-.46, -2.55, .94), (-.49, 0, .88), (-.49, 0, .90), 50, 2.8)),         # and the winner gets a crown
            (G.FEE, ("door", (.75, -2.60, .68), (.77, -2.32, .72), (.69, 0, .88), (.70, 0, .86), 50, 2.4)),          # only this small
            (G.DROP, ("door", (-.34, -2.80, .80), (-.36, -3.60, .96), (-.40, 0, .84), (-.37, 0, .92), 42, 4.5)),       # bigger than Pip
            (G.IDEA, ("door", (-.49, -3.30, .78), (-.47, -3.18, .80), (-.46, 0, .90), (-.43, 0, .91), 50, 2.6)),
            (G.MINE, ("door", (.86, -3.00, .84), (.84, -2.76, .86), (.66, 0, 1.02), (.67, 0, 1.03), 44, 3.0)),        # the grin dies, then the lights
            (G.CAUGHT, ("door", (.52, -2.10, .96), (.56, -1.84, .94), (.65, 0, .71), (.65, 0, .69), 50, 2.2)),
            (G.NONE, ("door", (.20, -3.95, .92), (.22, -3.75, .94), (.25, 0, .98), (.26, 0, .98), 42, 5.0)),          # no million: the 1 comes off
            (G.FREE, ("door", (.15, -1.50, 1.00), (.14, -1.28, 1.00), (.15, .4, .94), (.14, .4, .95), 50, 2.2)),
            (G.ENTER, ("door", (-.04, -3.12, .96), (-.01, -3.00, .96), (-.06, 0, .98), (-.03, 0, .98), 46, 3.6)),      # and the cat does what cats do
            (G.GIVE, ("door", (.15, -3.78, .84), (.15, -3.62, .86), (.14, 0, .88), (.15, 0, .89), 42, 4.0)),
            (G.OPEN, ("door", (.86, -2.55, 1.06), (.87, -2.30, 1.04), (.84, 0, .86), (.85, 0, .86), 50, 2.6)),         # the million
            (G.ONE, ("door", (.80, -2.66, .92), (.78, -3.14, .90), (.78, 0, .92), (.76, 0, 1.02), 44, 3.2)),          # and the whole show around it
        ],
        otto=[
            (0, dict(mood="greedy", to="us", front="floor", side="mic", back=0, phone=0, at=OTTO, nod=-3, tilt=-3)), (G.BANG, dict(mood="sweet", hop=True, nod=-7, tilt=4)), (E("a1"), dict(tilt=-5, nod=2)),
            (G.TINY, dict(mood="sweet", to=(3, 3, 20), nod=-14, tilt=6)), (S("a2", .15), dict(mood="greedy", tilt=-6)), (S("a2", .95), dict(mood="sweet", hop=True, nod=-19, tilt=5)), (E("a2"), dict(mood="greedy", nod=-14, tilt=-3)),
            (G.ME, dict(mood="sweet", to="left", side="floor", tilt=5)),
            (G.FEE, dict(mood="sweet", to=(-8, -6, 0), nod=4, tilt=-5, lean=5)), (S("c1", .55), dict(mood="sneaky", to=(12, 14, 2), tilt=8, nod=6)), (S("c1", 1.25), dict(mood="sweet", to=(-10, -8, 0), tilt=-4, nod=2)), (E("c1", -.30), dict(mood="greedy", to=(-14, -14, 12), nod=-7, lean=0, hop=True)),
            (G.DROP, dict(mood="sweet", to="left", tilt=5)),
            (G.MINE, dict(mood="proud", to=(-16, -14, 0), tilt=-4, nod=2)), (S("e2", .55), dict(mood="smug", to=(0, 0, 0), tilt=3)), (E("e2", -.05), dict(mood="think", to=(-4, -2, 16), nod=-6, tilt=-5)), (G.OFF + .05, dict(mood="shock", to="us", nod=-3, tilt=0, hop=True)),
            (G.CAUGHT, dict(mood="panic", to=(0, 0, 0), nod=3, tilt=4, small=.35, shake=.5)), (S("f1", .45), dict(to=(-12, -20, 0), tilt=-6)), (S("f1", .95), dict(mood="sad", to=(12, 20, 0), tilt=6, shake=.5)), (S("f1", 1.40), dict(mood="panic", to=(0, 0, 4), nod=-4, tilt=-3)), (E("f1", .10), dict(mood="plead", to=(-14, -14, 0), nod=6, tilt=5)),
            (G.NONE, dict(mood="panic", to=(-18, -18, 0), nod=2, tilt=4, small=.45)), (S("g1", .9), dict(to=(-12, -20, 14), mood="shock", nod=-7, tilt=-3)), (G.FALL + .34, dict(mood="shock", to=(-4, -4, 10), nod=13, tilt=5, shake=.3, small=1, speed=1.5)), (G.FALL + .62, dict(mood="sad", to=(-18, -18, -6), nod=6, tilt=-3, small=.6)),
            (G.FREE, dict(mood="sulk", to="left", nod=6, at=(1.10, -.12, -12))),
            (G.GIVE, dict(mood="sulk", at=(.58, -.12, -14), to="left", nod=5, tilt=-3, small=.3)), (G.TOSS + .05, dict(mood="shock", nod=-5, to=(-16, -16, 8))), (G.TOSS + .48, dict(mood="think", small=0, nod=4, tilt=6, hop=True)), (E("i1", .05), dict(mood="greedy", to=(-18, -18, -12), nod=7, tilt=-4)),
            (G.OPEN, dict(mood="greedy", at=OTTO, to=(20, 16, -14), nod=6, tilt=5)), (G.LID + .10, dict(mood="shock", nod=-2, tilt=-3, hop=True)), (S("j1", -.35), dict(mood="calm", to=(18, 16, -14), nod=8, tilt=6)), (S("j1", .05), dict(mood="bossy", nod=5, tilt=3)),
            (G.ONE, dict(mood="shock", to=(14, 14, 14), nod=-5, tilt=3)), (G.ONE + .75, dict(mood="sad", to=(0, 0, 6), nod=2, tilt=4)), (E("j1", 1.05), dict(mood="sad", to="us", nod=6, tilt=-5, small=.6, speed=.7)),
        ],
        pip=[
            (0, dict(at=PIP, R="down", L="down", phone=0, mood="unsure", to="right")), (G.ME, dict(mood="shock", to=(14, 8, 12), nod=-3, L="aside")), (G.ME + .30, dict(mood="shock", to="us", nod=5, hop=True)), (S("b1", .12), dict(R="chest", mood="unsure", tilt=-7, nod=0)),
            (S("b1", .70), dict(mood="joy", R="high", tilt=6, hop=True)), (S("b1", 1.35), dict(tilt=-6, hop=True)), (E("b1", .05), dict(mood="happy", R="chest", to=(20, 14, -6), tilt=3, nod=4)),
            (G.DROP, dict(mood="happy", at=(-.72, -.16, 12), to=(18, 12, -10), L="aside", R="down", nod=5, tilt=3)), (G.DROP + .42, dict(mood="shock", to=(22, 16, 2), nod=-4, hop=True)), (G.DROP + .80, dict(mood="unsure", to=(20, 14, -14), nod=7, tilt=-4)),
            (S("d1", -.15), dict(mood="shock", to=(20, 14, 16), nod=-9, tilt=4)), (S("d1", .65), dict(mood="unsure", to=(18, 14, -14), nod=6, tilt=-5)), (S("d1", 1.25), dict(mood="worried", to=(8, 6, 6), nod=-3, R="high", tilt=5, hop=True)), (E("d1", -.30), dict(hop=True, tilt=-3)), (E("d1", .10), dict(R="beak", mood="doubt", to=(18, 14, 8), nod=2)),
            (G.IDEA, dict(mood="calm", to=(0, 0, 14), R="beak", L="aside", nod=-3, tilt=5)), (S("e1", -.02), dict(mood="joy", to="us", R="high", hop=True, nod=-5, tilt=-4)), (S("e1", .75), dict(mood="happy", R="chest", L="talk", to=(18, 12, -4), nod=3, tilt=5)), (S("e1", 1.35), dict(to=(4, 4, 0), tilt=-5, nod=0)),
            (G.NONE, dict(mood="calm", at=(-.38, -.06, 14), to=(22, 16, 2), L="aside", R="down", nod=0, tilt=5)), (S("g1", .55), dict(tilt=-5, nod=2)), (S("g1", 1.10), dict(mood="unsure", to=(18, 14, 12), nod=-5, tilt=4)), (G.FALL + .34, dict(mood="shock", to=(18, 14, 0), nod=3, hop=True)),
            (G.FREE, dict(at=(-1.30, -.06, 14), L="down")), (G.ENTER, dict(mood="unsure", at=(-.42, -.06, 16), to=(24, 16, 2), L="low", R="down", tilt=-5)), (S("h2", .85), dict(mood="shock", to="us", nod=-4, tilt=4)), (S("h2", 1.45), dict(mood="calm", R="beak", to=(0, 0, 12), nod=-3, tilt=-5)), (G.PUSH + .30, dict(mood="sly", to=(20, 14, -4), nod=5, R="down")),
            (G.GIVE, dict(mood="happy", at=(-.40, -.08, 18), to=(24, 16, 2), L="talk", R="down", tilt=4, nod=0)), (G.TOSS - .14, dict(nod=18, speed=1.3)), (G.TOSS + .10, dict(nod=-7, mood="joy", speed=1.3, hop=True)), (G.TOSS + .55, dict(nod=3, tilt=-4)),
        ],
        miso=[
            (0, dict(at=MISO, mood="bored", to=(0, 0, -6), nod=6)), (G.ME, dict(mood="bored", to=(-16, -10, 0), nod=3)),
            (G.NONE, dict(mood="dry", to="us", nod=2, tilt=-3)), (S("g1", .9), dict(mood="calm", to=(16, 12, 12), nod=-4)), (G.FALL + .36, dict(mood="wide", to=(20, 14, 2), nod=2)), (G.FALL + .74, dict(to=(22, 16, -12), nod=7)),
            (G.FREE, dict(mood="dry", to=(20, 14, -8), nod=4, tilt=3)), (S("h1", -.04), dict(mood="calm", to="us", nod=0, tilt=-4)), (S("h1", .95), dict(tilt=4, nod=3)), (E("h1", .05), dict(mood="dry", to=(-16, -10, 0), tilt=-2)),
            (G.ENTER, dict(mood="dry", to="pip", tilt=-3)), (S("h2", .60), dict(mood="calm", to="us", tilt=4, nod=3)), (E("h2", -.10), dict(mood="bored", to=(20, 14, -12), nod=6, tilt=0)), (G.PUSH + .50, dict(mood="kind", to="us", nod=0, tilt=4)),
            (G.GIVE, dict(mood="calm", to=(6, 8, -4), nod=3)), (G.TOSS + .05, dict(mood="wide", to=(14, 12, 8), nod=-3)), (G.ONE, dict(mood="dry", to=(18, 14, 0), nod=2)),
        ],
        tips=[(S("h2", -.10), E("h2", .25), "You can't win what you never entered"), (E("j1", .60), END, "Never pay a fee to get a prize")],
        cues=[(.02, "news"), (G.BANG, "pop"), (G.BANG + .05, "big"), (G.TINY, "cut"), (S("a2", .95), "joy"), (G.ME, "cut"), (G.ME + .28, "pop"), (G.FEE, "cut"), (E("c1", -.28), "pop"), (G.DROP + .05, "tap"), (G.DROP + .55, "shock"), (G.IDEA, "cut"), (S("e1", -.03), "joy"), (G.MINE, "cut"),
              (G.OFF, "lock"), (G.OFF + .10, "tap"), (G.CAUGHT, "cut"), (S("f1", 1.38), "boing"), (G.NONE, "cut"), (S("g1", .9), "squeak"), (G.FALL + .32, "boing"), (G.FALL + .78, "lock"), (G.FREE, "cut"), (G.ENTER, "cut"), (G.PUSH + .30, "tap"), (G.PUSH + .78, "lock"), (G.GIVE, "cut"),
              (G.TOSS, "boing"), (G.TOSS + .46, "pop"), (G.OPEN, "cut"), (G.LID, "pop"), (G.ONE, "pop"), (G.ONE + .80, "sad"), (E("j1", .60), "big")],
        moods=[(0, 2), (G.FEE, 0), (G.DROP, 1), (G.IDEA, 2), (G.OFF, 0), (G.FREE, 1), (G.GIVE, 2), (G.OPEN, 1)],
        silent=[(G.OFF, S("g1", -.1)), (G.LID + .15, G.ONE)],
    )


# ------------------------------------------------------------------ what the host wears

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


def host(root, body):
    """A very large glitter bow tie and star-shaped glasses."""
    gold, pink = sequins("sequin_gold", GOLD), sequins("sequin_pink", "#F0338A")
    wardrobe.collar(root, "#FFFFFF", .028)
    low = list(root.children)[-1]                                          # lower than the other costumes: this one shouts, and the open mouth needs the room
    low.location, low.scale, low["bone"] = (0, .004, -.055), (1.06, 1.06, 1), "body"
    tie = trio.empty("bow", (0, body(0, .41) - .055, .405), root)
    tie["bone"] = "body"
    for s in (-1, 1):
        trio.put(coat(plate([(s * .010, .026), (s * .085, .070), (s * .165, .088), (s * .182, .050), (s * .174, 0), (s * .182, -.050), (s * .165, -.088), (s * .085, -.070), (s * .010, -.026)], .028, GOLD, "matt", (0, 0, 0), (0, 0, s * 10), r=.012), gold), tie)
    trio.put(coat(box((0, -.014, 0), (.060, .060, .072), GOLD, "matt", r=.020), pink), tie)
    specs = trio.empty("stars", (0, -.276, .705), root)
    for s in (-1, 1):
        q = [((.152 if i % 2 == 0 else .106) * math.sin(i * math.pi / 5), (.152 if i % 2 == 0 else .106) * math.cos(i * math.pi / 5)) for i in range(10)]
        trio.put(tube([(s * .156 + a, 0, z) for a, z in q], .0115, GOLD, "metal", closed=True), specs)
    trio.put(tube([(-.050, -.004, .030), (0, -.010, .040), (.050, -.004, .030)], .010, GOLD, "metal"), specs)


wardrobe.COSTUME["host"] = host


# ------------------------------------------------------------------ the things of the show

class Confetti:
    """Flat scraps of paper that fly, flutter, and then lie on the porch. Where each one is depends only on the time."""

    def __init__(self, bang, n=340):
        r = self.r = np.random.default_rng(11)
        self.n, rain = n, np.arange(n) < n // 2                            # half of it is in the air already when the picture starts
        side = np.where(r.random(n) < .5, -1, 1)
        self.t0 = np.where(rain, r.uniform(-3.4, 1.4, n), bang + r.uniform(0, .14, n))
        self.p0 = np.c_[np.where(rain, r.uniform(-.6, 1.6, n), OTTO[0] + side * .50), np.where(rain, r.uniform(-.95, .25, n), -.16), np.where(rain, 2.45, 1.46)]
        self.out = np.c_[np.where(rain, r.normal(0, .10, n), -side * .20 + r.normal(0, .72, n)), np.where(rain, 0, r.uniform(-.85, .42, n))]
        self.up, self.v = np.where(rain, 0, r.uniform(.10, .85, n)), r.uniform(.34, .72, n)
        self.spin, self.ph, self.yaw, self.size = r.uniform(4, 9, n), r.uniform(0, 6.28, n), r.uniform(0, 6.28, n), r.uniform(.012, .020, n)
        me = bpy.data.meshes.new("confetti")
        me.from_pydata([(0, 0, 0)] * (n * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(n)])
        for c in CONFETTI:
            me.materials.append(bits.ball((0, 0, -9), .001, c, "soft").data.materials[0])
        for i, p in enumerate(me.polygons):
            p.material_index = i % len(CONFETTI)
        self.o = bpy.data.objects.new("confetti", me)
        bpy.context.scene.collection.objects.link(self.o)

    def lay(self, t):
        dt = np.maximum(t - self.t0, 0)
        k = 1 - np.exp(-3.0 * dt)
        xy = self.p0[:, :2] + self.out * k[:, None]
        z = self.p0[:, 2] + self.up * (1 - np.exp(-5 * dt)) - self.v * dt * (1 - np.exp(-2.5 * dt))
        floor = np.where(xy[:, 1] > -.76, .020, .002) + .004 * np.sin(self.ph)
        air = np.clip((z - floor) / .10, 0, 1)                             # it stops dancing when it lands
        a, b = self.ph + self.spin * np.minimum(dt, 9) * (air > 0), .9 * np.sin(self.ph * 2 + 5 * dt) * air
        nx, nz = np.cos(a) * air, np.sin(a) * air
        u = np.c_[np.cos(self.yaw), np.sin(self.yaw), b] * self.size[:, None]
        w = np.c_[-np.sin(self.yaw) * np.sqrt(1 - nz ** 2), np.cos(self.yaw) * np.sqrt(1 - nz ** 2), nz] * self.size[:, None] * 1.3
        p = np.c_[xy[:, 0] + .05 * nx * np.minimum(dt, 1), xy[:, 1], np.maximum(z, floor)] + np.array((DOOR, 0, 0))
        p[t < self.t0] = (DOOR, 0, -9)
        v = np.stack([p - u - w, p + u - w, p + u + w, p - u + w], 1)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); self.o.data.update()


class Bill:
    """A bill on a roll. lay(length unrolled, 1 held up or 0 dropped): down from the rod, then along the porch towards us."""
    X = np.array((-.5, -.40, .02, .17, .40, .5))

    def __init__(self, long=2.35, n=188):
        from kit import paint
        self.s, self.long = np.linspace(0, long, n), long
        me = bpy.data.meshes.new("bill")
        m = len(self.X)
        me.from_pydata([(0, 0, 0)] * (n * m), [], [(i * m + j, i * m + j + 1, i * m + j + m + 1, i * m + j + m) for i in range(n - 1) for j in range(m - 1)])
        for c in ("#FFFDF4", "#7E88A0", "#E0382F"):
            me.materials.append(paint(c, "matt"))
        for i in range(n - 1):
            s = self.s[i]
            row = s > .46 and (s % .085) < .030                            # one printed line every 8.5 centimeters, and a red price
            for j in range(m - 1):
                me.polygons[i * (m - 1) + j].material_index = (1 if j == 1 else 2 if j == 3 else 0) if row else 0
        self.o = bpy.data.objects.new("bill", me)
        bpy.context.scene.collection.objects.link(self.o)
        self.rod = holder("rod", [cyl((0, 0, 0), .020, ROLL[3] + .10, GOLD, "metal", rot=(0, 90, 0)), *[ball((s * (ROLL[3] / 2 + .06), 0, 0), .034, GOLD, "metal") for s in (-1, 1)]])
        self.small, self.fee = text("small", (0, 0, 0), .105, "#3A4256", depth=.002), text("FEE", (0, 0, 0), .385, "#E0382F", depth=.003)

    def lay(self, out, up=1.0, t=0.0):
        """Returns the height of the rod."""
        x0, y0, top, wide = ROLL
        floor, rc, s = .030, .09, self.s
        h = top - floor - rc
        flat = np.minimum(s, out)
        bend = np.clip((flat - h) / rc, 0, math.pi / 2)                    # 0 hangs, a quarter turn lies on the porch
        y = y0 - rc * (1 - np.cos(bend)) - np.maximum(flat - h - rc * math.pi / 2, 0)
        z = np.where(flat < h, top - flat, floor + rc * (1 - np.sin(bend)))
        R = .020 + .040 * math.sqrt(max(0, 1 - out / self.long))
        q = np.maximum(s - out, 0) / R                                     # what is still on the roll
        R = R * (1 - .012 * q)
        e = math.pi / 2 if out > h + rc * math.pi / 2 else max(0, (out - h) / rc)
        T, N = np.array((-math.sin(e), -math.cos(e))), np.array((-math.cos(e), math.sin(e)))
        y = np.where(s > out, y + N[0] * R * (1 - np.cos(q)) + T[0] * R * np.sin(q), y)
        z = np.where(s > out, z + N[1] * R * (1 - np.cos(q)) + T[1] * R * np.sin(q), z)
        y = y + .016 * np.sin(s * 5 - t * 2.6) * np.clip((s - .5) / .5, 0, 1) * (bend <= 0)
        rod = floor + .012 + (top - floor) * up
        if up < 1:                                                         # let go: it folds up like an accordion
            hang = bend <= 0
            z = np.where(hang, floor + (z - floor) * up + (1 - up) * .035 * (1 + np.sin(s * 31)), z)
            y = np.where(hang, y + (1 - up) * .11 * np.sin(s * 23), y)
        v = np.stack([DOOR + x0 + self.X[None] * wide + (1 - up) * .05 * np.sin(s * 9)[:, None], np.repeat(y[:, None], 6, 1), np.repeat(z[:, None], 6, 1)], -1)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); self.o.data.update()
        bits.put(self.rod, (DOOR + x0, y0, rod))
        for o, d in ((self.small, .085), (self.fee, .285)):
            o.location = (DOOR + x0, y0 - .008, rod - d) if up > .55 and out > d + .15 else (0, 0, -9)
        return rod

    def away(self):
        self.o.data.vertices.foreach_set("co", np.tile(np.array((0, 0, -9), np.float32), len(self.o.data.vertices))); self.o.data.update()
        bits.away(self.rod, self.small, self.fee)


def gift(w=.082):
    """The prize. Returns it and its lid. It stands on its bottom."""
    teal, h = "#2CE0CF", w * .78
    e = holder("gift", [box((0, 0, h / 2), (w, w, h), teal, "shiny", r=.006), box((0, 0, h - .002), (w * .82, w * .82, .006), "#0B3B40", r=0), *[box((0, 0, h / 2), q, GOLD, "shiny", r=.002) for q in ((w * .20, w * 1.03, h * .98), (w * 1.03, w * .20, h * .98))]])
    loops = [tube([(0, 0, .004), (s * .022, -.004, .034), (s * .050, -.006, .030), (s * .044, -.004, .008), (0, 0, .004)], .0085, GOLD, "shiny") for s in (-1, 1)]
    parts = [box((0, 0, 0), (w * 1.14, w * 1.14, w * .24), teal, "shiny", r=.006), *[box((0, 0, 0), q, GOLD, "shiny", r=.002) for q in ((w * .20, w * 1.17, w * .25), (w * 1.17, w * .20, w * .25))], *loops, ball((0, -.004, .012), .013, GOLD, "shiny")]
    for o in parts:
        o.location = (o.location[0], o.location[1] - w / 2, o.location[2] + (w * .12 if o in parts[-3:] else 0))
    parts.append(box((0, -w / 2, -w * .125), (w * .98, w * .98, .004), "#14605C", "matt", r=0))
    lid = holder("lid", parts)
    lid.parent, lid.location = e, (0, w / 2, h + w * .08)
    return e, lid


def crown():
    """Cut from gold paper. The winner wears it."""
    r, n = .172, 10
    saw = lambda u: np.abs(((u * n) % 1) * 2 - 1)  # noqa: E731
    e = holder("crown", [sheet(lambda u, v: ((r + .030 * v) * np.cos(u * 2 * np.pi), (r + .030 * v) * np.sin(u * 2 * np.pi), v * (.055 + .085 * saw(u))), 16 * n + 1, 6, GOLD, "shiny", thick=.006)])
    for i in range(n):
        a = 2 * math.pi * i / n
        ball(((r + .030) * math.cos(a), (r + .030) * math.sin(a), .146), .014, "#FF4F9A", "shiny").parent = e
        ball(((r + .016) * math.cos(a), (r + .016) * math.sin(a), .040), .013, "#2CE0CF", "shiny").parent = e
    return e


def popper():
    """A confetti cannon: a striped cone, its mouth up."""
    return holder("popper", [lathe((0, 0, 0), [(.014, -.12), (.050, .06), (.056, .062), (.050, .066), (.010, .02)], "#FF4F9A", "shiny"), lathe((0, 0, 0), [(.0265, -.075), (.0335, -.045), (.030, -.040), (.02, -.06)], GOLD, "metal"), lathe((0, 0, 0), [(.0425, .005), (.0495, .035), (.046, .040), (.03, .02)], GOLD, "metal")])


def star(r=.05):
    return plate([((r if i % 2 == 0 else r * .22) * math.sin(i * math.pi / 4), (r if i % 2 == 0 else r * .22) * math.cos(i * math.pi / 4)) for i in range(8)], .003, "#FFF6CF", "glow", r=.0)


class Gala:
    """The stage on the wall: a sign with bulbs, and a curtain that hides an ordinary window. It can be switched off, and then it sags."""

    def __init__(self):
        w, h, deep = 1.25, .32, -.034
        self.sign = holder("sign", [box((0, 0, 0), (w, .050, h), "#C22B4B", "shiny", r=.030), box((0, -.018, 0), (w - .075, .030, h - .075), "#1A1438", "matt", r=.016)])
        edge = [(x, z) for x in np.linspace(-w / 2 + .03, w / 2 - .03, 15) for z in (-h / 2 + .019, h / 2 - .019)] + [(x, z) for x in (-w / 2 + .019, w / 2 - .019) for z in (-.062, 0, .062)]
        edge.sort(key=lambda p: math.atan2(p[1] * 3.9, p[0]))
        self.lit, self.dark = ([], []), []
        for i, (x, z) in enumerate(edge):
            for o, to in ((ball((x, deep, z), .0165, "#FFE08A", "glow"), self.lit[i % 2]), (ball((x, deep, z), .0165, "#8C6A4E", "shiny"), self.dark)):
                o.parent = self.sign; to.append(o)
        self.one = holder("one", [])
        self.digits = {}
        for name, word, x in (("one", "1,", -1.432), ("rest", "000,000", .338)):
            for on, colour, finish in ((1, "#FFD23E", "glow"), (0, "#EBAE38", "matt")):
                o = text(word, (0, 0, 0) if name == "one" else (x * SIZE, deep, 0), SIZE, colour, finish, depth=.012)
                o.parent = self.one if name == "one" else self.sign
                self.digits[name, on] = o
        self.hole = [cyl((-1.432 * SIZE + dx, deep + .003, dz), .007, .008, "#E9DFC8", rot=(90, 0, 0), bevel=0) for dx, dz in ((-.02, .05), (.01, -.05))]       # where it was glued on
        for o in self.hole:
            o.parent = self.sign
        # the curtain
        self.nu, self.nv = 110, 16
        self.cloth = sheet(lambda u, v: (u, v * 0, v), self.nu, self.nv, "#B01637", "velvet", thick=.006)
        self.rod = holder("curtain rod", [cyl((0, 0, 0), .016, 1.14, GOLD, "metal", rot=(0, 90, 0)), *[ball((s * .59, 0, 0), .034, GOLD, "metal") for s in (-1, 1)]])
        self.spot = light((DOOR + OTTO[0] - .15, -2.1, 2.9), 0, "#FFF0CF", .30, aim=(DOOR + OTTO[0], -.05, .80))
        self.spot.data.spread = math.radians(42)
        light((DOOR - 1.5, -2.2, 1.5), 16, "#FFE2C0", .9, aim=(DOOR + PIP[0], 0, .8))                # a little more on Pip's face than the evening gives
        self.warm = light((DOOR + SIGN[0], .55, SIGN[2] - .05), 0, "#FFC96B", .12)

    def show(self, t, off, fall):
        on = t < off
        beat = int(t * (9 if t > CUT["MINE"] else 5)) % 2
        for i, g in enumerate(self.lit):
            for o in g:
                o.hide_render = not (on and i == beat)
        for i, o in enumerate(self.dark):
            o.hide_render = on and i % 2 == beat
        for (_, lit), o in self.digits.items():
            o.hide_render = bool(lit) != on
        for o in self.hole:
            o.hide_render = t < fall
        sag = pop(t, off + .12, .45)
        tilt = math.radians(3.5 * sag)                                     # one nail less
        self.sign.rotation_euler, self.sign.location = (0, tilt, 0), (DOOR + SIGN[0], SIGN[1], SIGN[2] - .012 * sag)
        x = -1.432 * SIZE
        home = Vector((DOOR + SIGN[0] + x * math.cos(tilt), SIGN[1] - .034, self.sign.location.z - x * math.sin(tilt)))       # where the "1" hangs
        self.spot.data.energy, self.warm.data.energy = (27 if on else 0), (5 + 2 * beat if on else 0)
        u, v = np.meshgrid(np.linspace(0, 1, self.nu), np.linspace(0, 1, self.nv))
        slip = sag * np.clip(1 - u / .78, 0, 1) ** 1.35                    # the left end has come off its hook
        low, top = .385, 1.545
        x_ = .16 + 1.10 * u + .20 * slip * (.4 + v)
        z = low + (top - .85 * slip - low) * v
        y = .742 + (.026 + .012 * (1 - v)) * np.sin(u * 2 * np.pi * 13 + .5 * np.sin(v * 3)) - .05 * slip * v
        self.cloth.data.vertices.foreach_set("co", np.stack([DOOR + x_, y, z], -1).reshape(-1, 3).astype(np.float32).ravel()); self.cloth.data.update()
        bits.put(self.rod, (DOOR + .71, .742, 1.555), (0, 0, 0))
        return home


def things():
    def door():
        g, lid = gift()
        th = dict(gala=Gala(), confetti=Confetti(CUT["BANG"]), bill=Bill(), gift=g, lid=lid, crown=crown(), poppers=[popper(), popper()], stars=[star(r) for r in (.060, .042, .034)], mic=mic())
        th["last"] = box((0, 0, 0), (.096, .004, .070), "#B4FF2A", "soft", r=0)
        return th
    return {"door": door}


# ------------------------------------------------------------------ what moves

def steer(x, arm, pts, k=1.0, under=((0, 0, -1), (0, -1, 0)), wave=(0, 0, 0)):
    """Lay one of Otto's arms along a path of this episode; k 0 leaves it where show.py put it."""
    if k <= .001:
        return x.tip.get(arm)
    n = np.linspace(0, 1, rig.CH + 1)[:, None] ** 2
    p = rig.resample(pts, rig.CH) + n * np.array(wave)
    if k < 1:
        old = x.tip.get(arm)
        p = (rig.resample(rig.curl(int(arm[3])), rig.CH) if old is None else old) * (1 - k) + p * k
    x.tip[arm] = x.reach(arm, p, under=under)
    return p


OVER = [(.12, -.05, .44), (.40, -.22, .40), (.58, -.40, .70), (.48, -.58, 1.06), (.26, -.64, 1.26)]                         # and over his head, for the gallery
SHOW = [(.12, -.05, .44), (.36, -.20, .30), (.55, -.36, .34), (.59, -.48, .44), (.53, -.54, .52)]                          # the tiny box, held up for everybody
HIGH = [(.13, .03, .44), (.42, .06, .42), (.60, .02, .72), (.55, -.02, 1.04), (.49, -.05, 1.26)]
LOWER = [(.12, -.05, .44), (.34, -.22, .32), (.49, -.42, .38), (.51, -.50, .56), (.40, -.50, .69)]                         # "only this small": one tip below ...
UPPER = [(.13, .03, .44), (.50, .02, .42), (.72, -.10, .64), (.66, -.28, .94), (.52, -.44, .95), (.41, -.50, .785)]         # ... and one above
ROD_R = [(-.12, -.05, .44), (-.30, -.14, .42), (-.37, -.15, .75), (-.35, -.10, 1.18), (-.38, -.04, 1.58), (-.43, -.06, 1.72), (-.42, -.14, 1.64)]
ROD_L = [(-.13, .03, .44), (-.40, .12, .40), (-.64, .16, .82), (-.88, .12, 1.35), (-1.00, .02, 1.70), (-1.02, -.07, 1.72), (-1.02, -.13, 1.63)]
CROWN = [(-.12, -.05, .44), (-.42, -.10, .50), (-.75, -.06, .95), (-1.00, .02, 1.42), (-1.20, .04, 1.50), (-1.27, .04, 1.34)]
HAND = [(-.13, .03, .44), (-.36, -.10, .40), (-.55, -.22, .55), (-.66, -.24, .80), (-.72, -.24, .84), (-.74, -.24, .76)]
TAKE = [(-.12, -.05, .44), (-.32, -.16, .36), (-.44, -.26, .44), (-.49, -.28, .52), (-.47, -.28, .61)]


def flip(p):
    return [(-a, b, c) for a, b, c in p]


def act(t, c, show):
    th, G = show.th, type("G", (), CUT)
    x, pip, miso = show.x["otto"], show.x["pip"], show.x["miso"]
    gala, bill, g, star_ = th["gala"], th["bill"], th["gift"], th["stars"]
    world = lambda a, p: a.arm.matrix_basis @ Vector(p)  # noqa: E731
    home = gala.show(t, G.OFF, G.FALL)
    th["confetti"].lay(t)

    # Otto's other arms
    if t < G.ME:
        steer(x, "arm1", SHOW if t < G.TINY else OVER, wave=(.008 * math.sin(t * 4), 0, .010 * math.sin(t * 5)))
        kick = math.exp(-6 * max(0, t - G.BANG)) * (t > G.BANG)
        for arm, path, s, o in (("arm2", HIGH, 1, th["poppers"][0]), ("arm5", flip(HIGH), -1, th["poppers"][1])):
            p = steer(x, arm, path, wave=(.05 * math.sin(t * 5 + s), 0, .05 * math.sin(t * 7 + s) - .12 * kick))
            hold(o, x, p[-1] + (-s * .012, -.035, .045), (10, -s * 16 + 5 * math.sin(t * 5 + s), 0))
            o.scale = (1 + .25 * kick, 1 + .25 * kick, 1 - .2 * kick)
        hold(th["mic"], x, x.tip["arm6"][-1] + (.01, -.03, .05), (-12, 24, 0))
    else:
        bits.away(*th["poppers"], th["mic"])
    if G.ME <= t < G.FEE:                                                  # the crown goes on before Pip can answer
        k = 1 - pop(t, G.ME + .34, .55)
        steer(x, "arm6", CROWN, k, ((0, 0, -1), (0, 0, -1)))
        steer(x, "arm5", HAND, k, ((0, 0, -1), (0, 0, -1)))
    if G.FEE <= t < G.DROP:
        k, gap = 1 - pop(t, G.DROP - .42, .26), .012 * math.sin(t * 9)
        steer(x, "arm1", LOWER, k, wave=(0, 0, gap)); steer(x, "arm2", UPPER, k, wave=(0, 0, -gap))
    hold_up = pop(t, G.DROP - .42, .26) * (1 - pop(t, G.OFF + .05, .30)) if t < G.CAUGHT else 0
    if hold_up:
        w = (.006 * math.sin(t * 6), 0, .008 * math.sin(t * 5))
        steer(x, "arm6", ROD_R, hold_up, ((0, 0, -1), (.5, -.6, -.4)), w); steer(x, "arm5", ROD_L, hold_up, ((0, 0, -1), (.2, -.8, -.4)), w)

    # the small fee
    if G.DROP <= t < G.FREE:
        k = np.clip((t - G.DROP - .04) / .58, 0, 1)
        d = np.clip((t - G.OFF - .10) / .34, 0, 1)
        bill.lay(.10 + 2.16 * float(k * k * (1.6 - .6 * k)), float(1 - d * d), t)
    else:
        bill.away()

    # the crown: on Pip, and later on the new winner
    rest = lambda a: bits.on(a, "head", (0, .0, 1.035), (-5, 7, 0), th["crown"], 1.0) if a is pip else bits.on(x, "bulb", (.015, .095, 1.150), (-4, 9, 0), th["crown"], 1.02)  # noqa: E731
    if t < G.ME:
        bits.away(th["crown"])
    elif t < G.TOSS:
        rest(pip); th["crown"].location.z += .20 * (1 - min(1, max(0, (t - G.ME - .14) / .16)) ** 2)
    elif t < G.TOSS + .46:
        k = (t - G.TOSS) / .46
        a = Vector(rest(pip)); b = Vector(rest(x))
        bits.put(th["crown"], a.lerp(b, k) + Vector((0, -.10 * math.sin(math.pi * k), .30 * math.sin(math.pi * k))), (0, 360 * k + 8, 0))
    else:
        rest(x)

    # the prize
    w = lambda o, p, tilt=0: bits.put(o, p, (0, tilt, -12 + 6 * math.sin(t * 2)))  # noqa: E731
    palm = world(pip, pip.tip["L"][-1]) + Vector((-.02, -.050, .020))
    if t < G.ME:
        w(g, world(x, x.tip["arm1"][-1]) + Vector((-.012, -.030, .012)), 4 * math.sin(t * 5))
    elif t < G.OPEN:
        k = pop(t, G.TOSS + .62, .42)
        w(g, palm + Vector((0, 0, .16 * (1 - min(1, max(0, (t - G.ME - .16) / .18)) ** 2))), 3 * math.sin(t * 4))
        if G.FREE <= t < G.ENTER:
            bits.away(g)
        if t >= G.GIVE:
            p = steer(x, "arm6", TAKE, min(1, pop(t, G.TOSS + .25, .35)), ((0, 0, -1), (0, -.3, 1)), (0, 0, .01 * math.sin(t * 6)))
            if k > 0:
                w(g, palm.lerp(world(x, p[-1]) + Vector((.01, -.03, .03)), min(1, k)) + Vector((0, 0, .03 * math.sin(math.pi * min(1, max(0, k))))))
    else:
        steer(x, "arm1", SHOW, wave=(0, 0, .008 * math.sin(t * 3)))
        bits.put(g, world(x, x.tip["arm1"][-1]) + Vector((.020, -.030, .012)), (0, 3 * math.sin(t * 3), -10), 1.15)
    th["lid"].rotation_euler = (math.radians(-112 * pop(t, G.LID, .30)), 0, 0)

    # one free ...
    if t >= G.ONE:
        a, d = g.location + Vector((0, 0, .08)), t - G.ONE
        b = bits.on(x, "head", (.0, -.300, .815))                          # between the eyes
        up = a + Vector((.02, -.02, .62 * (1 - math.exp(-4.5 * d))))
        k = float(np.clip((d - .55) / 1.05, 0, 1))
        p = up.lerp(b, k * k * (3 - 2 * k)) + Vector((.085 * math.sin(d * 5.2) * (1 - k), -.05 * math.sin(math.pi * k), 0))
        bits.put(th["last"], p, (-20 * k + 60 * math.sin(d * 7) * (1 - k), 12 + 50 * math.sin(d * 5) * (1 - k), 40 * math.sin(d * 4) * (1 - k)))
    else:
        bits.away(th["last"])

    # the "1" has had enough
    one = gala.one
    if t < G.FALL:
        k = pop(t, show.S("g1", .9), .30)
        bits.put(one, home, (0, -24 * k + 3 * k * math.sin(t * 16), 0))
    elif t < G.PUSH + .28:
        k, hit = (t - G.FALL) / .34, Vector(bits.on(x, "bulb", (-.02, .03, 1.30)))          # first his head ...
        rest_ = Vector((DOOR + SHELF[0], SHELF[1], SHELF[2] + .104))
        if k < 1:
            bits.put(one, home.lerp(hit, k) + Vector((0, 0, (home.z - hit.z) * (k - k * k) + .10 * math.sin(math.pi * k))), (0, -24 - 130 * k, 0), 1 + .35 * k)
        else:                                                              # ... then the wall beside Miso
            j = min(1, (t - G.FALL - .34) / .46)
            hop = max(0, (t - G.FALL - .80) / .22)
            bits.put(one, hit.lerp(rest_, j) + Vector((0, 0, .30 * 4 * j * (1 - j) + .06 * max(0, 4 * hop * (1 - hop)))), (0, -154 - 196 * j, 0), 1.35)
    else:
        d = t - G.PUSH - .28
        out, drop = min(.20, .36 * d), max(0, d - .30)
        z = max(.055, SHELF[2] + .104 - 4.2 * drop * drop)
        bits.put(one, (DOOR + SHELF[0] + .25 * min(out, .12), SHELF[1] - out - .25 * min(drop, .30), z), (0, 10 + 260 * min(drop, .30) / .30, 0), 1.35)
    for (name, _), o in gala.digits.items():
        if name == "one" and t > G.GIVE:
            o.hide_render = True
    # a paw, slowly, without any reason
    paw = pop(t, G.PUSH, .28) * (1 - pop(t, G.PUSH + .72, .35)) if t > G.PUSH else 0
    if paw > 0:
        q = (one.location.x - DOOR - MISO[0] - .02) / .86
        reach = np.array([(.090, -.115, .42), (.19, -.20, .38), (.27, -.16, .28), (q, (min(one.location.y, SHELF[1]) - MISO[1]) / .86 + .07, .16)])
        miso.reach("leg.L", miso.tip["paw"] * (1 - paw) + rig.resample(reach, 3) * paw, under=((0, 1, 0), (0, 1, .1)))

    # the glitter gets tired too
    for o in x.arm.children:
        kind = o.name.split(".")[0]
        if kind == "bow":
            k = pop(t, show.S("f1", 1.38), .30)
            o.rotation_euler = (0, math.radians(4 * math.sin(t * 3) * (1 - k) + 62 * k + 9 * k * math.exp(-2 * max(0, t - show.S("f1", 1.5))) * math.sin(t * 11)), 0)
            o.location.z = .405 - .095 * k
        elif kind == "stars":
            k = pop(t, G.OFF + .15, .25)
            o.rotation_euler, o.location.z = (0, math.radians(-9 * k), 0), .705 - .016 * k

    # and it sparkles, as long as the show is on
    for i, o in enumerate(star_):
        k = max(0.0, math.sin(t * 5.2 + i * 2.1)) ** 2 if t < G.ME else 0
        a = Vector(((-.085, .095, .060)[i], -.07, (.110, .125, .005)[i]))
        bits.put(o, g.location + a, (90, 30 * math.sin(t * 2 + i), 0), max(.01, k)) if k > .02 else bits.away(o)
