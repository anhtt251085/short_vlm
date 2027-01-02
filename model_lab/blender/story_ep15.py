"""Season 1, episode 15, "Love at First Invoice": Otto is in love with a fan, a mirror, and ten coins per hug. Pip only heard the first part.

How the trick comes out: hearts of paper float out of Pip's phone, and then the bill comes out of the same place. Nobody laughs at Pip: when
the hearts have fallen there is no music, until somebody who never comes close walks over and sits down. Run it with show.py.
"""

import math

import bits
import bpy
import locations
import numpy as np
import rig
import stage
import wardrobe
from kit import add, ball, box, circle, cyl, gradient, lathe, light, lin, paint, plate, text, tube
from locations import LIGHT
from mathutils import Matrix, Vector
from stage import hold, holder, pop
from trio import put

PAUSES = {"a1": .95, "b1": .46, "c1": .46, "d1": .76, "e1": .56, "f1": .98, "g1": 2.35, "h1": 3.00, "h2": .55, "i1": .80, "j1": .60, "k1": 2.75}
MOVES = ("otto_phone", "pip_phone")                                        # both telephones are moved by `act`
X, Z = 200.0, 230.0                                                        # Pip's breakfast corner, and Otto's stage
TOP = .382                                                                 # how high the table is
WUB, SEAT = (-.50, .12, 0), (1.95, 1.03, -4)                         # at breakfast, and at the window
PERCH, SIDE = (.27, 1.24, .955, -8), (1.315, 1.02, .375, -6)               # where the cat is at home, and where she never sits
OZ, FAN = (-.24, .02, 5), Vector((.66, .14, .80))
CUT = {}

MORNING = [(78, "#FFE6C8"), (26, "#BFD8FF"), (58, "#FFC27E"), (40, "#FFB0C8")]
GREY = [(44, "#B9CCF0"), (24, "#9DB6E8"), (22, "#AFC4EE"), (40, "#8FA8E0")]
GOLD = [(56, "#FFE9D4"), (22, "#C2C6F4"), (70, "#FFB765"), (34, "#FFC9A0")]
LIGHT["ep15"] = {"nook": list(MORNING), "wooing": [(74, "#FFDCC8"), (26, "#FFB6DC"), (70, "#FF9AC0"), (54, "#C9A0FF")], "sky": {"nook": ("#8FA6C8", .28), "wooing": ("#9A6FA8", .24)}}


def script(S, E):
    W = lambda k, q: S(k) + q * (E(k) - S(k))  # noqa: E731               # inside a line: 0 is its start, 1 its end
    c = CUT
    c |= dict(HEARTS=W("a1", .49), TUESDAY=S("b1", -.26), WEDNESDAY=S("c1", -.30), HOPE=S("d1", -.52), MUCH=S("e1", -.26), BILL=W("e1", .40), PAPER=E("e1", .06), READ=S("f1", -.16), EACH=W("f1", .46), DROP=E("f1", .36),
              ALONE=S("g1", -.68), COMES=E("g1", .42), PART=S("h1", -.30), LOVE=S("h2", -.22), SIT=S("i1", -.34), FREE=S("j1", -.30), REST=E("j1", .22), FANS=S("k1", -.78), AWAY=E("k1", .12), LEAN=E("k1", .84))
    c.update(HOP=c["COMES"] + 1.22, TOUCH=c["COMES"] + 1.86)
    G, END = type("G", (), c), E("k1", 3.15)
    side = (-19, -19, -3)                                                  # where Pip sees somebody sitting very close
    return dict(
        end=END, wear="romeo", light="ep15", cast={"nook": ("pip", "miso"), "wooing": ("otto",)},
        shots=[
            (0, ("wooing", (.02, -3.50, .92), (.00, -3.20, .92), (.00, 0, .80), (.00, 0, .81), 42, 4.0)),                 # a storm of love
            (G.HEARTS, ("nook", (-.38, -3.05, 1.06), (-.38, -2.82, 1.06), (-.38, 0, .84), (-.38, 0, .86), 42, 3.6)),
            (G.TUESDAY, ("nook", (-.58, -2.55, 1.02), (-.57, -2.36, 1.02), (-.55, 0, .90), (-.54, 0, .90), 44, 5.0)),      # and today is ...
            (G.WEDNESDAY, ("wooing", (-.16, -2.70, .98), (-.14, -2.45, .98), (-.10, 0, .90), (-.08, 0, .90), 45, 3.0)),
            (G.HOPE, ("nook", (-.44, -2.10, .96), (-.46, -1.82, .96), (-.49, 0, .87), (-.49, 0, .88), 48, 2.4)),           # somebody hopes
            (G.MUCH, ("wooing", (.02, -3.10, .94), (.02, -2.95, .94), (-.06, 0, .84), (-.05, 0, .84), 44, 3.6)),
            (G.PAPER, ("nook", (-.22, -3.00, 1.18), (-.26, -2.80, 1.14), (-.48, 0, .66), (-.48, 0, .68), 42, 4.0)),         # the next thing that comes out
            (G.READ, ("nook", (-.50, -1.20, 1.44), (-.50, -1.14, 1.36), (-.50, -.50, .44), (-.50, -.50, .44), 50, 5.0)),
            (G.EACH, ("nook", (-.60, -2.20, .96), (-.59, -2.02, .96), (-.52, 0, .88), (-.51, 0, .88), 48, 2.6)),
            (G.DROP, ("nook", (-.34, -3.95, .98), (-.34, -3.85, .98), (-.34, 0, .84), (-.34, 0, .82), 42, 5.0)),            # paper, all of it
            (G.ALONE, ("nook", (2.04, -1.45, 1.20), (2.03, -1.25, 1.20), (1.95, 1.0, 1.15), (1.95, 1.0, 1.15), 50, 2.8)),
            (G.COMES, ("nook", (1.60, -2.20, 1.12), (1.61, -2.05, 1.12), (1.65, 1.0, 1.02), (1.65, 1.0, 1.02), 46, 3.6)),     # room for one more
            (G.PART, ("nook", (1.16, -.95, 1.16), (1.17, -.82, 1.16), (1.40, 1.0, 1.10), (1.41, 1.0, 1.10), 48, 2.4)),
            (G.LOVE, ("nook", (1.74, -1.95, 1.18), (1.72, -1.80, 1.18), (1.67, 1.0, 1.02), (1.67, 1.0, 1.02), 46, 3.2)),
            (G.SIT, ("nook", (1.98, -1.72, 1.12), (1.95, -1.54, 1.13), (1.64, 1.0, 1.06), (1.63, 1.0, 1.07), 48, 2.6)),
            (G.FREE, ("nook", (1.62, -1.80, 1.14), (1.61, -1.66, 1.14), (1.65, 1.0, 1.05), (1.65, 1.0, 1.05), 48, 2.8)),
            (G.REST, ("nook", (1.62, -1.75, 1.12), (1.62, -2.45, 1.14), (1.65, 1.0, 1.04), (1.65, 1.0, 1.10), 42, 5.0)),    # as long as you like
            (G.FANS, ("wooing", (.04, -3.20, .92), (.12, -2.90, .92), (.04, 0, .80), (.12, 0, .78), 42, 4.0)),
        ],
        otto=[
            (0, dict(at=OZ, mood="sweet", to=(8, 6, 6), front="give", side="phone", phone=0, tilt=-7, nod=-5)), (.45, dict(tilt=5, nod=-8, to=(4, 2, 10))), (S("a1", -.12), dict(mood="plead", to="us", front="up", tilt=-8, nod=-4, hop=True)), (W("a1", .30), dict(tilt=7, nod=3, mood="sweet")),
            (G.WEDNESDAY, dict(mood="sweet", to=(-14, -16, 6), front="chin", tilt=9, nod=-3)), (S("c1", .05), dict(mood="plead", tilt=-7, nod=-8, to=(0, 0, 12), front="up")), (W("c1", .45), dict(tilt=8, nod=-3, to="us")), (W("c1", .75), dict(mood="sweet", tilt=-5, nod=4, front="chin")), (E("c1", .05), dict(tilt=6, nod=-2, to=(-16, -18, 2))),
            (G.MUCH, dict(mood="plead", to="us", front="hug", tilt=-7, nod=-5)), (W("e1", .18), dict(tilt=6, nod=-2, mood="sweet")), (G.BILL - .06, dict(mood="bossy", to=(-10, -14, -8), tilt=0, nod=5, front="give", speed=1.8)), (W("e1", .64), dict(tilt=-4, nod=7)), (W("e1", .84), dict(mood="greedy", to="us", tilt=4, nod=1)), (E("e1"), dict(mood="smug", nod=5)),
            (G.FANS, dict(at=OZ, mood="sad", to=(0, 0, -14), side="floor", front="floor", nod=9, tilt=-4)), (S("k1", -.20), dict(mood="sad", to=(14, 16, 0), nod=2, tilt=4, front="give")), (S("k1", .10), dict(mood="sweet", tilt=-5, nod=-2)), (W("k1", .40), dict(to="us", tilt=6, nod=2)), (W("k1", .72), dict(mood="sweet", to=(18, 18, 2), tilt=-4, nod=-3)), (E("k1", .05), dict(tilt=7, nod=1, mood="sweet")),
            (G.AWAY + .28, dict(mood="think", to=(18, 18, 2), tilt=0, nod=0, front="floor")), (G.AWAY + .55, dict(mood="sad", nod=4)), (G.LEAN, dict(at=(-.12, -.04, 5), mood="think", to=(16, 16, 0), nod=0)), (G.LEAN + .45, dict(mood="sweet", tilt=3, nod=-4)), (G.LEAN + .95, dict(mood="sweet", to=(4, 0, 2), nod=-2)), (G.LEAN + 1.5, dict(mood="plead", to="us", nod=3)),
        ],
        pip=[
            (0, dict(at=WUB, phone=0, L="down", R="beak", mood="calm", to=(20, 16, -10), nod=5)),
            (G.HEARTS, dict(mood="shock", to=(22, 17, -8), nod=3, tilt=3, L="up", hop=True)), (G.HEARTS + .42, dict(mood="happy", to=(16, 14, 8), nod=-5, tilt=-6, L="chest")), (G.HEARTS + .85, dict(mood="joy", to=(-6, -8, 14), tilt=5, nod=-8)),
            (G.TUESDAY, dict(mood="unsure", to=(12, 14, -8), nod=5, tilt=-5, L="low", R="chest")), (S("b1", .04), dict(mood="happy", tilt=6, nod=2, to=(16, 15, -6))), (W("b1", .50), dict(to=(-24, -18, 10), tilt=-7, nod=-2, L="out")), (W("b1", .95), dict(to="us", mood="unsure", tilt=5, nod=3, L="chest")),
            (G.HOPE, dict(mood="happy", to=(0, 0, -14), L="hug", R="hug", nod=10, tilt=-4)), (S("d1", .02), dict(mood="sad", to=(0, 0, -12), nod=5, tilt=6)), (W("d1", .45), dict(mood="happy", to=(2, 0, -6), nod=1, tilt=-5)), (E("d1", .02), dict(mood="joy", to=(0, 0, 4), nod=-4, tilt=5)),
            (G.PAPER, dict(mood="happy", to=(0, 0, -14), L="chest", R="chest", nod=8, tilt=0)), (G.PAPER + .22, dict(mood="shock", nod=1, L="up", R="high", hop=True)), (G.PAPER + .72, dict(mood="unsure", to=(0, 0, -14), nod=8, tilt=5, L="low", R="low")),
            (G.EACH, dict(mood="unsure", to=(0, 0, -14), nod=9, tilt=-5, L="low", R="low")), (W("f1", .62), dict(mood="doubt", to=(4, 2, -12), tilt=6, nod=5)), (W("f1", .88), dict(mood="worried", to="us", tilt=-3, nod=2)), (E("f1", .12), dict(mood="sad", to=(0, 0, -6), nod=5, tilt=-2, speed=.6)),
            (G.DROP, dict(mood="worried", to=(-6, -6, 10), nod=-4, tilt=0, L="down", R="down")), (G.DROP + .55, dict(mood="sad", to=(6, 8, -10), nod=5, speed=.5)), (G.DROP + 1.10, dict(nod=10, tilt=-3, speed=.5)),
            (G.ALONE, dict(at=SEAT, mood="sad", to=(6, 8, -14), nod=10, tilt=4, L="low", R="low")), (S("g1", -.10), dict(to=(4, 4, -10), nod=7, tilt=1, speed=.5)), (W("g1", .55), dict(to=(0, 0, -2), nod=3, tilt=-3, speed=.5)), (E("g1", .05), dict(to=(6, 8, -14), nod=11, tilt=3, speed=.5)),
            (G.COMES, dict(mood="sad", to=(8, 8, -14), nod=11, tilt=4)), (G.COMES + .70, dict(to=(-18, -16, -12), nod=7, tilt=0, speed=.6)), (G.HOP + .25, dict(mood="worried", to=side, nod=2, tilt=-2, speed=.8)), (G.TOUCH + .45, dict(mood="sad", to=(-20, -16, -6), nod=4, tilt=-3, speed=.5)),
            (G.PART, dict(mood="sad", to=side, nod=3, tilt=-4)), (W("h1", .60), dict(mood="worried", to=(-18, -19, 2), nod=0, tilt=-3, speed=.6)),
            (G.LOVE, dict(mood="worried", to=side, nod=2, tilt=-5)), (W("h2", .45), dict(mood="sad", to=(-6, -4, -12), nod=7, tilt=-3, speed=.6)), (E("h2", .05), dict(mood="happy", to=(-8, -8, -8), nod=5, tilt=-6, speed=.5)),
            (G.SIT, dict(mood="happy", to=(-10, -12, -8), nod=5, tilt=-4)), (S("i1", .02), dict(mood="unsure", to=side, nod=2, tilt=-4, speed=.6)), (W("i1", .60), dict(mood="happy", to=(-17, -18, -2), nod=1, tilt=-2, speed=.6)), (E("i1", .05), dict(nod=3, tilt=-5, speed=.5)),
            (G.FREE, dict(mood="happy", to=(-10, -12, -6), nod=4, tilt=-5)), (E("j1"), dict(mood="happy", to=(-6, -4, 2), nod=0, tilt=-7, speed=.5)),
            (G.REST, dict(mood="happy", to=(-4, -2, 2), nod=0, tilt=-7)), (G.REST + .8, dict(mood="happy", nod=3, tilt=-9, to=(-4, -2, -8), speed=.4)),
        ],
        miso=[
            (0, dict(mood="bored", at=PERCH, to=(-20, -12, -6), tilt=3)), (G.HEARTS + .5, dict(mood="dry", to=(-24, -12, 4), tilt=-4)), (G.PAPER, dict(mood="dry", to="pip", nod=3)), (G.DROP, dict(mood="dry", to="pip", nod=0, tilt=0)), (G.DROP + .7, dict(mood="calm", nod=5, speed=.5)),
            (G.ALONE, dict(at=(-.9, 1.1, 0, 0))),
            (G.COMES, dict(at=(.52, .60, 0, 40), mood="calm", to=(8, 6, 4), nod=-4)), (G.TOUCH + .30, dict(mood="bored", to=(-34, -12, 2), nod=-2, tilt=3, speed=.7)),
            (G.PART, dict(at=SIDE, mood="calm", to=(-30, -12, 0), nod=1, tilt=2)), (S("h1", .02), dict(mood="kind", tilt=-3, nod=3, speed=.6)), (W("h1", .70), dict(mood="kind", to=(-22, -8, -6), tilt=2, nod=5, speed=.5)),
            (G.LOVE, dict(mood="kind", to=(-26, -12, 0), nod=2, tilt=3)), (W("h2", .40), dict(mood="calm", nod=-1, tilt=-3, speed=.7)), (E("h2", .02), dict(mood="dry", to=(-34, -12, 2), nod=1, tilt=2, speed=.7)),
            (G.SIT, dict(mood="calm", to=(-34, -12, 2), nod=0, tilt=2)), (W("i1", .8), dict(mood="kind", nod=4, tilt=5, speed=.5)),
            (G.FREE, dict(mood="bored", to=(-32, -12, 4), nod=-3, tilt=-2)), (S("j1", .02), dict(mood="bored", nod=-1, tilt=4)), (E("j1", .02), dict(mood="kind", to=(-20, -6, -4), nod=3, tilt=6, speed=.6)),
            (G.REST, dict(mood="kind", to=(-20, -8, 0), nod=2, tilt=6)), (G.REST + .9, dict(mood="asleep", nod=5, tilt=9, speed=.5)),
        ],
        tips=[(S("f1", -.02), E("f1", .36), "Clue: fast love, then a bill"), (S("h2", .10), E("h2", .75), "Never send money to someone you never met")],
        cues=[(.02, "rush", .6), (S("a1", -.12), "tada", .7), (G.HEARTS, "pop"), (G.HEARTS + .12, "pop", .7), (G.HEARTS + .26, "pop", .7), (G.HEARTS + .40, "pop", .6), (G.TUESDAY, "cut", .5), (G.WEDNESDAY, "cut", .5), (W("c1", .5), "rush", .4), (G.HOPE, "joy", .35), (G.MUCH, "cut", .5), (G.BILL, "ting", .4), (G.BILL + .25, "print", .4),
              (G.PAPER + .05, "pop"), (G.PAPER + .16, "print", .9), (G.PAPER + .5, "print", .7), (G.TOUCH - .02, "pop", .12), (G.REST + .30, "purr", .55), (G.FANS, "cut", .5), (G.AWAY, "creak", .5), (G.LEAN + .1, "squeak", .4), (G.LEAN + .5, "rush", .35)],
        moods=[(0, 2), (G.HOPE, 1), (G.MUCH, 2), (G.PAPER, 0), (G.DROP, 1)],
        silent=[(G.DROP, S("i1", -.10))],
        places=[(G.ALONE, G.FANS, "park", False)],                          # a morning with birds, and nothing else
    )


# ------------------------------------------------------------------ hearts, petals, paper

def heart(r=1.0, n=40, x=0.0, z=0.0):
    """Outline of a heart, about 2 r wide, its middle at x, z."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return [(x + r * (16 * math.sin(q) ** 3) / 16, z + r * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q) + 2.5) / 16) for q in a]


def paper_heart(r, colour):
    """A heart folded once down its middle."""
    p = heart(r, 36)
    right, left = p[:19], [p[0], *p[:17:-1]]
    v, f = [], []
    for half, turn_ in ((right, False), (left, True)):
        i = len(v); v += [(x, -.34 * abs(x), z) for x, z in half]
        ids = list(range(i, len(v))); f.append(ids if turn_ else ids[::-1])
    me = bpy.data.meshes.new("heart"); me.from_pydata(v, [], f)
    return add(me, colour, "soft" if colour == "#FF2F68" else "matt", smooth=False, name="heart")


def petal(r, colour):
    a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    v = [(r * 1.25 * math.cos(q), .5 * r * math.cos(q) ** 2 + .25 * r * math.sin(q) ** 2, r * .8 * math.sin(q)) for q in a] + [(0, 0, 0)]
    me = bpy.data.meshes.new("petal"); me.from_pydata(v, [], [(i, (i + 1) % 14, 14) for i in range(14)])
    return add(me, colour, "matt", name="petal")


LONG, WIDE = 1.62, .34


def bill_print():
    """What is on the long pink paper: a title, and the price of every hug. Its upper end is where it comes out of the phone."""
    from PIL import Image, ImageDraw, ImageFont
    k = 1000                                                               # dots for one meter
    w, h = int(WIDE * k), int(LONG * k)
    im = Image.new("RGB", (w * 2, h * 2), "#FFA8C8"); d = ImageDraw.Draw(im)
    ink, red = "#7A1238", "#E8174F"
    f = lambda s: ImageFont.truetype(str(rig.Path(__file__).resolve().parents[2] / "assets/fonts/BeVietnamPro_800ExtraBold.ttf"), s * 2)  # noqa: E731

    def love(x, y, r, c):
        d.polygon([(2 * (x + a), 2 * (y - b)) for a, b in heart(r, 60)], fill=c)
    d.rectangle((16, 0, 24, h * 2), fill="#FFE1EC"); d.rectangle((w * 2 - 24, 0, w * 2 - 16, h * 2), fill="#FFE1EC")
    y = 205
    d.rounded_rectangle((40, 2 * (y - 38), w * 2 - 40, 2 * (y + 38)), 30, fill=red)
    d.text((w, 2 * y - 4), "INVOICE", font=f(56), fill="white", anchor="mm")
    y += 82
    for i, (what, much) in enumerate([("HUG", 10), ("HUG", 10), ("HUG", 10), ("SIGH", 5), ("HUG", 10), ("HUG", 10), ("SIGH", 5), ("HUG", 10), ("HUG", 10), ("HUG", 10), ("SIGH", 5), ("HUG", 10), ("HUG", 10), ("HUG", 10), ("SIGH", 5), ("HUG", 10), ("HUG", 10)]):
        love(44, y, 19, red)
        d.text((2 * 76, 2 * y - 4), what, font=f(50), fill=ink, anchor="lm")
        d.text((2 * 272, 2 * y - 4), str(much), font=f(50), fill=ink, anchor="rm")
        d.ellipse((2 * 282, 2 * (y - 19), 2 * 320, 2 * (y + 19)), fill="#F2A900"); d.ellipse((2 * 290, 2 * (y - 11), 2 * 312, 2 * (y + 11)), fill="#FFD85A")
        y += 74
    love(w / 2, 90, 40, red)
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA"), np.float32) / 255
    img = bpy.data.images.new("bill", w * 2, h * 2); img.pixels.foreach_set(a.ravel()); img.pack()
    m = paint("#FF9DC2", "matt").copy(); m.name = "bill"
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeTexImage"); t.image = img
    l.new(t.outputs["Color"], b.inputs["Base Color"]); l.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .10
    return m


class Scroll:
    """The bill. lay(path, out): `out` meters of it have left the start of the path; the rest waits inside."""
    N, K = 150, 5

    def __init__(self):
        n, k = self.N, self.K
        me = bpy.data.meshes.new("scroll")
        me.from_pydata([(0, 0, 0)] * (n * k), [], [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)])
        me.materials.append(bpy.data.materials.get("bill") or bill_print())
        uv = [(q[1] / (k - 1), 1 - q[0] / (n - 1)) for i in range(n - 1) for j in range(k - 1) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
        me.uv_layers.new(name="uv").data.foreach_set("uv", np.array(uv, np.float32).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        self.o = bpy.data.objects.new("scroll", me); bpy.context.scene.collection.objects.link(self.o)

    def lay(self, path, out, across=(1, 0, 0), wave=0.0, t=0.0, inside=True):
        p = np.asarray(path, float)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        at = np.linspace(0, LONG, self.N) - ((LONG - out) if inside else -out)
        q = np.stack([np.interp(np.clip(at, 0, s[-1]), s, p[:, i]) for i in range(3)], 1)
        q[:, 2] += wave * np.sin(at * 16 - t * 9) * np.clip(at * 5, 0, 1)
        half = (np.linspace(-.5, .5, self.K) * WIDE)[None, :, None] * np.array(across, float)
        thin = np.clip(at / .05, .22, 1)[:, None, None]                    # it squeezes through the telephone
        v = q[:, None] + half * thin
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); self.o.data.update()


def shades():
    """Glasses like two hearts."""
    parts = []
    for s in (-1, 1):
        pts = [(x, 0, z) for x, z in heart(.138, 60, s * .152)]
        parts += [tube(pts, .0165, "#FF2F68", "shiny", closed=True, smooth=False), plate(heart(.128, 50, s * .152), .004, "#FF5C93", "glass", r=.001), tube([(s * .285, 0, .045), (s * .300, .10, .050), (s * .292, .22, .045)], .012, "#FF2F68", "shiny")]
    parts.append(tube([(-.030, 0, .050), (0, -.012, .066), (.030, 0, .050)], .013, "#FF2F68", "shiny"))
    return holder("shades", parts)


def rose():
    """A red rose: its stem goes down from the origin. Returns it and the petals it can lose."""
    green, stem = "#3E8E4E", [tube([(0, 0, -.30), (.012, 0, -.15), (0, 0, 0)], .0085, "#3E8E4E", "matt"), ball((0, 0, -.005), (.026, .026, .022), "#3E8E4E", "matt")]
    for z, s in ((-.16, 1), (-.21, -1)):
        stem.append(plate([(0, 0), (s * .035, .020), (s * .075, .012), (s * .040, -.008)], .004, green, "leafy", (.004, 0, z), r=.003))
    loose = []
    for ring, (n, r, up, size) in enumerate(((5, .040, .030, .036), (4, .026, .046, .030), (3, .010, .058, .022))):
        for i in range(n):
            a = 2 * math.pi * i / n + ring * .6
            b = ball((r * math.cos(a), r * math.sin(a), up), (size, size * .45, size * 1.05), ("#E0123F", "#F0204E", "#FF4A6E")[ring], "matt", rot=(-18, 0, math.degrees(a) - 90))
            loose.append(b)
    return holder("rose", stem + loose), loose


def romeo(root, body):
    """A white collar, a large red bow tie, and two cardboard wings that somebody has taped on."""
    wardrobe.collar(root, "#FFF7FA", .030)
    y = body(0, .44) - .050
    for s in (-1, 1):
        put(plate([(0, .012), (s * .060, .050), (s * .108, .046), (s * .112, 0), (s * .108, -.046), (s * .060, -.050), (0, -.012)], .030, "#FF2F68", "fabric", (0, y, .462), (10, 0, 0), r=.010), root, "body")
        wing = [(.0, -.02), (.07, .10), (.17, .22), (.30, .285), (.335, .235), (.30, .19), (.325, .145), (.275, .105), (.285, .055), (.22, .030), (.20, -.02), (.12, -.035)]
        put(plate([(s * (.17 + 1.25 * a), .50 + 1.25 * b) for a, b in wing], .012, "#FFFDF4", "soft", (0, .22, 0), r=.004), root, "body")
        for a, b in ((.10, .09), (.15, .15), (.20, .20)):
            put(tube([(s * (.17 + 1.25 * a), .210, .50 + 1.25 * (b - .06)), (s * (.17 + 1.25 * (a + .09)), .210, .50 + 1.25 * (b + .01))], .006, "#E6CFC0", "matt"), root, "body")
    put(ball((0, y - .020, .462), (.030, .024, .030), "#C9144A", "fabric"), root, "body")


wardrobe.COSTUME["romeo"] = romeo


class Breeze:
    """Otto's fan: it turns its head, and paper strips show where its wind goes."""

    def __init__(self):
        pink, cream = "#FF8FB4", "#FFF3E0"
        x, y = Z + FAN.x, FAN.y
        cyl((x, y, .225), .175, .45, "#B5713C", "woodx"); tube([(a, b, .445) for a, b in circle(.176, 50, x, y)], .014, "#F2C14B", "brass", closed=True)           # it stands on a drum
        for i in range(8):
            a = 2 * math.pi * i / 8
            tube([(x + .178 * math.cos(a), y + .178 * math.sin(a), .05), (x + .178 * math.cos(a + .39), y + .178 * math.sin(a + .39), .42)], .006, "#F2C14B", "brass")
        lathe((x, y, .45), [(.120, 0), (.120, .020), (.050, .045), (.022, .07), (.020, .20), (.01, .20)], cream, "shiny")
        r = .185
        ring = lambda q, d: tube([(d, a, b) for a, b in circle(q, 48)], .0065 if q < r else .012, pink if q >= r else cream, "shiny", closed=True)  # noqa: E731
        cage = [ring(r, 0), ring(r, .07), ring(r * .66, -.018), ring(r * .33, -.026), lathe((.075, 0, 0), [(.070, 0), (.078, .03), (.060, .09), (.01, .10)], pink, "shiny", rot=(0, 90, 0))]
        for i in range(12):
            a = 2 * math.pi * i / 12
            cage.append(tube([(-.028, .02 * math.cos(a), .02 * math.sin(a)), (-.022, r * .6 * math.cos(a), r * .6 * math.sin(a)), (0, r * math.cos(a), r * math.sin(a))], .0045, cream, "shiny"))
        cage.append(plate(heart(.045), .010, "#FF2F68", "shiny", (-.040, 0, 0), (0, 0, -90), r=.006))
        self.head = holder("fan", cage)
        self.blades = holder("blades", [plate([(-.018, .02), (-.075, .11), (-.050, .165), (.02, .165), (.045, .10), (.018, .02)], .006, "#FFD1E0", "matt", (.03, 0, 0), (0, 0, -90), r=.003) for _ in range(4)])
        for i, o in enumerate(self.blades.children):
            o.rotation_euler = (math.radians(90) + i * math.pi / 2, 0, math.radians(-90)); o.rotation_mode = "XYZ"
        self.blades.parent = self.head
        self.strips = [bits.Cable(.0075, c, 24) for c in ("#FF2F68", "#FFE066", "#FFFFFF", "#FF7FA6", "#8FE0FF")]
        r_ = np.random.default_rng(15)
        self.petals = [petal(s, c) for s, c in zip(r_.uniform(.022, .040, 84), ["#FF2F68", "#FF6F97", "#FFB3C9", "#E0123F"] * 21)]
        self.law = r_.uniform(0, 1, (84, 6))

    def turn(self, t):
        """How far it has turned away, in degrees."""
        k = min(1, max(0, (t - CUT["AWAY"]) / .70)); k = k * k * (3 - 2 * k)
        return 50 * k + 3 * math.sin(t * 1.3) * (1 - k)

    def way(self, t):
        a = math.radians(self.turn(t))
        return Vector((-math.cos(a), -math.sin(a), 0))

    def blow(self, t, strong, face):
        a, d = math.radians(self.turn(t)), self.way(t)
        at = Vector((Z, 0, 0)) + FAN
        self.head.rotation_mode = "XYZ"
        self.head.location, self.head.rotation_euler = at, (0, 0, a)
        self.blades.rotation_euler = (t * 31, 0, 0)
        side = Vector((-d.y, d.x, 0))
        for i, s in enumerate(self.strips):
            q = 2 * math.pi * i / 5 + .5
            root = at + side * (.16 * math.cos(q)) + Vector((0, 0, .16 * math.sin(q))) + d * .02
            s.lay([root + d * u * .36 + side * (.035 * u * math.sin(t * 17 + i * 2 - u * 7)) + Vector((0, 0, .05 * u * math.sin(t * 21 + i - u * 8) - .05 * u * u)) for u in np.linspace(0, 1, 6)])
        for o, (a0, a1, a2, a3, a4, a5) in zip(self.petals, self.law):
            T = (1.25 + .8 * a0) / strong
            u = (t / T + a1) % 1
            n = math.floor(t / T + a1)
            w = self.way(t - u * T)
            sd = Vector((-w.y, w.x, 0))
            q, r = 2 * math.pi * ((a2 + n * .37) % 1), .15 * math.sqrt(a3)
            far = 2.1 * u * (1 - .15 * u)
            p = at + w * far + sd * (r * math.cos(q) * (1 + 3.2 * u)) + Vector((0, 0, r * math.sin(q) * (1 + 2.6 * u) - .25 * u * u + .05 * math.sin(t * 6 + a4 * 9)))
            if abs(p.x - Z - OZ[0]) < .46:                                 # round his head, not through it
                front = -.36 - .12 * a5
                p.y = min(p.y, front) if a5 < .72 else max(p.y, .44)
            dx, dz = p.x - face.x, p.z - face.z
            if p.y < face.y and (r := math.hypot(dx, dz)) < .30:           # and round his face, as wind does
                f = (.20 + .10 * r / .30) / max(r, .02); p.x, p.z = face.x + dx * f, face.z + dz * f
            p.z = max(p.z, .02)
            bits.put(o, p, (360 * (t * (.6 + a4) + a1), 200 * t * (a5 - .5), 360 * a2), min(1, u * 9, (1 - u) * 9) + .001)


# ------------------------------------------------------------------ where Pip has breakfast

def cushion(at, size, colour, rot=(0, 0, 0)):
    return ball(at, size, colour, "velvet", rot=rot)


def nook():
    """The sunny side of Pip's home: a breakfast table, a sideboard where a cat can look down on everybody, and a bench under a big round window."""
    wall, trim, wood, brass = "#3F8588", "#F3E7D3", "#9A6238", "#C99A3B"
    o = box((X + .6, 1.72, 1.7), (7, .1, 3.6), wall, "plaster", r=0)
    o.data.materials[0] = q = paint(wall, "plaster").copy(); dye = next(n for n in q.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
    box((X + .6, 1.65, .36), (7, .05, .72), "#2F6B70", "plaster", r=.005); box((X + .6, 1.63, .74), (7, .07, .05), trim, "matt", r=.012); box((X + .6, 1.63, .05), (7, .07, .11), trim, "matt", r=.012)
    for i in range(17):
        box((X - 3 + i * .46, -.9, -.03), (.45, 5.6, .06), wood, "woody", r=.006)
    for r, c, z in ((.98, "#E58A63", .008), (.80, "#F4D9B4", .012), (.64, "#E58A63", .016)):
        cyl((X - .5, -.15, z), r, .016, c, "fabric", bevel=.006)
    for r, c, z in ((.62, "#F4D9B4", .008), (.48, "#5FA7A0", .012)):
        cyl((X + 1.6, -.05, z), r, .016, c, "fabric", bevel=.006)
    # the table, and what is for breakfast
    t = bits.table(1.20, .58, TOP); t.location = (X - .50, -.45, 0)
    lathe((X - .86, -.40, TOP), [(.05, 0), (.105, .012), (.118, .022), (.10, .020), (.01, .014)], "#FFF8EA", "shiny")
    for i, (dx, a) in enumerate(((-.03, -8), (.025, 14))):
        box((X - .86 + dx, -.40 + .01 * i, TOP + .034 + .030 * i), (.115, .105, .026), "#C98442", "stone", r=.012, rot=(0, 0, a)); box((X - .86 + dx, -.40 + .01 * i, TOP + .048 + .030 * i), (.090, .082, .010), "#F7DFA8", "matt", r=.005, rot=(0, 0, a))
    lathe((X - 1.00, -.56, TOP), [(.040, 0), (.048, .012), (.048, .090), (.044, .094), (.040, .090), (.01, .086)], "#F1C24B", "shiny"); tube([(X - 1.045, -.56, TOP + .075), (X - 1.082, -.56, TOP + .060), (X - 1.072, -.56, TOP + .025), (X - 1.045, -.56, TOP + .022)], .008, "#F1C24B", "shiny")
    lathe((X + .00, -.30, TOP), [(.045, 0), (.050, .010), (.050, .085), (.040, .100), (.01, .100)], "#E0382F", "shiny"); lathe((X + .00, -.30, TOP + .098), [(.046, 0), (.046, .022), (.01, .024)], "#FFF3DC", "fabric")                # jam
    # a lamp over the table, a shelf, and a calendar
    tube([(X - .95, .75, 2.02), (X - .95, .75, 3.4)], .007, "#2B2F3A"); lathe((X - .95, .75, 1.86), [(.21, 0), (.17, .09), (.06, .16), (.02, .17)], "#E9B23E", "shiny"); ball((X - .95, .75, 1.865), .050, "#FFE3A6", "glow")
    c = (X - 1.02, 1.655, 1.32)
    box(c, (.40, .03, .46), "#FFFDF6", "matt", r=.008); box((c[0], c[1] - .012, c[2] + .170), (.40, .03, .125), "#E0382F", "matt", r=.008)
    text("WED", (c[0], c[1] - .022, c[2] - .045), .145, "#23252E", depth=.002)
    for s in (-1, 1):
        cyl((c[0] + s * .10, c[1] - .035, c[2] + .225), .014, .05, "#9AA7B8", "metal")
    box((X - .12, 1.56, 1.72), (.92, .24, .04), wood, "woodx", r=.01)
    for x, h, w, k in ((-.48, .25, .055, "#D9523F"), (-.42, .29, .05, "#F1C24B"), (-.365, .23, .05, "#F3E7D3")):
        box((X + x, 1.56, 1.74 + h / 2), (w, .17, h), k, "linen", r=.008)
    lathe((X - .16, 1.54, 1.74), [(.05, 0), (.075, .05), (.078, .11), (.06, .13)], "#F6F1E6", "shiny")
    for i in range(9):
        a = i * 2.4
        tube([(X - .16, 1.54, 1.86), (X - .16 + .07 * math.cos(a), 1.54 + .05 * math.sin(a), 2.00 + .02 * (i % 3)), (X - .16 + .16 * math.cos(a), 1.52 + .07 * math.sin(a), 2.02 - .03 * (i % 3))], .016, "#4FA56B", "leafy", taper=(.5, 1.2, .1))
    for i, k in enumerate(("#9CCFC0", "#E58A63")):
        lathe((X + .10 + i * .15, 1.54, 1.74), [(.040, 0), (.055, .09), (.057, .095), (.045, .095)], k, "shiny")
    # the sideboard with the cat's place on it
    b = X + .27
    box((b, 1.36, .44), (.86, .46, .82), "#F1E2C4", "matt", r=.018); box((b, 1.34, .865), (.94, .54, .045), wood, "woodx", r=.012)
    for s in (-1, 1):
        box((b + s * .205, 1.125, .46), (.37, .014, .66), "#FFF3DC", "matt", r=.012); ball((b + s * .055, 1.108, .50), .019, brass, "brass")
    lathe((b, 1.24, .885), [(.24, 0), (.29, .02), (.29, .05), (.22, .070), (.02, .072)], "#E9B23E", "velvet")
    # the window: mountains in the morning
    w, h, r = X + 1.62, 1.58, .76
    sky = cyl((w, 1.655, h), r, .02, "#FFFFFF", rot=(90, 0, 0), bevel=0); sky.data.materials[0] = m = gradient("#F7A888", "#35508C")
    n = m.node_tree.nodes                                                  # a lying disc: what is up for us is its own y
    m.node_tree.links.new(next(q for q in n if q.type == "SEPXYZ").outputs["Y"], next(q for q in n if q.type == "VALTORGB").inputs[0])
    sun = ball((w, 1.640, h), (.13, .006, .13), "#FFFFFF", "glow"); g = paint("#FFE08A", "glow").copy(); sun.data.materials[0] = g
    hills = []
    for (x0, peak, low, k) in ((-.20, .10, -.48, "#9FB6DC"), (.26, .02, -.50, "#8AA3CE"), (-.05, -.22, -.60, "#DCEBFA")):                    # inside the circle
        pts = []
        for u in np.linspace(-.66, .66, 28):
            top = low + (peak - low) * max(0, 1 - abs(u - x0) / (.42 if k != "#DCEBFA" else .9)) ** 1.1 + .012 * math.sin(u * 31)
            pts.append((u, min(top, math.sqrt(max(.72 ** 2 - u * u, 0)))))
        pts += [(u, -math.sqrt(max(.72 ** 2 - u * u, 0))) for u in np.linspace(.66, -.66, 28)]
        o = plate(pts, .004, k, "soft", (w, 1.632 - .004 * (k == "#DCEBFA"), h), r=0)
        o.data.materials[0] = q = paint(k, "soft").copy(); hills.append((q, k))
    tube([(x, 1.62, z) for x, z in circle(r + .01, 80, w, h)], .050, trim, closed=True)
    box((w, 1.62, h), (r * 2, .03, .030), trim, r=.008); box((w, 1.62, h), (.030, .03, r * 2), trim, r=.008)
    # the bench, a blanket, two pillows
    box((w, 1.26, .15), (1.86, .74, .30), "#F1E2C4", "matt", r=.014)
    for i in range(4):
        box((w - .69 + i * .46, .884, .15), (.40, .012, .21), "#FFF3DC", "matt", r=.008)
    box((w, 1.25, .332), (1.90, .80, .085), "#E58A63", "velvet", r=.038)
    cushion((w - .72, 1.46, .55), (.20, .085, .19), "#F1C24B", (-16, 8, 0)); cushion((w + .76, 1.47, .55), (.20, .085, .19), "#5FA7A0", (-16, -8, 0))
    return {"normal": [light((X - 2.1, -2.7, 2.5), 78, "#FFE6C8", 1.3, aim=(X - .2, 0, .8)), light((X + 2.6, -2.4, 1.6), 26, "#BFD8FF", 1.6, aim=(X + .4, .3, .8)),
                       light((X + .9, .9, 2.7), 58, "#FFC27E", .6, aim=(X - .3, 0, .8)), light((X - 1.9, 1.1, 2.3), 40, "#FFB0C8", .6, aim=(X - .4, 0, .9))], "sky": m, "sun": sun, "hills": hills, "dye": [(e, tuple(e.color)) for e in dye]}


locations.SETS["nook"] = (X, nook)


# ------------------------------------------------------------------ where Otto is in love

def pleats(x0, x1, y, z0, z1, colour, seed=0, n=9):
    """A heavy curtain in folds."""
    k = n * 10
    v = [(x0 + (x1 - x0) * i / k, y + .045 * math.sin(2 * math.pi * n * i / k + seed), z) for z in (z0, z1) for i in range(k + 1)]
    me = bpy.data.meshes.new("curtain"); me.from_pydata(v, [], [(i, i + 1, k + 2 + i, k + 1 + i) for i in range(k)])
    return add(me, colour, "velvet", name="curtain")


def wooing():
    """A very small theatre for a very large feeling."""
    box((Z, 1.60, 1.6), (6, .1, 3.8), "#5B1F4E", "plaster", r=0)
    for i in range(15):
        box((Z - 3 + i * .43, -.4, -.03), (.42, 4.6, .06), "#A8643A", "woody", r=.006)
    for r, c, z in ((.98, "#FFD1E0", .008), (.90, "#FF7FA6", .012)):
        cyl((Z + .05, -.02, z), r, .016, c, "fabric", bevel=.006)
    for s in (-1, 1):
        a, b = Z + .05 + s * .92, Z + .05 + s * 2.3
        pleats(min(a, b), max(a, b), .72, 0, 3.0, "#D01846", s)
        tube([(Z + .05 + s * (.92 + .05 * math.cos(q)), .64, 1.02 + .02 * math.sin(q)) for q in (0, 1.5, 3)], .012, "#F2C14B", "brass")
    for i in range(-3, 4):                                                 # the top, in swags
        x = Z + .05 + i * .56
        v = [(x + .30 * math.cos(q), .60, 2.34 - .26 * math.sin(q)) for q in np.linspace(0, math.pi, 20)]
        plate([(.30 * math.cos(q), -.26 * math.sin(q)) for q in np.linspace(0, math.pi, 20)] + [(-.30, .60), (.30, .60)], .03, "#E0244F", "velvet", (x, .62, 2.34), r=.012)
        tube(v, .016, "#F2C14B", "brass", smooth=False)
    g = paint("#FFC6D8", "glow").copy()
    bulbs = [ball((x, .98, z), .042, "#FFC6D8", "glow") for x, z in heart(.84, 30, Z + .05, 1.24)]
    for o in bulbs:
        o.data.materials[0] = g
    plate(heart(.76, 60), .03, "#FF6F9C", "matt", (Z + .05, 1.06, 1.24), r=.01)
    r = np.random.default_rng(4)
    for i in range(70):                                                    # petals that already had their turn
        x, y = Z + r.uniform(-1.3, .75), r.uniform(-.85, .55)
        o = petal(r.uniform(.020, .032), ["#FF2F68", "#FF6F97", "#FFB3C9", "#E0123F"][i % 4]); o.location, o.rotation_euler = (x, y, .030), (math.radians(90 + r.uniform(-16, 16)), 0, r.uniform(0, 6.3))
    return {"normal": [light((Z - 1.7, -2.7, 2.4), 74, "#FFDCC8", 1.2, aim=(Z, 0, .8)), light((Z + 2.2, -2.3, 1.4), 26, "#FFB6DC", 1.6, aim=(Z, 0, .8)),
                       light((Z + 1.1, .50, 2.5), 70, "#FF9AC0", .5, aim=(Z - .2, 0, .9)), light((Z - 1.3, .50, 2.4), 54, "#C9A0FF", .5, aim=(Z - .2, 0, .9))], "bulbs": g}


locations.SETS["wooing"] = (Z, wooing)


def things():
    def at_home():
        r = np.random.default_rng(3)
        hearts = [paper_heart(s, c) for s, c in zip(r.uniform(.034, .070, 46), ["#FF2F68", "#FF7FA6", "#FFB9CE", "#FF2F68", "#E0123F"] * 10)]
        toast = holder("toast", [box((0, 0, 0), (.150, .030, .140), "#C98442", "stone", r=.014), box((0, -.010, 0), (.118, .022, .110), "#D92B4B", "shiny", r=.010)])
        blush = [ball((0, 0, -9), (.050, .007, .032), "#FF6F8E", "matt") for _ in range(2)]
        m = paint("#FF6F8E", "matt").copy(); m.name = "blush"
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        for o in blush:
            o.data.materials[0] = m
        return dict(hearts=hearts, law=r.uniform(0, 1, (46, 8)), bill=Scroll(), toast=toast, blush=blush, red=b.inputs["Alpha"],
                    dawn=light((X + 2.95, -.55, 2.35), 0, "#FFB65E", .7, aim=(X + 1.6, 1.0, .9)), rim=light((X + .55, 1.25, 2.2), 0, "#FFC070", .4, aim=(X + 1.6, 1.0, 1.0)), front=light((X + .7, -1.9, 1.7), 0, "#FFD9B0", 1.2, aim=(X + 1.6, 1.0, .9)))

    def at_his():
        r, loose = rose()
        return dict(fan=Breeze(), shades=shades(), rose=r, loose=loose, bill2=Scroll(), stuck=[petal(.030, "#FF2F68"), petal(.026, "#FFB3C9")])
    return {"nook": at_home, "wooing": at_his}


# ------------------------------------------------------------------ what moves

def ease(t, a, b):
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def steer(x, arm, pts, k=1.0, under=((0, 0, -1), (0, -1, 0)), wave=(0, 0, 0)):
    """Lay one of Otto's arms along a path of this episode; k 0 leaves it where show.py put it."""
    if k <= .001:
        return
    p = rig.resample(pts, rig.CH) + np.linspace(0, 1, rig.CH + 1)[:, None] ** 2 * np.array(wave)
    if k < 1:
        old = x.tip.get(arm)
        p = (rig.resample(rig.curl(int(arm[3])), rig.CH) if old is None else old) * (1 - k) + p * k
    x.tip[arm] = x.reach(arm, p, under=under)


def stay(x, k):
    """Oz leans, and his arms do not: only their roots go with his body, the rest stays where it lies on the floor."""
    bpy.context.view_layer.update()
    back = np.array((x.b["body"].matrix @ x.rest["body"].inverted()).inverted())
    for arm in sorted({b[:4] for b in x.rest if b.startswith("arm")}):
        bones = [f"{arm}.{j}" for j in range(rig.CH)]
        old = [x.rest[b] @ x.b[b].matrix_basis for b in bones]
        p = np.array([m.translation for m in old] + [old[-1] @ Vector((0, x.b[bones[-1]].bone.length, 0))])
        w = np.clip(np.arange(len(p)) / 7, 0, 1); w = (w * w * (3 - 2 * w) * k)[:, None]
        p = p * (1 - w) + (p @ back[:3, :3].T + back[:3, 3]) * w
        for j, b in enumerate(bones):
            d = p[j + 1] - p[j]; size = np.linalg.norm(d); d = d / size
            z = np.array(old[j].col[2][:3]); z = z - d * (z @ d); z = z / np.linalg.norm(z); q = np.cross(d, z)
            m = Matrix([[q[i], d[i] * size / x.b[b].bone.length, z[i], p[j][i]] for i in range(3)] + [[0, 0, 0, 1]])
            x.b[b].matrix_basis = x.rest[b].inverted() @ m


def wing(x, side, to, k=1.0, drop=.05):
    """One of Pip's wings to a point in the world; k 0 leaves it where show.py put it."""
    s = 1 if side == "L" else -1
    a, b = np.array((s * .262, -.015, .625)), np.array(x.arm.matrix_basis.inverted() @ Vector(to))
    p = np.array([a, a * .5 + b * .5 + (s * .035, -.02, -drop), b])
    x.tip[side] = x.reach(f"wing.{side}", x.tip[side] * (1 - k) + rig.resample(p, 3) * k, under=(-1, .2, 0) if s > 0 else (1, 0, 0))


def mix(a, b, k):
    """Between two tables of lights: power and colour."""
    def tone(c, d):
        v = np.clip(np.array(lin(c)) * (1 - k) + np.array(lin(d)) * k, 0, 1)
        v = np.where(v <= .0031308, 12.92 * v, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055)
        return "#" + "".join(f"{round(255 * float(q)):02x}" for q in v)
    return [(p * (1 - k) + q * k, tone(c, d)) for (p, c), (q, d) in zip(a, b)]


def hearts(t, th, G):
    """They float out of the telephone and stay in the air as long as Pip believes in them. Then they are only paper."""
    home = Vector((X - .50, -.40, 0))
    for i, (o, a) in enumerate(zip(th["hearts"], th["law"])):
        born = G.HEARTS + (.02 + .045 * i if i < 20 else 2.6 + .10 * (i - 20))
        if t < born:
            bits.away(o); continue
        d = t - born
        src = Vector((X - .16, -.44, TOP + .13)) if t < G.HOPE or born < G.HOPE else Vector((X - .50, -.38, .62))
        ang = math.radians(8 + 164 * ((i * .618) % 1))                     # an arch round Pip's head
        rad = .60 + .55 * a[0]
        goal = Vector((X - .50 + rad * math.cos(ang) * .95, -.10 + .75 * a[1] - .25 * (a[2] > .6), .84 + rad * math.sin(ang) * .95))
        mid = abs(goal.x - home.x) < .64
        if mid:                                                            # behind the head, never in front of a face
            goal.y = .52 + .30 * a[1]; goal.z = max(goal.z, 1.32)
        if -1.20 < goal.x - X < -.60 and .92 < goal.z < 1.45:                            # nor in front of the calendar
            goal.z += .52
        if -.12 < goal.x - X < .52 and goal.z < 1.62:                      # nor in front of the cat
            goal.z += .50
        k, up = (1 - math.exp(-2.2 * max(0, d - .16))), 1 - math.exp(-4.2 * d)
        far = min(1, max(0, (X - .30 - goal.x) / .4))                      # those on the other side fly over Pip
        p = Vector((src.x + (goal.x - src.x) * k, src.y + (goal.y - src.y) * up, src.z + (goal.z - src.z) * up + .62 * far * math.sin(math.pi * min(1, k * 1.02)) * (1.9 - goal.z)))
        p += Vector((.05 * math.sin(t * 1.3 + a[3] * 6.3) * k, .03 * math.sin(t * 1.1 + a[4] * 6), .045 * math.sin(t * 1.7 + a[5] * 6.3) * k))
        rot = np.array((10 * math.sin(t * 1.4 + a[3] * 6), 22 * math.sin(t * 1.5 + a[4] * 6.3), 60 * math.sin(t * .9 + a[6] * 6.3)))
        size = pop(t, born, .28)
        if t > G.DROP:
            late = .02 + .22 * a[7]
            s = (t - G.DROP - late) / (.62 + .24 * a[0])
            on_table = .30 < abs(goal.x - home.x) < .62 and i % 3 and goal.y < .45
            rest = Vector((home.x + math.copysign(.36 + .22 * a[3], goal.x - home.x), -.45 + .40 * (a[1] - .5), TOP + .012)) if on_table else Vector((X - .50 + 2.3 * (a[3] - .5), -1.35 + .50 * a[4] if not mid else .60 + .35 * a[4], .030))
            flat = np.array((-90 + 8 * (a[5] - .5), 8 * (a[6] - .5), 360 * a[2]))
            if s > 0:
                s = min(1, s); h = s ** 1.5; sway = math.sin(math.pi * s) * math.sin(s * 9 + a[3] * 6)
                q = p.lerp(rest, s); q.z = p.z + (rest.z - p.z) * h; q.x += .12 * sway
                p, rot = q, rot * (1 - h) + flat * h + np.array((0, 40 * sway, 0))
        bits.put(o, p, rot, max(size, .001))


def act(t, c, show):
    G, th = type("G", (), CUT), show.th
    if show.place == "nook":
        at_breakfast(t, G, th, show)
    else:
        on_stage(t, G, th, show)


def at_breakfast(t, G, th, show):
    pip, miso, L = show.x["pip"], show.x["miso"], show.lights["nook"]
    S, E = show.S, show.E
    # ---------------------------------------- the light: a rosy morning, a grey moment, and then the sun comes up
    grey, gold = ease(t, G.DROP + .10, G.DROP + .95), ease(t, G.COMES + .5, E("h2"))
    LIGHT["ep15"]["nook"][:] = mix(mix(MORNING, GREY, grey), GOLD, gold)
    LIGHT["ep15"]["sky"]["nook"] = ("#8FA6C8" if gold < .01 else "#A89A9C", .28 - .06 * grey + .03 * gold)
    ramp = next(n for n in L["sky"].node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
    low = lin("#F7A888") * (1 - grey) + (lin("#A9B8D4") * (1 - gold) + lin("#FFB81C") * gold) * grey
    high = lin("#5C86C4") * (1 - grey) + (lin("#5A719E") * (1 - gold) + lin("#F26A48") * gold) * grey
    ramp[0].color, ramp[1].color = (*low, 1), (*high, 1)
    next(n for n in L["sky"].node_tree.nodes if n.type == "EMISSION").inputs[1].default_value = 1.0 + .30 * gold
    for (m, cold), warm in zip(L["hills"], ("#D98A86", "#C47486", "#FFD9B8")):
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        v = (*(lin(cold) * (1 - gold) + lin(warm) * gold), 1); b.inputs["Base Color"].default_value = v; b.inputs["Emission Color"].default_value = v
    for e, (r, g, b, _) in L["dye"]:                                       # yellow light would make a teal wall green
        e.color = (r * (1 + .10 * gold), g * (1 - .26 * gold), b * (1 + .10 * gold), 1)
    L["sun"].location = (X + 1.62 - .06, 1.640, 1.58 - .62 + (.66 * ease(t, G.COMES + .2, G.FREE) + .06 * ease(t, G.FREE, G.FANS)))
    at_window = t >= G.ALONE
    if at_window:                                                          # sad, but not sleepy
        pip.face(lids=float(show.a["pip"].get("mood", t)[0]) + 4 * (1 - ease(t, E("h2") - .2, E("h2") + .3)), worry=float(show.a["pip"].get("mood", t)[1]) + 5 * (1 - gold))
    th["dawn"].data.energy = (6 + 58 * gold) * at_window; th["rim"].data.energy = (5 + 46 * gold) * at_window; th["front"].data.energy = (13 + 15 * gold) * at_window
    th["front"].data.color = lin("#C4D2F2") * (1 - gold) + lin("#FFD9B0") * gold
    # ---------------------------------------- paper hearts
    hearts(t, th, G)
    # ---------------------------------------- the telephone
    ph, shine = th["pip_phone"], th["shine"]
    shine.location = (0, 0, -9)
    if t < G.HOPE:
        buzz = math.sin(t * 60) * .003 * (t < G.HEARTS + .5)
        bits.put(ph, (X - .10 + buzz, -.44, TOP + .118), (-12, 0, -48), 1.35); shine.location = (X - .20, -.56, TOP + .16)
    elif t < G.MUCH:                                                       # held very carefully
        hold(ph, pip, (0, -.395 + .004 * math.sin(t * 2), .425), (24, 3 * math.sin(t * 1.6), 180)); ph.scale = (1.4,) * 3
        for side, s in (("L", 1), ("R", -1)):
            pip.reach(f"wing.{side}", np.array([(s * .262, -.015, .625), (s * .305, -.215, .470), (s * .065, -.400, .400)]), under=(-s, .2, 0))
        g = ph.matrix_basis.to_translation(); shine.location = (g[0], g[1] + .06, g[2] + .10)
    elif t < G.ALONE:
        bits.put(ph, (X - .50, -.245, TOP + .014), (-90, 0, 4), 1.35)
    else:                                                                  # next to Pip, its light turned down
        bits.put(ph, (X + 2.34, 1.05, .386), (90, 0, 24), 1.3)
    # ---------------------------------------- breakfast stops halfway
    if t < G.TUESDAY:
        k = ease(t, G.HEARTS + .5, G.HEARTS + 1.1)
        wing(pip, "R", Vector((X - .66, -.28, .66 - .05 * k)), 1)
        bits.put(th["toast"], (X - .645, -.335, .690 - .05 * k), (-14, 10, 16), 1.0)
    else:
        bits.away(th["toast"])
    # ---------------------------------------- the bill comes out of the same place as the hearts
    if G.PAPER <= t < G.ALONE:
        out = LONG * (.02 + .98 * ease(t, G.PAPER + .08, G.PAPER + .88))
        y0, edge = -.245, -.752
        path = [(X - .50, y0, TOP + .024), (X - .50, y0 - .012, TOP + .075), (X - .50, y0 - .045, TOP + .105), (X - .50, y0 - .085, TOP + .085), (X - .50, y0 - .115, TOP + .030), (X - .50, y0 - .15, TOP + .010), (X - .50, edge + .015, TOP + .009), (X - .50, edge - .008, TOP - .010),
                (X - .50, edge - .012, .12), (X - .50, edge - .04, .045), (X - .50, edge - .11, .022), (X - .47, edge - .60, .022), (X - .46, edge - .75, .05), (X - .46, edge - .78, .11), (X - .46, edge - .73, .13)]
        th["bill"].lay(rig.spline([np.array(q, float) for q in path], 160), out, (1, 0, 0), .006 * (1 - ease(t, G.PAPER + .8, G.PAPER + 1.3)), t)
    else:
        th["bill"].lay([(0, 0, -9), (0, 0, -9.1)], .1)
    if G.READ <= t < G.EACH:                                               # two wings hold it flat
        for side, s in (("L", 1), ("R", -1)):
            wing(pip, side, (X - .50 + s * .205, -.405 + .006 * math.sin(t * 3 + s), TOP + .050), 1, drop=-.02)
    # ---------------------------------------- at the window
    if at_window:
        press = ease(t, G.TOUCH - .06, G.TOUCH + .14)
        knock = press * math.exp(-max(0, t - G.TOUCH) * 3.2) * math.sin(max(0, t - G.TOUCH) * 10)
        lean = -3.0 * ease(t, E("h2"), G.SIT + .9) - 1.5 * ease(t, G.FREE, G.REST + .8)
        pip.place((X + SEAT[0], SEAT[1], .375), SEAT[2])
        pip.turn("body", 2 + 1.0 * math.sin(t * 1.3), 5.5 * knock + lean, 0)
        pip.squash(.965 + .010 * math.sin(t * 2.0))
        for s, side in ((1, "L"), (-1, "R")):                              # legs over the edge
            pip.turn(f"foot.{side}", -58 + 5 * math.sin(t * 1.9 + s), 0, 0, shift=(0, -.045, .035))
            pip.reach(f"wing.{side}", np.array([(s * .262, -.015, .625), (s * .285, -.190, .450), (s * .075, -.365, .350 + .012 * s + .006 * math.sin(t * 2))]), under=(-s, .2, 0))
        if t < G.PART:
            stroll(t, G, miso)
        else:
            miso.place((X + SIDE[0], SIDE[1], SIDE[2]), SIDE[3], .86)
            snug = ease(t, E("h2"), G.FREE + .4)
            miso.turn("body", 0, 3.0 + .8 * snug, 0, scale=(1, 1, 1 + .010 * math.sin(t * 2)))
        if t >= G.HOP:                                               # and a tail says the rest
            k = ease(t, G.REST + .25, G.REST + 1.25)
            a = np.array([(.10, .24, .10), (.20, .26, .06), (.30, .20, .05), (.36, .05, .05), (.34, -.12, .05), (.28, -.22, .06), (.20, -.27, .07)])
            b = np.array([(.10, .24, .10), (.25, .14, .06), (.31, -.10, .08), (.36, -.32, .12), (.52, -.47, .17), (.68, -.49, .21), (.82, -.43, .26)])
            n = np.linspace(0, 1, 7)[:, None]
            miso.reach("tail", a * (1 - k) + b * k + n * np.array((0, 0, .025 * math.sin(t * 2.2))))

    bpy.context.view_layer.update()
    # ---------------------------------------- warm cheeks, as long as it lasts
    th["red"].default_value = .40 * ease(t, G.HEARTS + .35, G.HEARTS + .9) * (1 - .8 * ease(t, G.EACH, G.DROP)) * (1 - ease(t, G.DROP, G.DROP + .5)) + .26 * ease(t, E("h2"), G.FREE)
    for s, o in zip((-1, 1), th["blush"]):
        bits.on(pip, "head", (s * .200, -.226, .775), (0, 0, s * 38), o)

def stroll(t, G, miso):
    """She walks over as if she had something to do there, jumps up, and sits down very close."""
    a, b, c = Vector((.50, .52, 0)), Vector((1.16, .62, 0)), Vector((SIDE[0] - .05, SIDE[1], SIDE[2]))
    go = min(1, max(0, (t - G.COMES) / (G.HOP - G.COMES)))
    step = t * 11
    if t < G.HOP:
        p, turn, amp = a.lerp(b, go), 52, 1.0
    else:
        k = min(1, (t - G.HOP) / .40)
        p = b.lerp(c, k); p.z = c.z * ease(k, 0, .75) + .22 * math.sin(math.pi * k)
        turn, amp = 52 + (SIDE[3] - 52) * ease(t, G.HOP + .10, G.TOUCH), 0.0
        p.x += .05 * ease(t, G.TOUCH - .16, G.TOUCH + .05)
    miso.place((X + p.x, p.y, p.z + .030 * abs(math.sin(step)) * amp), turn, .86)
    land = math.exp(-max(0, t - G.HOP - .40) * 7) * (t > G.HOP + .40)
    miso.turn("body", (12 + 4 * math.sin(step * 2)) * amp, 5 * math.sin(step) * amp + 3.0 * ease(t, G.TOUCH - .1, G.TOUCH + .2), 0, scale=(1, 1, 1 - .07 * land))
    for s, side in ((1, "L"), (-1, "R")):
        q = math.sin(step + (s > 0) * math.pi)
        rest = np.array([(s * .090, -.115, .42), (s * .086, -.150, .27), (s * .082, -.185, .12), (s * .082, -.235, .035)])
        miso.reach(f"leg.{side}", rest + np.array([[0], [.3], [.7], [1]]) * np.array((0, -.10 * q, .07 * max(0, q))) * amp, under=((0, 1, 0), (0, 1, .01)))
    if amp:                                                                # a cat on her way carries her tail high
        miso.reach("tail", [(.0, .24, .12), (.0, .36, .20), (.0, .42, .36), (.02, .43, .54), (.04 + .03 * math.sin(step * .5), .42, .72), (.09, .40, .88), (.16, .38, .96)])


def on_stage(t, G, th, show):
    x, L = show.x["otto"], show.lights["wooing"]
    S, E = show.S, show.E
    fan, last = th["fan"], t >= G.FANS
    
    b = next(n for n in L["bulbs"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Strength"].default_value = (1.5 + .5 * math.sin(t * 5)) if not last else .35
    LIGHT["ep15"]["wooing"][:] = [(74, "#FFDCC8"), (26, "#FFB6DC"), (70, "#FF9AC0"), (54, "#C9A0FF")] if not last else [(58, "#FFDCC8"), (22, "#D9B6FF"), (46, "#FF9AC0"), (50, "#A79AFF")]
    # ---------------------------------------- he leans over to stay in its wind
    if last:
        d = t - G.LEAN
        s = 0 if d <= 0 else 1 - math.exp(-5.2 * d) * (math.cos(5.2 * d) + math.sin(5.2 * d))
        k = show.a["otto"]
        if d > 0:                                                          # most of it with his neck, so that his feet stay on the floor
            x.turn("head", float(k.get("nod", t)) + .8 * math.sin(t * 1.1 + 2), float(k.get("tilt", t)) + 1.2 * math.sin(t * .9 + 2) + 15 * s, float(k.get("yaw", t)))
        x.turn("body", 6 * s, (19 + 1.2 * math.sin(t * 2)) * s + 1.5 * math.sin(t * 2.1), 0)
        x.turn("bulb", 0, 7 * s + 2 * math.sin(t * 2.1 - .8) + 1.5 * math.sin(t * 13) * (s > .5), 0)
        if d > 0:
            stay(x, ease(d, 0, .25))
        x.face(blink=max(float(x.arm["blink"]), ease(t, G.LEAN + .45, G.LEAN + .62) * (1 - ease(t, G.LEAN + 1.42, G.LEAN + 1.56))))           # so good
        bpy.context.view_layer.update()                                    # the glasses and the petals go with him
    fan.blow(t, 1.25 if not last else .85, bits.on(x, "head", (0, -.20, .68)))
    # ---------------------------------------- the glasses
    slip = ease(t, G.BILL - .05, G.BILL + .12) * (G.MUCH <= t < G.PAPER)
    if last:
        bits.on(x, "bulb", (0, wardrobe.front(0, .905) - .030, .900), (-17, 0, 0), th["shades"])
    else:
        bits.on(x, "head", (0, -.300 - .018 * slip, .706 - .150 * slip), (-3 + 12 * slip, 0, 0), th["shades"])
    # ---------------------------------------- his telephone
    ph, rose_, bill = th["otto_phone"], th["rose"], th["bill2"]
    bill.lay([(0, 0, -9), (0, 0, -9.1)], .1)
    if t < G.MUCH:
        hold(ph, x, x.tip["arm6"][-3] + np.array((.030, -.045, .03)), (0, 14, 52)); ph.scale = (1.3,) * 3
    elif t < G.PAPER:
        k = ease(t, G.BILL - .18, G.BILL + .04)
        near = np.array((-.40, -.40, .62)) * (1 - k) + np.array((-.36, -.55, .36)) * k
        steer(x, "arm6", [(-.12, -.05, .44), (-.34, -.20, .30), (-.50, -.38, .32), (-.46, -.50, .40), tuple(near + (-.03, .02, -.07))], 1)
        hold(ph, x, near, (-28 * k, 8 * (1 - k) + 24 * k, 20 * (1 - k))); ph.scale = (1.55,) * 3
        if t > G.BILL - .12:                                               # it goes in on his side
            f = ease(t, G.BILL - .10, G.BILL + .16)
            pull = .10 + .55 * max(0, t - G.BILL - .12)
            hand = np.array((.60, -.42, .55 + .03 * math.sin(t * 9))) * f + np.array((.30, -.20, .35)) * (1 - f)
            steer(x, "arm1", [(.12, -.05, .44), (.38, -.20, .36), (.60, -.30, .36), (.66, -.38, .46), tuple(hand + (.02, .03, .0))], f)
            m = lambda p: tuple(x.arm.matrix_basis @ Vector(p))  # noqa: E731
            path = [m(near + (.03, -.01, .06)), m(near + (.12, -.02, .14)), m((near + hand) / 2 + (0, -.06, -.05)), m(hand + (-.02, -.03, .04)), m(hand + (.10, -.02, -.10)), m(hand + (.15, .0, -.45)), m((.52, -.52, .04)), m((.70, -.62, .03)), m((1.15, -.60, .03))]
            bill.lay(rig.spline([np.array(q, float) for q in path], 160), .0 if f >= 1 else 0.0, (.55, -.80, 0), .0, t, inside=False)
            bill.o.scale = (1, 1, 1)
            _ = pull
    else:
        ph.location = (0, 0, -9)
    # ---------------------------------------- a rose that this wind is too much for
    if t < G.MUCH or last:
        tip = x.tip["arm1"]
        d = tip[-1] - tip[-4]; d = d / max(np.linalg.norm(d), 1e-6)
        at = tip[-2] + np.array((0, -.035, .10))
        hold(rose_, x, at, (0, 12 + 30 * float(d[0]), 0)); rose_.scale = (1.35,) * 3
        if t > G.AWAY + .42:
            m = Vector(x.arm.matrix_basis @ Vector((.52, -.60, .78))); q = min(1, (t - G.AWAY - .42) / .36)
            bits.put(rose_, m.lerp(Vector((Z + .30, -.66, .035)), q * q) if q < 1 else (Z + .30, -.66, .035), (0, 12 + 84 * q, 14 * q), 1.35)
        for i, o in enumerate(th["loose"]):
            gone = G.WEDNESDAY + .35 + .10 * i
            o.hide_render = bool(t > gone or last)
    else:
        bits.away(rose_)
    # ---------------------------------------- petals that stay on him
    for i, (o, (px, pz, a)) in enumerate(zip(th["stuck"], ((.06, .985, 30), (-.13, .90, -50)))):
        start = (S("a1", .2), G.WEDNESDAY - .1)[i] if not last else (G.LEAN + .55, G.LEAN + 1.0)[i]
        if t < start:
            bits.away(o)
        else:
            bits.on(x, "head", (px, wardrobe.front(px, pz) - .012, pz), (0, a + 8 * math.sin(t * 15 + i), 0), o)


_ = hold, stage
