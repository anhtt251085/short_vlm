"""Interiors that look designed: panelled walls, oak and marble, brass, tall windows, and hidden light.

Used by sets.py, which holds the camera. Units are metres. The back wall stands at y = BACK, the camera at y = -4.2 looks at
z = 1.35, and the picture shows the room from the floor up to the ceiling at 3.72. People stand in front, so what matters
is beside them and above their heads. Every set has three depths: something near, the furniture, and the wall or the view.
"""

import math

import bmesh
import bpy
import numpy as np

from kit import add, ball, box, circle, cyl, gradient, lathe, light, plate, rand, rounded, sheet, text, tube

BACK, TOP = 1.1, 3.72
OAK, WALNUT, BRASS, IVORY, INK = "#B98A5C", "#6A432B", "#D9A94E", "#EFE6D8", "#1E2630"
LEAF = "#3F7A4A"
state = dict(night=False)


def night():
    return state["night"]


def glow(at, size, colour="#FFD9A0", rot=(0, 0, 0)):
    return box(at, size, colour, "glow", r=0, rot=rot)


# ------------------------------------------------------------------ the shell of a room

def floor(kind=OAK, finish="woody", y0=-4.4, y1=BACK):
    if finish == "woody":                                              # long boards, each with its own grain
        g, w = rand("floor", kind), .17
        for i in range(-16, 17):
            y = y0 - g.uniform(0, 1.2)
            while y < y1:
                n = g.uniform(1.1, 2.0)
                b = min(y + n, y1)
                if b > y0:
                    box((i * w, (y + b) / 2, -.02), (w - .004, b - y - .004, .04), kind, "woody", r=.002)
                y += n
        box((0, -1.6, -.05), (6, 6, .02), "#2B1C12", r=0)
    else:
        s = 1.2 if finish == "marble" else .8
        for i in range(-3, 4):
            for j in range(8):
                box((i * s, y1 - s * (j + .5), -.02), (s - .006, s - .006, .04), kind, finish, r=.002)
        box((0, -1.6, -.05), (6, 6, .02), "#8A8178", r=0)


def shell(wall, finish="plaster", ceiling="#F4EEE4", side=2.25, cove="#FFD49A", back=True, trim=None):
    """Walls, a ceiling with a lowered edge, and light hidden behind that edge."""
    if back:
        box((0, BACK + .06, 1.9), (2 * side + .3, .12, 3.9), wall, finish, r=0)
        box((0, BACK - .02, .07), (2 * side, .04, .14), trim or ceiling, r=.008)
    for s in (-1, 1):
        box((s * (side + .06), -1.6, 1.9), (.12, 5.6, 3.9), wall, finish, r=0)
    box((0, -1.6, TOP + .22), (6, 5.8, .08), ceiling, r=0)
    box((0, BACK - .02 - .42 - .6, TOP + .02), (2 * side, .02, .30), ceiling, r=0)
    box((0, -2.6, TOP), (2 * side, 4.0, .10), ceiling, r=.01)
    glow((0, BACK - .10, TOP + .08), (2 * side, .06, .03), cove)
    light((0, BACK - .35, TOP + .02), 26 if night() else 15, cove, 1.6, aim=(0, BACK + .2, 1.8))


def moulding(x, z, w, h, colour, y=None, t=.028):
    """A picture-frame moulding on a panelled wall."""
    y = BACK if y is None else y
    for a, b, p, q in ((x - w / 2, z, t, h), (x + w / 2, z, t, h), (x, z + h / 2, w + t, t), (x, z - h / 2, w + t, t)):
        box((a, y - .012, b), (p, .03, q), colour, r=.009)


def panelled(colour, xs=(-1.72, -.58, .58, 1.72), w=1.0, dado=.95):
    for x in xs:
        moulding(x, (dado + .14 + 3.38) / 2, w, 3.38 - dado - .14, colour)
        moulding(x, (.24 + dado - .1) / 2, w, dado - .34, colour)
    box((0, BACK - .02, dado), (4.6, .05, .045), colour, r=.012)
    box((0, BACK - .03, 3.52), (4.6, .07, .06), colour, r=.02)


def slats(x0, x1, z0=0, z1=3.6, y=None, colour=WALNUT, step=.075, lit=False):
    y = BACK if y is None else y
    box(((x0 + x1) / 2, y - .005, (z0 + z1) / 2), (x1 - x0, .02, z1 - z0), "#23170F", r=0)
    for x in np.arange(x0 + step / 2, x1, step):
        box((x, y - .035, (z0 + z1) / 2), (step * .56, .05, z1 - z0), colour, "wood", r=.005)
    if lit:
        for x in (x0 - .02, x1 + .02):
            glow((x, y - .02, (z0 + z1) / 2), (.018, .02, z1 - z0), "#FFC988")


def niche(x, z, w, h, inside="#D9C3A0", y=None, shelves=0, arch=True, edge=BRASS):
    """A recess with an arched top, warm light, and shelves. Shallow: it sits on the wall like a lit alcove."""
    y = BACK if y is None else y
    r = w / 2 if arch else .02
    out = [(-w / 2, -h / 2), (w / 2, -h / 2)] + ([(r * math.cos(a), h / 2 - r + r * math.sin(a)) for a in np.linspace(0, math.pi, 30)] if arch else [(w / 2, h / 2), (-w / 2, h / 2)])
    k = 1 + .07 / w
    plate([(a * k, b * (1 + .07 / h)) for a, b in out], .03, edge, "brass", at=(x, y - .01, z), r=.004)
    plate(out, .012, inside, "plaster", at=(x, y - .034, z), r=0)
    zs = [z - h / 2 + (i + 1) * (h - (r if arch else 0)) / (shelves + 1) for i in range(shelves)] if shelves else []
    for q in zs:
        box((x, y - .13, q), (w - .02, .2, .03), OAK, "woodx", r=.006)
        glow((x, y - .06, q - .02), (w - .08, .012, .008), "#FFCE8E")
        light((x, y - .16, q - .06), 1.3, "#FFC988", .06)
    light((x, y - .24, z + h / 2 - r * .5), 3.2, "#FFC988", .08)
    return [z - h / 2 + .01] + [q + .016 for q in zs]


def skyline(kind="city", y=7.5):
    """What the windows look out on."""
    n = night()
    me = bpy.data.meshes.new("sky")
    me.from_pydata([(-14, 14, -4), (14, 14, -4), (14, 14, 12), (-14, 14, 12)], [], [(0, 1, 2, 3)])
    me.materials.append(gradient(*(("#3A4478", "#0C1230") if n else ("#FFC98C", "#3F97E6"))))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("sky", me))
    g = rand("city")
    if kind == "city":
        for row, k in enumerate((1.0, .8, .55)):
            for i in range(15):
                w, h = g.uniform(.7, 1.3), g.uniform(2.2, 6.2) * k + .3
                yy = (13, 10, 7.4)[row] + .3 * (i % 2)                   # neighbours never share one surface
                x = -8 + i * 1.15 + g.uniform(-.2, .2)
                c = [("#232C55", "#1C2448", "#151B39") if n else ("#C9D3E2", "#A9BACF", "#8BA0BB")][0][row]
                box((x, yy, h / 2 - 1.4), (w, .6, h), c, "matt", r=.02)
                for q in range(int(h * 5)):
                    for p in range(4):
                        if g.random() < (.42 if n else .9):
                            box((x + (p - 1.5) * w * .22, yy - .31, -1.2 + q * .2), (w * .12, .01, .10), g.choice(["#FFD27F", "#FFE7B4", "#9CC6FF"]) if n else "#E9F3FB", "lit" if n else "shiny", r=0)
        box((0, 9, -1.6), (30, 14, .1), "#2A3560" if n else "#9FB0BF", r=0)
    else:
        box((0, 7, -.06), (30, 12, .1), "#2C4A3A" if n else "#8DB56A", r=0)
        for i in range(9):
            tree((-4.4 + i * 1.1 + g.uniform(-.3, .3), g.uniform(6, 11), 0), g.uniform(3.0, 4.6), "#2F5B3F" if n else str(g.choice(["#6FA552", "#8CBB5E", "#5B9350"])))


def glazing(x, w, z0=.12, z1=3.3, cols=2, rows=3, frame="#23272B", y=None):
    """A tall window with thin metal bars. There must be no wall behind it (see walls_with)."""
    y = BACK if y is None else y
    for i in range(cols + 1):
        box((x - w / 2 + i * w / cols, y, (z0 + z1) / 2), (.035 if 0 < i < cols else .06, .06, z1 - z0), frame, "metal", r=.004)
    for i in range(rows + 1):
        box((x, y, z0 + i * (z1 - z0) / rows), (w + .06, .052, .035 if 0 < i < rows else .06), frame, "metal", r=.004)


def walls_with(openings, colour, finish="plaster", z0=.12, z1=3.3, side=2.25):
    """The back wall, open where the windows are: [(middle, width)]."""
    x = -side - .1
    for m, w in sorted(openings):
        if m - w / 2 - x > .01:
            box(((x + m - w / 2) / 2, BACK + .06, 1.9), (m - w / 2 - x, .12, 3.9), colour, finish, r=0)
        box((m, BACK + .06, (z1 + 3.85) / 2), (w, .12, 3.85 - z1), colour, finish, r=0); box((m, BACK + .06, z0 / 2 - .02), (w, .12, z0 + .04), colour, finish, r=0)
        x = m + w / 2
    if side + .1 - x > .01:
        box(((x + side + .1) / 2, BACK + .06, 1.9), (side + .1 - x, .12, 3.9), colour, finish, r=0)


def curtain(x, w, z0=.03, z1=3.45, colour="#F3ECE0", y=None, folds=7):
    y = BACK - .13 if y is None else y
    sheet(lambda u, v: (x - w / 2 + w * u, y + .045 * np.sin(u * folds * 2 * np.pi) * (.6 + .4 * v), z1 + (z0 - z1) * v), folds * 14, 8, colour, "linen", thick=.006)


# ------------------------------------------------------------------ furniture and things

def leaf(at, size, tilt, turn_, colour, wide=.36):
    """A curved leaf."""
    def f(u, v):
        s, t = (u - .5) * 2, v
        w = size * wide * np.sin(np.pi * np.clip(t, .02, 1) ** .75) * s
        r, z = size * t, -size * .35 * t ** 2 - np.abs(w) * -.35
        a, b = math.radians(turn_), math.radians(tilt)
        y, z2 = r * math.cos(b) - z * math.sin(b), r * math.sin(b) + z * math.cos(b)
        return at[0] + w * math.cos(a) - y * math.sin(a), at[1] + w * math.sin(a) + y * math.cos(a), at[2] + z2
    return sheet(f, 5, 8, colour, "leafy", thick=0)


def plant(x, y, k=1.0, pot="#E8E1D6", kind="fig", colour=LEAF, z=0):
    g = rand("plant", x, y)
    lathe((x, y, z), [(.13 * k, 0), (.17 * k, .05 * k), (.19 * k, .30 * k), (.175 * k, .32 * k), (.16 * k, .27 * k)], pot, "stone")
    lathe((x, y, z), [(.16 * k, .26 * k), (.165 * k, .265 * k)], "#3B2A1E")
    if kind == "fig":                                                  # a small tree with big leaves
        for q in range(3):
            lean = np.array((g.uniform(-.16, .16), g.uniform(-.08, .08), 0)) * k
            top = np.array((x, y, z + (1.25 + .28 * q) * k)) + lean * 2
            tube([(x + (q - 1) * .03, y, z + .25 * k), np.array((x, y, z + .7 * k)) + lean, top], .013 * k, "#7A5B40")
            for i in range(15):
                t = .32 + .68 * i / 14
                p = np.array((x, y, z + .25 * k)) * (1 - t) + top * t + lean * (1 - t) * t
                leaf(p, g.uniform(.22, .34) * k, g.uniform(5, 50), i * 137.5 + g.uniform(-20, 20), str(g.choice([colour, "#4E8C57", "#35693F"])))
    else:                                                              # long arching fronds
        for i in range(16):
            a, up, n = i * 137.5, g.uniform(48, 80), g.uniform(.7, 1.1) * k
            base = np.array((x, y, z + .28 * k)); d = np.array((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            pts = [base + d * n * t * math.cos(math.radians(up)) + np.array((0, 0, n * (t * math.sin(math.radians(up)) - .45 * t * t))) for t in np.linspace(0, 1, 6)]
            tube(pts, .006 * k, "#5E8C4C")
            for t in np.linspace(.3, 1, 9):
                p = base + d * n * t * math.cos(math.radians(up)) + np.array((0, 0, n * (t * math.sin(math.radians(up)) - .45 * t * t)))
                for s in (-1, 1):
                    leaf(p, .20 * k * (1.25 - t * .6), -8, a + s * 62, colour)


def tree(at, h, colour="#6FA552", trunk="#6B4C36"):
    """An outdoor tree: a crown made of many small leaves around a few soft masses."""
    g = rand("tree", at[0], at[1]); x, y, z = at
    tube([(x, y, z), (x + g.uniform(-.1, .1), y, z + h * .35), (x + g.uniform(-.15, .15), y, z + h * .62)], .035 * h, trunk, "stone", taper=[1.3, .9, .6])
    crowns = [((x + g.uniform(-.24, .24) * h, y + g.uniform(-.15, .15) * h, z + h * g.uniform(.58, .9)), h * g.uniform(.15, .23)) for _ in range(7)] + [((x, y, z + h * .78), h * .25)]
    tone = lambda k: "#" + "".join(f"{min(int(int(colour[i:i + 2], 16) * k), 255):02X}" for i in (1, 3, 5))
    for c, r in crowns:                                              # only a dark heart, so no smooth ball shows between the leaves
        ball(c, r * .58, tone(.42), "matt")
    for shade_, share in ((colour, 1100), (tone(.78), 900), (tone(1.16), 500)):
        bm = bmesh.new()
        for c, r in crowns:
            n = share
            d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
            p = np.array(c) + d * (r * (1 - .48 * g.random(n) ** 1.6) * g.uniform(.96, 1.14, n))[:, None]
            u = np.cross(g.normal(size=(n, 3)), d + .7 * g.normal(size=(n, 3))); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-6
            v = np.cross(d + .5 * g.normal(size=(n, 3)), u); v /= np.linalg.norm(v, axis=1)[:, None] + 1e-6
            k = (.027 * h ** .5 * g.uniform(.7, 1.2, n))[:, None]
            for q in np.stack([p - u * k, p - v * k * .5, p + u * k, p + v * k * .5], 1):
                bm.faces.new([bm.verts.new(e) for e in q])
        me = bpy.data.meshes.new("leaves"); bm.to_mesh(me); bm.free()
        add(me, shade_, "leafy", smooth=False)


def lampshade(x, y, z, r=.17, colour=BRASS, drop=None, power=1.0, kind="dome"):
    """A hanging lamp."""
    tube([(x, y, z + .1), (x, y, TOP)], .006, "#2A2420", smooth=False)
    if kind == "globe":
        ball((x, y, z), r * .72, "#FFE3B4", "glow"); cyl((x, y, z + r * .74), r * .22, .05, colour, "brass")
    else:
        lathe((x, y, z), [(.025, .19), (.05, .17), (r * .55, .13), (r, 0), (r - .008, 0), (r * .5, .115), (.03, .15)], colour, "brass" if colour == BRASS else "lacquer")
        ball((x, y, z + .035), .05, "#FFE6B8", "glow")
    light((x, y, z - .1), (16 if night() else 6) * power, "#FFC67E", .09)


def painting(x, z, w, h, key, palette=("#C9653F", "#E3B66B", "#26423F", "#F0E3CC"), y=None):
    """A framed abstract: soft shapes over each other."""
    y = BACK if y is None else y
    g = rand("art", key)
    box((x, y - .03, z), (w, .045, h), WALNUT, "wood", r=.006); box((x, y - .056, z), (w - .05, .012, h - .05), palette[-1], "linen", r=0)
    for i in range(4):
        rx, rz = g.uniform(.14, .27) * w, g.uniform(.12, .24) * h
        cx, cz = g.uniform(-.5, .5) * (w - .1 - 2 * rx), g.uniform(-.5, .5) * (h - .1 - 2 * rz)
        plate(circle(rx, 40, cx, cz, rz) if i % 3 else rounded(2 * rx, 2 * rz, min(rx, rz) * .3), .002, palette[i % (len(palette) - 1)], "plaster", at=(x + (0 if i % 3 else cx), y - .066 - i * .003, z + (0 if i % 3 else cz)), r=0)


def vase(x, y, z, k=1.0, colour="#C98F6B", kind=0, stems=False):
    p = [[(.04, 0), (.085, .06), (.09, .13), (.035, .22), (.045, .26)], [(.05, 0), (.06, .02), (.05, .2), (.03, .24), (.03, .3)], [(.03, 0), (.10, .05), (.11, .10), (.07, .15), (.06, .16)]][kind % 3]
    lathe((x, y, z), [(a * k, b * k) for a, b in p], colour, "stone")
    if stems:
        g = rand("stem", x, z)
        for i in range(7):
            e = np.array((g.uniform(-.2, .2), g.uniform(-.1, .1), g.uniform(.35, .55))) * k; b = np.array((x, y, z + p[-1][1] * k))
            tube([b, b + e * (.35, .35, .6), b + e], .004 * k, "#8C6B48")
            for t in np.linspace(.45, 1, 6):
                ball(tuple(b + e * (t, t, t ** .9) + g.normal(size=3) * .012), .016 * k, "#E8D3B4", "linen")


def books(x, y, z, w, key, tall=.25, tones=("#2F4A4E", "#A8583A", "#D9C6A4", "#1F2B3A", "#8A8F6A", "#EFE6D6", "#6D3B2E", "#C99A4B")):
    g, at = rand("books", key), x
    while at < x + w - .03:
        t, h = g.uniform(.022, .05), tall * g.uniform(.72, 1)
        c = str(g.choice(tones))
        box((at + t / 2, y, z + h / 2), (t * .95, .17, h), c, "linen", r=.004); box((at + t / 2, y - .087, z + h * .78), (t * .96, .003, .008), BRASS, "brass", r=0)
        at += t


def table(x, y, r, h, top="#F2EDE6", finish="marble", leg=BRASS):
    cyl((x, y, h), r, .03, top, finish, bevel=.01); cyl((x, y, h / 2), .022, h, leg, "brass"); cyl((x, y, .012), r * .55, .024, leg, "brass")


def chair(x, y, face, cloth="#2F5A55", legs=BRASS, k=1.0):
    """A small armchair with a curved back. face: degrees, 0 looks at the camera."""
    a = math.radians(face)
    p = lambda u, v, z: (x + (u * math.cos(a) - v * math.sin(a)) * k, y + (u * math.sin(a) + v * math.cos(a)) * k, z * k)
    lathe(p(0, 0, .40), [(0.2 * k, 0), (.27 * k, .02), (.27 * k, .09 * k), (.2 * k, .11 * k)], cloth, "velvet")
    turned = lambda u: np.radians(-15 + 210 * u)
    sheet(lambda u, v: p(.30 * np.cos(turned(u)), .30 * np.sin(turned(u)), .42 + (.14 + .26 * np.abs(np.sin(np.pi * u)) ** .7) * v), 26, 6, cloth, "velvet", thick=.055)
    for i in range(4):
        b = math.radians(45 + 90 * i)
        tube([p(.19 * math.cos(b), .19 * math.sin(b), .41), p(.24 * math.cos(b), .24 * math.sin(b), 0)], .011 * k, legs, "brass", smooth=False)


def sofa(x, y, w, colour="#C9B79C", finish="linen", pillows=("#A8583A", "#2F4A4E")):
    box((x, y, .27), (w, .85, .22), colour, finish, r=.06); box((x, y + .34, .58), (w, .22, .55), colour, finish, r=.09)
    for s in (-1, 1):
        box((x + s * (w / 2 - .08), y - .02, .44), (.17, .86, .38), colour, finish, r=.07)
        box((x + s * (w / 4 - .05), y - .1, .43), (w / 2 - .13, .62, .16), colour, finish, r=.06); box((x + s * (w / 2 - .12), y - .3, .08), (.04, .04, .16), BRASS, "brass", r=.005)
    for i, c in enumerate(pillows):
        box((x + (-1, 1)[i % 2] * (w / 2 - .34), y + .13, .66), (.38, .13, .36), c, "velvet", r=.06, rot=(-14, (-9, 11)[i % 2], 0))


def rug(x, y, w, d, colour="#D8C8AE", border="#8C5B40"):
    box((x, y, .008), (w, d, .016), border, "linen", r=.004); box((x, y, .011), (w - .12, d - .12, .016), colour, "linen", r=.004)


def counter(x, y, w, h=1.06, front=WALNUT, top="#F2EDE6", style="fluted", d=.62):
    box((x, y, h / 2), (w, d, h - .05), "#2A1D14" if style == "fluted" else front, "wood", r=.01)
    if style == "fluted":
        for q in np.arange(x - w / 2 + .03, x + w / 2, .06):
            cyl((q, y - d / 2, h / 2), .031, h - .16, front, "wood", bevel=.002)
    box((x, y, h), (w + .1, d + .12, .055), top, "marble", r=.01); box((x, y - d / 2 - .02, .05), (w, .02, .08), BRASS, "brass", r=.003)
    glow((x, y - d / 2 - .035, h - .045), (w, .012, .01), "#FFCB86")


def spots(xs, y=-.2, power=1.0, aim_y=BACK, z=1.6, colour="#FFE2B8"):
    for x in xs:
        cyl((x, y, TOP - .06), .05, .03, "#2A2A2A", "metal"); ball((x, y, TOP - .075), .028, "#FFF0D0", "glow")
        li = light((x, y, TOP - .1), (70 if night() else 40) * power, colour, .06, aim=(x, aim_y, z)); li.data.type = "SPOT"; li.data.spot_size, li.data.spot_blend = math.radians(48), .8


# ------------------------------------------------------------------ the sets

def cafe():
    floor("#A87A50"); walls_with([(-1.05, 1.7)], "#2F4741"); shell("#2F4741", back=False, ceiling="#EFE4D2"); skyline("city")
    glazing(-1.05, 1.7, cols=3, rows=4)
    slats(-.02, 2.25, 1.06, 3.55, colour="#8A5A38")
    for z in (1.72, 2.22, 2.72):                                          # brass shelves with bottles, cups, jars
        box((1.12, BACK - .17, z), (1.85, .24, .03), OAK, "woodx", r=.004); glow((1.12, BACK - .07, z - .022), (1.8, .012, .01), "#FFC988"); light((1.12, BACK - .2, z - .08), 2.2, "#FFC67E", .2)
        g = rand("cafe", z)
        for i in range(12):
            x, k = .28 + i * .153, int(g.integers(0, 4))
            if k == 0:
                lathe((x, BACK - .17, z + .015), [(.035, 0), (.045, .02), (.045, .17), (.016, .23), (.016, .31), (.02, .32)], str(g.choice(["#6B3A1F", "#2E5A4C", "#C98A3A", "#7A2E2A"])), "lacquer")
            elif k == 1:
                for q in range(3):
                    lathe((x, BACK - .17, z + .015 + q * .05), [(.03, 0), (.048, .045), (.043, .045), (.026, .01)], "#F4EEE4", "shiny")
            elif k == 2:
                lathe((x, BACK - .17, z + .015), [(.055, 0), (.06, .02), (.06, .17), (.05, .19)], "#D9B98C", "lacquer"); cyl((x, BACK - .17, z + .215), .055, .03, WALNUT, "wood")
            else:
                box((x, BACK - .17, z + .11), (.10, .08, .19), str(g.choice(["#5A2F1D", "#1F2B2A", "#B98A5C"])), "linen", r=.012); box((x, BACK - .213, z + .11), (.06, .004, .06), "#EBD9B4", r=0)
    counter(1.25, -.1, 2.1, front="#5E3B26")
    box((1.35, -.05, 1.28), (.62, .42, .36), "#2A2E31", "metal", r=.05); box((1.35, -.27, 1.24), (.5, .03, .18), "#D5B06A", "brass", r=.01); box((1.35, -.05, 1.475), (.56, .38, .025), BRASS, "brass", r=.008)
    for x in (1.2, 1.5):
        tube([(x, -.28, 1.27), (x, -.36, 1.255)], .016, "#1B1B1B"); lathe((x, -.30, 1.09), [(.028, 0), (.045, .06), (.04, .06), (.024, .01)], "#F4EEE4", "shiny")
    for i in range(4):
        lathe((1.22 + i * .09, .02, 1.49), [(.026, 0), (.042, .055), (.037, .055), (.022, .01)], "#F4EEE4", "shiny")
    ball((.55, -.1, 1.16), (.17, .15, .14), "#E9F1F2", "glass"); cyl((.55, -.1, 1.095), .19, .02, BRASS, "brass")
    for i in range(5):
        ball((.55 + .08 * math.cos(i * 1.26), -.1 + .07 * math.sin(i * 1.26), 1.13), (.045, .035, .028), "#C98A45", "stone")
    table(-1.15, -.2, .36, .74); chair(-1.68, -.05, -60, "#8C4A32"); chair(-.62, .15, 40, "#2F5A55"); vase(-1.2, -.22, .755, .6, "#E3D3BC", 0, True); lathe((-1.02, -.32, .755), [(.03, 0), (.05, .06), (.045, .06), (.026, .01)], "#F4EEE4", "shiny")
    for x, z in ((-1.15, 2.55), (.6, 2.95), (1.15, 2.95), (1.7, 2.95)):
        lampshade(x, -.2 if x < 0 else -.25, z, .24 if x < 0 else .13)
    plant(-2.0, .65, 1.35)


def office():
    floor("#8C6B4E"); walls_with([(-.7, 2.7)], "#D8D2C8"); shell("#D8D2C8", back=False, ceiling="#F1EDE6"); skyline("city"); glazing(-.7, 2.7, cols=4, rows=3)
    slats(.75, 2.25, 0, 3.55, colour="#7A4F33", lit=True)
    box((1.5, BACK - .10, 2.2), (1.1, .05, .66), "#15181C", "shiny", r=.015); box((1.5, BACK - .13, 2.2), (1.04, .006, .60), "#1D3557", "soft", r=0)
    for i, h in enumerate((.14, .2, .17, .28, .36)):
        box((1.12 + i * .11, BACK - .137, 1.98 + h / 2), (.06, .004, h), "#63D2C6" if i < 4 else "#FFC857", "glow", r=0)
    tube([(1.68, BACK - .14, 2.05), (1.76, BACK - .14, 2.2), (1.84, BACK - .14, 2.16), (1.95, BACK - .14, 2.42)], .008, "#FFC857", "glow", smooth=False)
    box((1.1, -.05, .74), (1.75, .75, .045), "#5E3B26", "woodx", r=.01)                       # a walnut desk on brass legs
    for x in (.32, 1.88):
        for s in (-1, 1):
            tube([(x, -.05, .72), (x, -.05 + s * .3, 0)], .017, BRASS, "brass", smooth=False)
    box((1.0, .02, .775), (.4, .27, .015), "#C9CDD2", "metal", r=.006); box((1.0, .17, .91), (.4, .015, .26), "#C9CDD2", "metal", r=.006, rot=(-14, 0, 0))
    lathe((1.68, .05, .765), [(.09, 0), (.09, .015), (.012, .02), (.012, .32)], BRASS, "brass"); ball((1.68, .05, 1.12), .085, "#FFE3B4", "glow"); light((1.68, -.02, 1.12), 5, "#FFC67E", .09)
    books(.38, .02, .765, .22, "office", .22); vase(1.42, .1, .765, .55, "#2F5A55", 1)
    chair(-1.55, .2, -35, "#B7683F"); chair(-.45, .45, 25, "#B7683F"); table(-1.0, -.05, .3, .5); books(-1.12, -.05, .515, .1, "o2", .03); vase(-.95, -.05, .515, .6, "#EFE6D8", 0, True)
    rug(-1.0, 0, 1.9, 1.5, "#C9BBA3", "#6E7F78"); plant(-2.0, .7, 1.45); plant(.56, .85, .9, "#2B2F33", "palm")
    for x in (-1.3, -.7, -.1):
        lampshade(x, .1, 2.95 - .18 * (x == -.7), .13, kind="globe")


def home():
    floor("#B08860"); walls_with([(1.05, 1.9)], "#E3D8C6"); shell("#E3D8C6", back=False, ceiling="#F6F1E8"); skyline("garden"); glazing(1.05, 1.9, cols=3, rows=3, frame="#F2ECE2")
    panelled("#EADFCF", xs=(-1.72, -.58)); curtain(2.12, .42); curtain(-.02, .34, colour="#E9DCC6")
    painting(-1.12, 2.35, 1.15, .95, "home")
    for s in (-1, 1):                                                 # wall lamps beside the painting
        cyl((-1.12 + s * .8, BACK - .05, 2.3), .035, .05, BRASS, "brass", rot=(90, 0, 0)); lathe((-1.12 + s * .8, BACK - .13, 2.27), [(.05, 0), (.075, 0), (.05, .2), (.045, .2)], "#FFE7C2", "lit"); light((-1.12 + s * .8, BACK - .2, 2.5), 4 if night() else 1.6, "#FFC67E", .06)
    sofa(-1.05, .35, 2.0, "#D6C6AC"); rug(-.6, -.35, 2.6, 1.5); table(-.55, -.45, .4, .4, "#EDE6DA"); vase(-.6, -.42, .415, .75, "#A8583A", 0, True); books(-.42, -.5, .415, .06, "h", .12); lathe((-.36, -.42, .415), [(.05, 0), (.09, .03), (.085, .035), (.04, .01)], "#2F4A4E", "lacquer")
    chair(1.35, .1, 55, "#46655C"); tube([(1.95, .55, 0), (1.95, .55, 1.6), (1.8, .4, 1.95), (1.55, .2, 1.85)], .013, BRASS, "brass"); cyl((1.95, .55, .02), .17, .035, "#F2EDE6", "marble")
    lathe((1.55, .2, 1.64), [(.05, .18), (.10, .17), (.19, 0), (.18, 0)], BRASS, "brass"); ball((1.55, .2, 1.68), .055, "#FFE3B4", "glow"); light((1.55, .1, 1.58), 14 if night() else 4, "#FFC67E", .09)
    plant(-2.05, .8, 1.25, "#C98F6B"); lampshade(-.5, -.1, 3.0, .32, "#EFE6D8", kind="dome")


def wardrobe():
    floor("#EDE3D8", "marble"); shell("#D9BFB2", ceiling="#F7F0EA"); panelled("#E4CFC4", dado=.5, xs=(-1.72, 0, 1.72), w=1.25)
    for s in (-1, 1):                                                # open wardrobes of walnut and brass, lit from inside
        x = s * 1.42
        box((x, BACK - .05, 1.62), (1.34, .08, 3.0), "#4A2F24", "wood", r=0)
        for e in (-1, 1):
            box((x + e * .67, BACK - .3, 1.62), (.04, .56, 3.04), "#5E3B2C", "wood", r=.004)
        for z in (.1, .62, 2.62, 3.14):
            box((x, BACK - .3, z), (1.34, .56, .035), "#5E3B2C", "woodx", r=.004)
            if z > .1:
                glow((x, BACK - .14, z - .025), (1.26, .012, .01), "#FFD3A0"); light((x, BACK - .4, z - .08), 5 if z > 2 else 2.2, "#FFCE98", .25)
        tube([(x - .64, BACK - .3, 2.42), (x + .64, BACK - .3, 2.42)], .013, BRASS, "brass", smooth=False)
        g = rand("clothes", s)
        tones = ("#C7A27C", "#EFE6DA", "#1F2B3A", "#8C2F39", "#5B6B57", "#E7C9C0", "#2B2B2E", "#B98A5C", "#F4EFE6", "#6F7FA0")
        for i in range(10):
            q, n, c = x - .55 + i * .122, g.uniform(.95, 1.5), tones[int(g.integers(0, 10))]
            tube([(q, BACK - .3, 2.42), (q, BACK - .3, 2.36)], .004, BRASS, "brass", smooth=False)
            sheet(lambda u, v, q=q, n=n, i=i: (q + .045 * np.sin(u * 2 * np.pi) * (.55 + .5 * v) + .012 * np.sin(6 * v + i), BACK - .3 + .20 * np.cos(u * 2 * np.pi) * np.minimum(1, .28 + 2.6 * v) + .012 * np.sin(u * 25) * v, 2.35 - n * v - .05 * np.abs(np.cos(u * 2 * np.pi)) * (1 - v)), 40, 14, c, str(g.choice(["linen", "velvet", "linen"])), thick=.004)
        for i in range(3):                                           # bags and shoes
            q = x - .4 + i * .4
            box((q, BACK - .3, 2.77), (.24, .12, .2), ("#A8583A", "#1F2B3A", "#D9B98C")[(i + (s > 0)) % 3], "leather", r=.03); tube([(q - .07, BACK - .3, 2.86), (q - .05, BACK - .3, 2.99), (q + .05, BACK - .3, 2.99), (q + .07, BACK - .3, 2.86)], .008, BRASS, "brass")
            for e in (-.055, .055):
                ball((q + e, BACK - .36, .665), (.036, .105, .03), ("#8C2F39", "#C7A27C", "#1F1F22")[i], "lacquer"); tube([(q + e, BACK - .27, .7), (q + e, BACK - .25, .64)], .006, BRASS, "brass", smooth=False)
        for i in range(3):
            box((x - .4 + i * .4, BACK - .3, .36), (.37, .5, .42), "#6E4634", "woodx", r=.006); box((x - .4 + i * .4, BACK - .56, .42), (.12, .015, .016), BRASS, "brass", r=.003)
    out = [(-.42, 0), (.42, 0)] + [(.42 * math.cos(a), 1.95 + .42 * math.sin(a)) for a in np.linspace(0, math.pi, 30)]       # an arched mirror in a ring of light
    plate([(a * 1.09, b * 1.018 - .02) for a, b in out], .03, "#FFE1B8", "glow", at=(0, BACK - .03, .35)); plate([(a * 1.05, b * 1.01 - .01) for a, b in out], .04, BRASS, "brass", at=(0, BACK - .05, .35)); plate(out, .01, "#C9D3D6", "mirror", at=(0, BACK - .078, .35), r=0)
    light((0, BACK - .5, 2.4), 9, "#FFE0BC", .3); lathe((0, .1, 0), [(.38, 0), (.40, .03), (.40, .38), (.36, .44)], "#C58F86", "velvet"); lathe((0, .1, 0), [(.405, .02), (.405, .06)], BRASS, "brass")
    rug(0, -.1, 2.2, 1.5, "#F1E7DC", "#C9A08C")
    for i in range(9):                                               # a ring of small lamps
        a = i * 2 * math.pi / 9; ball((.42 * math.cos(a), -.1 + .42 * math.sin(a), 3.14), .042, "#FFE9C8", "glow")
    tube([(.42 * math.cos(a), -.1 + .42 * math.sin(a), 3.2) for a in np.linspace(0, 2 * math.pi, 50)], .014, BRASS, "brass", smooth=False); light((0, -.1, 3.05), 16 if night() else 9, "#FFDDB0", .4)
    for a in (0, 2.1, 4.2):
        tube([(.42 * math.cos(a), -.1 + .42 * math.sin(a), 3.2), (0, -.1, TOP)], .004, BRASS, "brass", smooth=False)


def shop():
    floor("#E6DCCB", "terrazzo"); shell("#E9DDCB", ceiling="#F6F0E6"); spots((-1.5, -.5, .5, 1.5), power=.8, z=1.9)
    box((0, BACK - .04, 3.12), (2.1, .06, .34), WALNUT, "wood", r=.01); text("CỬA HÀNG", (0, BACK - .085, 3.12), .19, "#FFE2B0", "glow")
    g = rand("shop")
    for x in (-1.38, 1.38):
        for i, z in enumerate(niche(x, 1.85, 1.15, 2.7, "#D8BFA0", shelves=4)):
            for q in range(4):
                c, a = str(g.choice(["#A8583A", "#2F5A55", "#E3B66B", "#EFE6D8", "#1F2B3A", "#C58F86"])), x - .39 + q * .26
                k = int(g.integers(0, 4)) if i else 3
                if k == 0:
                    vase(a, BACK - .14, z, .85, c, int(g.integers(0, 3)))
                elif k == 1:
                    cyl((a, BACK - .14, z + .08), .055, .16, c, "lacquer"); cyl((a, BACK - .14, z + .175), .04, .03, BRASS, "brass")
                elif k == 2:
                    box((a, BACK - .14, z + .1), (.15, .1, .2), c, "linen", r=.01); box((a, BACK - .195, z + .1), (.09, .004, .06), "#F6EFE2", r=0)
                else:
                    box((a, BACK - .14, z + .06), (.18, .12, .12), c, "linen", r=.01); box((a, BACK - .14, z + .06), (.03, .125, .125), BRASS, "brass", r=0)
    painting(0, 2.2, .85, 1.05, "shop"); counter(.95, -.15, 1.5, front="#7A4F33", top="#F4EFE8")
    box((1.15, -.12, 1.2), (.3, .04, .22), "#1B1E22", "shiny", r=.015, rot=(-16, 0, 0)); box((1.15, -.147, 1.2), (.26, .004, .18), "#8ED0E8", "soft", r=0, rot=(-16, 0, 0)); cyl((1.15, -.08, 1.09), .08, .02, "#1B1E22", "metal")
    for x, c in ((.5, "#A8583A"), (.72, "#F0E6D6")):                    # paper bags with ribbon handles
        box((x, -.15, 1.17), (.18, .1, .26), c, "linen", r=.006); tube([(x - .04, -.15, 1.3), (x - .03, -.15, 1.38), (x + .03, -.15, 1.38), (x + .04, -.15, 1.3)], .005, BRASS, "brass")
    cyl((-.95, .05, .28), .38, .56, "#EFE6D8", "stone", bevel=.02); cyl((-.95, .05, .60), .30, .06, WALNUT, "wood"); vase(-1.05, .05, .63, 1.1, "#2F5A55", 0, True); box((-.8, 0, .72), (.2, .16, .17), "#C58F86", "linen", r=.01)
    plant(-2.02, .3, 1.15); lampshade(.55, -.2, 2.72, .13); lampshade(1.3, -.2, 2.72, .13)


def bedroom():
    floor("#A98563"); walls_with([(1.45, 1.35)], "#CFC4BA"); shell("#CFC4BA", back=False, ceiling="#F3EDE4"); skyline("city"); glazing(1.45, 1.35, cols=2, rows=3); curtain(.72, .38, colour="#D9CBB9"); curtain(2.12, .3, colour="#D9CBB9")
    slats(-2.25, .52, 1.25, 3.5, colour="#8A5F41"); glow((-.86, BACK - .06, 1.235), (2.7, .03, .02), "#FFC988"); light((-.86, BACK - .2, 1.3), 6, "#FFC988", .4)
    for i in range(6):                                                # a tall padded headboard
        box((-1.78 + i * .37, BACK - .1, .85), (.355, .14, .95), "#6E7F78", "velvet", r=.05)
    box((-.85, .15, .28), (2.0, 1.75, .3), "#5E3B2C", "wood", r=.03); box((-.85, .15, .5), (1.94, 1.72, .26), "#F5EFE6", "linen", r=.09)
    sheet(lambda u, v: (-1.9 + 2.1 * u, .55 - 1.35 * v, .66 + .02 * np.sin(9 * u + 4 * v) - .42 * np.clip(v - .86, 0, 1) * 7 * .5 - .30 * np.clip(np.abs(u - .5) * 2 - .9, 0, 1) * 10 * .5), 44, 34, "#E9DFD0", "linen", thick=.05)
    sheet(lambda u, v: (-1.92 + 2.14 * u, -.15 - .62 * v, .705 + .015 * np.sin(14 * u) - .28 * np.clip(np.abs(u - .5) * 2 - .9, 0, 1) * 10 * .5 - .3 * np.clip(v - .9, 0, 1) * 5), 44, 14, "#A8583A", "linen", thick=.03)
    for x in (-1.35, -.38):
        box((x, .72, .82), (.78, .22, .44), "#F8F3EB", "linen", r=.09, rot=(-18, 0, 0)); box((x + .02, .55, .78), (.46, .16, .34), "#6E7F78", "velvet", r=.07, rot=(-20, 0, 0))
    for x in (.48,):
        box((x, .72, .3), (.5, .42, .5), "#5E3B2C", "wood", r=.012); box((x, .5, .3), (.42, .01, .2), "#7A4F3A", "woodx", r=.004); box((x, .485, .3), (.1, .014, .014), BRASS, "brass", r=.003)
        books(x - .2, .68, .555, .12, "bed", .17); vase(x + .15, .7, .555, .5, "#EFE6D8", 0, True)
    for x in (.48, -2.05):
        lampshade(x, .65, 1.75, .13, kind="globe", power=1.3)
    rug(-.6, -.85, 2.6, 1.1); chair(1.5, .25, 30, "#C9A08C"); painting(-.86, 2.55, 1.0, .75, "bed", ("#6E7F78", "#D9B98C", "#A8583A", "#F3EBDD"), y=BACK - .06); plant(2.02, .75, 1.0)


def kitchen():
    floor("#E7DED0", "marble"); walls_with([(0, 1.35)], "#EDE4D6", z0=1.25, z1=2.95); shell("#EDE4D6", back=False, ceiling="#F7F2EA"); skyline("garden"); glazing(0, 1.35, 1.25, 2.95, cols=3, rows=2)
    for s in (-1, 1):
        box((s * 1.48, BACK - .02, 1.75), (1.56, .03, 1.3), "#F2EDE6", "marble", r=0)                      # a stone back wall behind the worktop
        for i in range(3):
            x = s * (.94 + i * .5)
            box((x, BACK - .2, 2.95), (.49, .38, 1.1), "#3F5F57", "matt", r=.006); moulding(x, 2.95, .38, .96, "#4B6E65", y=BACK - .385, t=.022); box((x + .17 * s, BACK - .42, 2.55), (.012, .02, .13), BRASS, "brass", r=.004)
        glow((s * 1.48, BACK - .2, 2.385), (1.45, .03, .012), "#FFD5A0"); light((s * 1.48, BACK - .28, 2.34), 9, "#FFCF96", .5)
    for i in range(9):
        x = -2.0 + i * .5
        box((x, BACK - .32, .5), (.49, .6, .84), "#3F5F57", "matt", r=.006); moulding(x, .5, .37, .7, "#4B6E65", y=BACK - .615, t=.022); box((x, BACK - .65, .82), (.15, .02, .013), BRASS, "brass", r=.004)
    box((0, BACK - .32, .06), (4.6, .5, .1), "#23312D", r=0); box((0, BACK - .33, .95), (4.6, .68, .05), "#F2EDE6", "marble", r=.008)
    tube([(0, BACK - .2, .98), (0, BACK - .2, 1.3), (0, BACK - .32, 1.38), (0, BACK - .42, 1.28)], .015, BRASS, "brass")
    box((1.35, BACK - .33, .985), (.7, .5, .015), "#15171A", "shiny", r=.004); lathe((1.2, BACK - .33, .995), [(.13, 0), (.14, .02), (.14, .15), (.145, .155)], "#A8583A", "lacquer"); lathe((1.2, BACK - .33, 1.15), [(.14, 0), (.1, .035), (.02, .05), (.03, .075)], "#A8583A", "lacquer")
    for x, c, w in ((-1.62, OAK, .3), (-1.5, WALNUT, .24)):
        box((x, BACK - .12, 1.17 - (w == .24) * .04), (w, .03, .4 if w == .3 else .3), c, "wood", r=.03, rot=(-8, 0, 0))
    lathe((-1.0, BACK - .35, .975), [(.06, 0), (.16, .07), (.15, .075), (.05, .01)], "#EFE6D8", "stone")
    for i, c in enumerate(("#D9822B", "#C0392B", "#8FAE4B", "#E3B66B", "#D9822B")):
        ball((-1.0 + .075 * math.cos(i * 1.3), BACK - .35 + .06 * math.sin(i * 1.3), 1.06 + .03 * (i == 4)), .05, c, "lacquer")
    for x in (.55, 1.85):
        vase(x, BACK - .25, .975, .7, "#C98F6B", 0, x < 1)
    plant(-.52, BACK - .2, .42, "#C98F6B", "palm", z=.975)
    for x in (-.55, .55):
        lampshade(x, -.05, 2.95, .19)


def classroom():
    floor("#B98F63"); walls_with([(1.62, 1.1)], "#E7DFD0"); shell("#E7DFD0", back=False, ceiling="#F6F1E8"); skyline("garden"); glazing(1.62, 1.1, .8, 3.3, cols=2, rows=3, frame="#F2ECE2")
    box((1.62, BACK + .06, .4), (1.1, .12, .8), "#E7DFD0", "plaster", r=0)
    box((-.55, BACK - .03, 2.25), (2.75, .06, 1.45), WALNUT, "wood", r=.012); box((-.55, BACK - .062, 2.25), (2.63, .012, 1.33), "#26433C", "plaster", r=0); box((-.55, BACK - .1, 1.5), (2.75, .12, .035), WALNUT, "woodx", r=.006)
    text("A B C", (-1.5, BACK - .072, 2.72), .19, "#F4F0E4"); text("1 + 2 = 3", (.35, BACK - .072, 2.72), .15, "#FFE09A")
    tube([(-1.75 + .1 * i, BACK - .075, 2.1 + .14 * math.sin(i * .8)) for i in range(11)], .009, "#9ED8D0"); tube([(.1, BACK - .075, 1.95), (.6, BACK - .075, 1.95), (.35, BACK - .075, 2.4), (.1, BACK - .075, 1.95)], .008, "#F4F0E4", smooth=False)
    glow((-.55, BACK - .12, 3.05), (2.4, .05, .025), "#FFE2B4"); light((-.55, BACK - .4, 3.1), 10, "#FFE2B4", .5)
    slats(-2.25, 2.25, .0, .95, colour="#B0845A")
    for x in (-1.45, 1.35):
        box((x, -.05, .72), (1.05, .55, .035), OAK, "woodx", r=.01)
        for a in (-.46, .46):
            tube([(x + a, .15, .7), (x + a, .2, 0)], .015, "#2B2F33", "metal", smooth=False); tube([(x + a, -.25, .7), (x + a, -.3, 0)], .015, "#2B2F33", "metal", smooth=False)
    for i, c in enumerate(("#A8583A", "#2F4A4E", "#E3B66B")):
        box((-1.65, -.05, .765 + i * .05), (.3 - i * .02, .21, .045), c, "linen", r=.005, rot=(0, 0, i * 9))
    ball((-1.65, -.05, .945), (.055, .055, .05), "#C0392B", "lacquer"); tube([(-1.65, -.05, .98), (-1.64, -.05, 1.02)], .005, "#5B4231")
    ball((1.2, -.02, 1.0), .14, "#4C8CA8", "lacquer"); tube([(1.2 + .17 * math.sin(a), -.02, 1.0 + .17 * math.cos(a)) for a in np.linspace(.3, 3.4, 20)], .009, BRASS, "brass"); cyl((1.2, -.02, .75), .09, .025, BRASS, "brass"); books(1.45, .02, .74, .3, "class", .23)
    for x, y, z in ((1.15, -.13, 1.04), (1.25, -.13, .96)):
        ball((x, y, z), (.045, .03, .035), "#7FAE5A", "matt")
    for x in (-1.3, -.5, .3):
        lampshade(x, -.1, 3.12, .15, kind="globe")
    plant(-2.02, .62, 1.05)


def library():
    floor("#7A4F33"); shell("#3B2A22", "wood", ceiling="#E9DCC8", back=True)
    for s in (-1, 1):
        x = s * 1.5
        box((x, BACK - .03, 1.75), (1.42, .05, 3.4), "#3A2418", "wood", r=0)
        for e in (-.71, 0, .71):
            box((x + e, BACK - .17, 1.75), (.045, .32, 3.44), WALNUT, "wood", r=.005)
        for i in range(8):
            z = .1 + i * .47
            box((x, BACK - .17, z), (1.42, .32, .04), WALNUT, "woodx", r=.004)
            if i < 7:
                glow((x, BACK - .30, z + .445), (1.36, .01, .008), "#FFC67E")
                light((x, BACK - .33, z + .40), 1.6, "#FFC67E", .3)
                for e in (-.68, .03):
                    if (i * 3 + (e > 0) + (s > 0)) % 7 == 3:
                        vase(x + e + .32, BACK - .15, z + .02, .85, ("#C98F6B", "#EFE6D8", "#2F5A55")[i % 3], i, i % 2 == 0); books(x + e, BACK - .15, z + .02, .16, (s, i, e), .33)
                    else:
                        books(x + e, BACK - .15, z + .02, .64, (s, i, e), .33)
    niche(0, 2.0, 1.15, 2.6, "#4C5B4F"); painting(0, 2.45, .72, .9, "lib", ("#C99A4B", "#A8583A", "#E9DCC8", "#26332F"), y=BACK - .05)
    box((0, .62, .78), (1.25, .5, .045), "#5E3B26", "woodx", r=.01); box((0, .62, .4), (1.1, .4, .72), "#4A2F20", "wood", r=.01)
    lathe((-.38, .62, .8), [(.08, 0), (.085, .015), (.012, .03), (.012, .3)], BRASS, "brass"); sheet(lambda u, v: (-.55 + .34 * u, .62 + .09 * np.cos(np.pi * v), 1.08 + .09 * np.sin(np.pi * v)), 6, 12, "#2F6B4E", "lacquer", thick=.008); light((-.38, .55, 1.08), 7, "#FFD08A", .08)
    for i, c in enumerate(("#8C2F39", "#2F4A4E", "#C99A4B")):
        box((.32, .62, .825 + i * .05), (.32 - .03 * i, .22, .045), c, "linen", r=.005, rot=(0, 0, i * 12))
    chair(-1.3, -.15, -30, "#8C4A32"); chair(1.4, -.1, 32, "#2F5A55"); table(1.0, .05, .2, .5); vase(1.0, .05, .515, .5, "#EFE6D8", 0, True); rug(0, -.3, 3.2, 1.5, "#7A3B34", "#C99A4B")
    for x in (-.75, .75):
        lampshade(x, -.1, 3.05, .17, kind="globe", power=1.4)
    tube([(-2.2, BACK - .38, 3.2), (-.8, BACK - .38, 3.2)], .013, BRASS, "brass", smooth=False)
    for e in (0, .34):                                                # a ladder on a brass rail
        tube([(-1.35 + e, BACK - .37, 3.2), (-1.35 + e, BACK - .75, 0)], .02, OAK, "wood", smooth=False)
    for i in range(9):
        t = (i + 1) / 10; tube([(-1.35, BACK - .75 + .38 * t, 3.2 * t), (-1.01, BACK - .75 + .38 * t, 3.2 * t)], .014, OAK, "wood", smooth=False)


def studio():
    floor("#5B4A44"); shell("#343B52", "plaster", ceiling="#20242F", cove="#7C6BFF")
    slats(-2.25, -.75, 0, 3.55, colour="#3A2C28", step=.085); g = rand("hex")
    for i in range(3):                                                # six-sided light panels
        for j in range(4):
            x, z = .02 + i * .42 - .3, 2.0 + j * .42 + (i % 2) * .21
            c = ("#5B6CFF", "#38D6E0", "#A46BFF", "#2C3560")[int(g.integers(0, 4))]
            plate(circle(.215, 6, 0, 0), .03, "#1A1F30", at=(x, BACK - .02, z), r=.004); plate(circle(.195, 6, 0, 0), .02, c, "soft" if c != "#2C3560" else "matt", at=(x, BACK - .04, z), r=.004)
    for z in (1.95, 2.5):
        box((1.62, BACK - .14, z), (1.1, .24, .035), WALNUT, "woodx", r=.004); glow((1.62, BACK - .03, z - .03), (1.06, .015, .012), "#38D6E0"); light((1.62, BACK - .15, z + .2), 1.6, "#38D6E0", .2)
    books(1.12, BACK - .14, 1.97, .4, "st", .24, ("#38D6E0", "#5B6CFF", "#EFE6D8", "#A46BFF", "#1F2B3A")); vase(1.75, BACK - .14, 1.97, .7, "#5B6CFF", 2); plant(1.95, BACK - .14, .28, "#EFE6D8", "palm", z=1.97)
    ball((1.3, BACK - .16, 2.72), (.11, .09, .095), "#EFF3F8", "lacquer"); box((1.3, BACK - .245, 2.725), (.14, .02, .07), "#141826", "shiny", r=.02); box((1.3, BACK - .16, 2.57), (.13, .1, .1), "#EFF3F8", "lacquer", r=.03)      # a small robot
    for s in (-1, 1):
        ball((1.3 + s * .035, BACK - .258, 2.73), .013, "#38D6E0", "glow")
    for i in range(3):
        cyl((1.65 + i * .15, BACK - .14, 2.60 - .02 * i), .05, .16 - .04 * i, ("#A46BFF", "#38D6E0", "#5B6CFF")[i], "lacquer")
    box((.95, .1, .76), (2.3, .75, .05), "#4A3024", "woodx", r=.012); glow((.95, -.27, .727), (2.2, .012, .012), "#7C6BFF")
    for x in (-.1, 2.0):
        box((x, .1, .37), (.05, .6, .74), "#15181F", "metal", r=.006)
    box((.95, .3, 1.22), (1.15, .03, .5), "#0F1218", "shiny", r=.015); box((.95, .283, 1.22), (1.11, .004, .46), "#101A35", "soft", r=0); cyl((.95, .32, .9), .03, .25, "#15181F", "metal"); cyl((.95, .28, .79), .15, .015, "#15181F", "metal")
    for i in range(9):                                               # code on the wide screen
        a, w = .46 + (i % 3) * .05, (.3, .2, .36, .16, .27, .33, .14, .3, .22)[i]
        box((a + w / 2, .279, 1.4 - i * .042), (w, .003, .014), ("#63D2C6", "#FFC857", "#A98BFF", "#F2F5FA")[i % 4], "glow", r=0)
    for i, h in enumerate((.1, .16, .13, .24)):
        box((1.12 + i * .09, .279, 1.05 + h / 2), (.055, .003, h), "#63D2C6", "glow", r=0)
    box((.9, -.06, .797), (.46, .15, .02), "#E9ECF2", "matt", r=.006); ball((1.3, -.05, .8), (.035, .055, .02), "#E9ECF2", "lacquer")
    tube([(.05, .2, .79), (.05, .25, 1.15), (.2, .1, 1.35)], .012, "#15181F", "metal"); cyl((.24, .05, 1.36), .035, .14, "#15181F", "metal", rot=(70, 0, 0))     # a microphone
    lathe((1.8, .1, .785), [(.09, 0), (.09, .015), (.012, .02), (.012, .28)], BRASS, "brass"); ball((1.8, .1, 1.1), .08, "#FFD9A0", "glow"); light((1.8, 0, 1.1), 6, "#FFC67E", .08)
    chair(-1.5, .25, -30, "#5A4FA0", "#C9CDD6"); plant(-2.0, .7, 1.25, "#2B2F3A"); painting(-1.5, 2.3, .85, 1.05, "studio", ("#5B6CFF", "#38D6E0", "#A46BFF", "#181D2C"), y=BACK - .06)
    light((-1.2, -.5, 3.3), 26, "#7C6BFF", .5); light((1.9, -1.2, 2.6), 16, "#38D6E0", .4); rug(-.9, -.35, 2.0, 1.3, "#2E3550", "#5B6CFF")


def bank():
    floor("#E9E2D6", "marble"); shell("#CFC6B8", ceiling="#F4EFE6"); panelled("#DDD5C8", xs=(-1.55, 1.55), w=1.1); spots((-1.5, 0, 1.5), z=2.2)
    for x in (-.92, .92):                                            # fluted stone columns with brass
        for i in range(18):
            a = i * 2 * math.pi / 18; cyl((x + .16 * math.cos(a), BACK - .22 + .16 * math.sin(a), 1.85), .03, 3.3, "#EFE9DE", "stone", bevel=.004)
        cyl((x, BACK - .22, 1.85), .165, 3.3, "#E5DDCF", "stone"); cyl((x, BACK - .22, .1), .25, .2, "#EFE9DE", "marble"); cyl((x, BACK - .22, 3.48), .26, .16, "#EFE9DE", "marble"); cyl((x, BACK - .22, .22), .21, .04, BRASS, "brass"); cyl((x, BACK - .22, 3.37), .22, .04, BRASS, "brass")
    y = BACK - .06                                                   # the vault door
    for r, d, c, f in ((.80, .06, BRASS, "brass"), (.74, .12, "#8E959E", "metal"), (.60, .17, "#A9B0B8", "metal"), (.40, .20, BRASS, "brass"), (.36, .22, "#7E858E", "metal")):
        cyl((0, y, 1.95), r, d, c, f, rot=(90, 0, 0), bevel=.012)
    for i in range(16):
        a = i * math.pi / 8; ball((.67 * math.cos(a), y - .075, 1.95 + .67 * math.sin(a)), .03, BRASS, "brass")
    tube([(.26 * math.cos(a), y - .19, 1.95 + .26 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 50)], .02, BRASS, "brass", smooth=False)
    for i in range(5):
        a = i * 2 * math.pi / 5 + .3; tube([(0, y - .17, 1.95), (.34 * math.cos(a), y - .19, 1.95 + .34 * math.sin(a))], .017, BRASS, "brass", smooth=False); ball((.34 * math.cos(a), y - .19, 1.95 + .34 * math.sin(a)), .032, BRASS, "brass")
    ball((0, y - .17, 1.95), .06, BRASS, "brass"); text("NGÂN HÀNG", (0, BACK - .03, 3.12), .2, BRASS, "brass", depth=.02)
    box((1.55, BACK - .05, 2.3), (.72, .04, .9), "#141A24", "shiny", r=.012); text("%", (1.55, BACK - .076, 2.52), .26, "#63D2C6", "glow"); tube([(1.3, BACK - .078, 2.05), (1.45, BACK - .078, 2.14), (1.58, BACK - .078, 2.1), (1.8, BACK - .078, 2.28)], .01, "#FFC857", "glow", smooth=False)
    counter(1.35, -.05, 1.75, front="#5E3B26"); counter(-1.75, .1, .95, front="#5E3B26")
    for x, n in ((.9, 5), (1.03, 3)):
        for i in range(n):
            cyl((x, -.1, 1.1 + i * .02), .05, .017, "#F0C24F", "brass")
    lathe((1.95, 0, 1.09), [(.08, 0), (.08, .012), (.01, .02), (.01, .26)], BRASS, "brass"); lathe((1.95, 0, 1.32), [(.10, 0), (.06, .12)], "#FFE7C2", "lit"); vase(-1.75, .1, 1.09, .9, "#EFE6D8", 0, True); plant(-.62, .72, .8, "#2B2F33", "palm")
    lampshade(-1.6, -.1, 2.85, .2, kind="globe"); lampshade(1.6, -.1, 2.95, .2, kind="globe")


def gym():
    floor("#6C6F74", "concrete"); walls_with([(-1.1, 2.0)], "#C9C4BC", "concrete"); shell("#C9C4BC", "concrete", back=False, ceiling="#2A2D32"); skyline("garden"); glazing(-1.1, 2.0, cols=3, rows=3)
    slats(.12, 2.25, 0, 3.55, colour="#8A5F41", lit=True); text("KHỎE", (1.18, BACK - .1, 3.0), .3, "#FFE2B0", "glow"); text("MỖI NGÀY", (1.18, BACK - .1, 2.72), .13, "#FFFFFF", "soft")
    for z in (.45, .85, 1.25):                                       # a rack of weights
        box((1.35, .55, z), (1.5, .34, .035), "#23262B", "metal", r=.005, rot=(12, 0, 0))
        for i in range(6):
            x, r = .75 + i * .24, .085 + .012 * (1.25 - z) * 2
            for e in (-.055, .055):
                cyl((x + e, .52, z + .11), r, .055, "#2B2E33" if i % 3 else "#A8583A", "matt", rot=(0, 90, 0)); cyl((x + e * 1.52, .52, z + .11), r * .45, .008, BRASS, "brass", rot=(0, 90, 0))
            cyl((x, .52, z + .11), .018, .12, "#C9CDD2", "metal", rot=(0, 90, 0))
    for x in (.6, 2.1):
        box((x, .6, .72), (.05, .4, 1.44), "#23262B", "metal", r=.006)
    for i, c in enumerate(("#A8583A", "#6E7F78", "#E3D3BC")):        # rolled mats
        cyl((.95 + i * .2, BACK - .16, 1.68), .085, .3, c, "linen", rot=(90, 0, 0)); cyl((.95 + i * .2, BACK - .315, 1.68), .03, .01, "#EFE6D8", rot=(90, 0, 0))
    box((1.2, BACK - .17, 1.575), (1.2, .3, .03), OAK, "woodx", r=.004)
    ball((-1.75, .35, .34), .34, "#6E7F78", "matt"); box((-.55, -.35, .012), (.75, 1.6, .024), "#A8583A", "linen", r=.008)
    for i, (x, r) in enumerate(((-1.05, .13), (-.78, .11))):         # kettlebells
        ball((x, .55, r), (r, r, r * .95), ("#2B2E33", "#C99A4B")[i], "matt"); tube([(x - r * .6, .55, r * 1.55), (x - r * .55, .55, r * 2.3), (x + r * .55, .55, r * 2.3), (x + r * .6, .55, r * 1.55)], .02, "#2B2E33", "metal")
    plant(-2.03, .8, 1.35); plant(.3, .8, .85, "#2B2F33", "palm")
    for x in (-1.5, -.5, .5, 1.5):
        glow((x, -.25, TOP - .065), (.06, 1.6, .02), "#FFF0DC")
    light((0, -.6, 3.5), 30, "#FFF0DC", 1.5, aim=(0, .3, 0))


def warehouse():
    floor("#A9A49B", "concrete"); shell("#D6CFC3", "plaster", ceiling="#2E3136"); g = rand("ware")
    for s in (-1, 1):
        x = s * 1.42
        for e in (-.78, .78):
            for y in (BACK - .1, BACK - .55):
                box((x + e, y, 1.8), (.05, .05, 3.5), "#23303A", "metal", r=.004)
        for z in (.12, .98, 1.84, 2.7):
            box((x, BACK - .32, z), (1.6, .52, .05), OAK, "woodx", r=.006); box((x, BACK - .59, z), (1.6, .02, .07), "#C9702E", "matt", r=.003); glow((x, BACK - .1, z - .04), (1.5, .015, .012), "#FFD9A0"); light((x, BACK - .5, z + .72), 2.6, "#FFD9A0", .3)
            a = x - .72
            while a < x + .55:
                w, h = g.uniform(.2, .38), g.uniform(.18, .52)
                c = str(g.choice(["#C49A6C", "#B58658", "#D2AE82", "#EDE6DA"]))
                box((a + w / 2, BACK - .32 + g.uniform(-.03, .03), z + .025 + h / 2), (w, .38, h), c, "linen", r=.008); box((a + w / 2, BACK - .52, z + .025 + h / 2), (.045, .012, h + .002), "#E9D9BC", "matt", r=0)
                box((a + w * .72, BACK - .518, z + .025 + h * .25), (.07, .012, .045), "#FFFFFF", r=0)
                a += w + .02
    box((0, BACK - .02, 2.65), (.95, .03, .6), "#23303A", "matt", r=.01); text("ĐƠN HÀNG", (0, BACK - .045, 2.78), .13, "#FFE2B0", "glow"); text("HÔM NAY", (0, BACK - .045, 2.58), .1, "#FFFFFF", "soft")
    box((0, BACK - .01, 1.1), (.9, .03, 2.15), "#8A5F41", "wood", r=.008); box((.33, BACK - .05, 1.1), (.02, .03, .3), BRASS, "brass", r=.004)
    counter(1.2, -.2, 1.7, .92, "#8A5F41", "#D9B98C", style="flat")
    box((1.5, -.15, 1.12), (.42, .34, .34), "#C49A6C", "linen", r=.008); box((1.5, -.325, 1.12), (.05, .004, .34), "#E9D9BC", r=0); box((.72, -.2, 1.02), (.26, .2, .13), "#D2AE82", "linen", r=.006); cyl((1.02, -.25, .985), .07, .06, "#E9D9BC", "lacquer")
    for i, (x, h) in enumerate(((-1.62, .52), (-1.12, .36))):
        box((x, -.15, h / 2), (.46, .42, h), "#C49A6C", "linen", r=.01); box((x, -.365, h / 2), (.05, .008, h), "#E9D9BC", r=0)
    box((-1.6, -.13, .66), (.34, .3, .26), "#EDE6DA", "linen", r=.008)
    for x in (-1.4, 0, 1.4):
        lampshade(x, -.15, 3.0, .22, "#23303A", power=1.6)


def drum(x, y, z, k=1.0):
    """A Đông Sơn bronze drum with its star."""
    lathe((x, y, z), [(.34 * k, 0), (.33 * k, .03 * k), (.25 * k, .22 * k), (.25 * k, .30 * k), (.36 * k, .44 * k), (.38 * k, .50 * k), (.38 * k, .53 * k)], "#7E6034", "brass", n=64)
    for q in (.10, .26, .47):
        r = np.interp(q, (0, .03, .22, .30, .44, .50), (.34, .33, .25, .25, .36, .38)); tube([(x + (r + .004) * k * math.cos(a), y + (r + .004) * k * math.sin(a), z + q * k) for a in np.linspace(0, 2 * math.pi, 60)], .006 * k, "#C99A4B", "brass", smooth=False)


def disc(x, z, r, y):
    """The top of the drum, hung on the wall: rings and the star with fourteen rays."""
    cyl((x, y, z), r, .06, "#7E6034", "brass", rot=(90, 0, 0)); f = y - .035
    for q in (.97, .82, .66, .5, .36):
        tube([(x + r * q * math.cos(a), f, z + r * q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)], .008, "#E3BC6A", "brass", smooth=False)
    plate([((.31 if i % 2 == 0 else .12) * r * math.cos(i * math.pi / 14), (.31 if i % 2 == 0 else .12) * r * math.sin(i * math.pi / 14)) for i in range(28)], .02, "#F0CB78", "brass", at=(x, f, z), r=.003)
    for i in range(18):                                              # flying birds between the rings
        a = i * 2 * math.pi / 18; c, s = math.cos(a), math.sin(a)
        p = lambda u, v: (x + (r * .74 + v * r) * c - u * r * s, f, z + (r * .74 + v * r) * s + u * r * c)
        tube([p(-.09, .03), p(-.02, 0), p(.05, .015), p(.10, -.01)], .006, "#E3BC6A", "brass"); tube([p(-.01, 0), p(-.04, .055)], .006, "#E3BC6A", "brass", smooth=False)
    for i in range(40):
        a = i * 2 * math.pi / 40; ball((x + r * .9 * math.cos(a), f, z + r * .9 * math.sin(a)), .010, "#E3BC6A", "brass")


def museum():
    floor("#B9B1A5", "marble"); shell("#3A3F42", "plaster", ceiling="#25282B", cove="#FFC67E"); slats(-2.25, 2.25, 0, .5, colour="#4A3226")
    plate([(a * 1.35, b * 1.35) for a, b in circle(1, 80)], .02, "#4C5250", "plaster", at=(0, BACK - .02, 2.2), r=0); disc(0, 2.2, .98, BACK - .10)
    for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
        light((1.12 * math.cos(a), BACK - .06, 2.2 + 1.12 * math.sin(a)), 1.3, "#FFC67E", .05)
    for x, kind in ((-1.62, 0), (1.62, 1)):                          # things under glass on stone stands
        box((x, .35, .5), (.72, .62, 1.0), "#2B2E30", "stone", r=.01); glow((x, .35, 1.005), (.66, .56, .008), "#FFE2B4"); box((x, .35, 1.45), (.72, .62, .9), "#DDE8EA", "glass", r=.004)
        for a in (-.36, .36):
            for b in (-.31, .31):
                box((x + a, .35 + b, 1.45), (.014, .014, .9), BRASS, "brass", r=0)
        box((x, .35, 1.905), (.74, .64, .02), BRASS, "brass", r=.003); light((x, .3, 1.8), 6, "#FFD9A0", .12); box((x, .035, .72), (.3, .012, .13), BRASS, "brass", r=.003)
        if kind == 0:
            drum(x, .35, 1.02, .78)
        else:
            lathe((x, .35, 1.02), [(.10, 0), (.13, .02), (.22, .18), (.24, .30), (.17, .44), (.10, .52), (.13, .60), (.12, .60)], "#E9EEF0", "lacquer")
            for q, r in ((.10, .185), (.38, .215), (.52, .105)):
                tube([(x + r * 1.02 * math.cos(a), .35 + r * 1.02 * math.sin(a), 1.02 + q) for a in np.linspace(0, 2 * math.pi, 50)], .007, "#2E5B9A", smooth=False)
            for i in range(7):
                a = -math.pi + i * math.pi / 6; ball((x + .243 * math.cos(a), .35 + .243 * math.sin(a), 1.27), (.03, .03, .035), "#2E5B9A", "lacquer")
    for x in (-1.75, 1.75):
        box((x, BACK - .03, 2.75), (.66, .04, .95), "#C7A56A", "linen", r=.006); box((x, BACK - .055, 2.75), (.56, .01, .85), "#E9D9B4", "linen", r=0)
        for i, (dx, dz, r) in enumerate(((-.08, .14, .13), (.10, -.02, .11), (-.05, -.2, .15))):
            plate(circle(r, 30, 0, 0, r * .55), .003, ("#4C6B5C", "#8C4A32", "#2F4A4E")[i], "plaster", at=(x + dx, BACK - .064 - i * .003, 2.75 + dz), r=0)
    for x in (-.75, .75):                                            # a rope barrier
        cyl((x, -.25, .45), .02, .9, BRASS, "brass"); cyl((x, -.25, .015), .13, .03, BRASS, "brass"); ball((x, -.25, .93), .038, BRASS, "brass")
    tube([(-.75, -.25, .84), (-.4, -.25, .66), (0, -.25, .6), (.4, -.25, .66), (.75, -.25, .84)], .02, "#8C2F39", "velvet"); spots((-1.6, 0, 1.6), z=1.9, power=1.6)


def palace():
    """A royal hall in Huế: red and gold lacquer pillars, a throne, and lanterns."""
    RED, GOLD = "#8E1F1B", "#E0B04A"
    floor("#A8583A", "terrazzo"); shell("#6E1815", "velvet", ceiling="#7A1D18", cove="#FFB860")
    for x in (-1.5, 0, 1.5):                                         # carved panels
        for z, h in ((2.55, 1.3), (1.2, 1.1)):
            moulding(x, z, 1.18, h, GOLD); box((x, BACK - .012, z), (1.1, .012, h - .08), "#5A120F", "plaster", r=0)
            for i in range(6):
                for j in range(int(h * 4.4)):
                    a, b = x - .44 + i * .176, z - h / 2 + .17 + j * .2
                    tube([(a - .06, BACK - .025, b), (a, BACK - .025, b + .07), (a + .06, BACK - .025, b), (a, BACK - .025, b - .07), (a - .06, BACK - .025, b)], .005, GOLD, "brass", smooth=False)
    for x in (-1.22, 1.22):                                          # pillars with a golden dragon winding up
        cyl((x, .25, 1.85), .17, 3.7, RED, "lacquer"); cyl((x, .25, .08), .27, .16, "#D8CDBB", "stone"); cyl((x, .25, .2), .21, .08, GOLD, "brass"); cyl((x, .25, 3.35), .19, .12, GOLD, "brass")
        pts = [(x + .185 * math.cos(a * (1 if x < 0 else -1)), .25 + .185 * math.sin(a * (1 if x < 0 else -1)), .4 + a * .145) for a in np.linspace(0, 19, 150)]
        tube(pts, .036, GOLD, "brass", smooth=False, taper=[.4, 1, 1, 1, 1.2])
        for p in pts[4:-4:5]:
            q = np.array(p) - (x, .25, 0); n = q[:2] / np.linalg.norm(q[:2]); ball((p[0] + n[0] * .03, p[1] + n[1] * .03, p[2] + .03), (.022, .022, .035), GOLD, "brass")
        for i in range(4):
            a = i * math.pi / 2 + .4; ball((x + .21 * math.cos(a), .25 + .21 * math.sin(a), 2.2 + i * .3), (.08, .05, .03), "#F0CB78", "brass")
    for i, (w, h) in enumerate(((1.7, .14), (1.4, .28), (1.1, .42))):
        box((0, BACK - .45 + i * .06, h / 2), (w, .9 - i * .12, h), RED, "lacquer", r=.012); box((0, BACK - .905 + i * .12, h - .025), (w, .012, .03), GOLD, "brass", r=.003)
    y = BACK - .32; box((0, y, .72), (.72, .5, .08), GOLD, "brass", r=.02); box((0, y - .01, .79), (.62, .44, .08), "#C9912E", "velvet", r=.03); box((0, y, .55), (.64, .42, .28), RED, "lacquer", r=.01)
    back = [(-.36, 0), (.36, 0), (.40, .5), (.26, .78), (.12, .82), (0, .98), (-.12, .82), (-.26, .78), (-.40, .5)]
    plate(back, .05, GOLD, "brass", at=(0, y + .22, .75), r=.015); plate([(a * .8, b * .84 + .04) for a, b in back], .02, RED, "lacquer", at=(0, y + .185, .75), r=.004); cyl((0, y + .17, 1.28), .15, .02, "#F0CB78", "brass", rot=(90, 0, 0))
    for i in range(12):
        a = i * math.pi / 6; tube([(.17 * math.cos(a), y + .17, 1.28 + .17 * math.sin(a)), (.225 * math.cos(a), y + .17, 1.28 + .225 * math.sin(a))], .011, "#F0CB78", "brass", smooth=False)
    for s in (-1, 1):
        tube([(s * .36, y + .15, .98), (s * .38, y - .1, 1.0), (s * .37, y - .27, .92), (s * .35, y - .27, .76)], .025, GOLD, "brass")
    box((0, BACK - .06, 3.12), (1.5, .07, .42), GOLD, "brass", r=.015); box((0, BACK - .10, 3.12), (1.38, .02, .32), "#5A120F", "lacquer", r=.004); text("ĐẠI  VIỆT", (0, BACK - .115, 3.12), .2, "#F0CB78", "brass", depth=.012)
    for x in (-1.85, 1.85):                                          # porcelain on carved stands
        box((x, .55, .4), (.42, .4, .8), "#4A1D14", "lacquer", r=.012); lathe((x, .55, .8), [(.09, 0), (.12, .02), (.2, .2), (.2, .32), (.1, .46), (.08, .54), (.12, .62)], "#EDF2F3", "lacquer")
        for q, r in ((.12, .17), (.36, .19), (.5, .09)):
            tube([(x + r * math.cos(a), .55 + r * math.sin(a), .8 + q) for a in np.linspace(0, 2 * math.pi, 40)], .008, "#2E5B9A", smooth=False)
    for x in (-.62, .62):
        lathe((x, -.05, 2.95), [(.05, -.2), (.15, -.15), (.19, 0), (.15, .15), (.05, .2)], "#FF9A4A", "soft")
        for s in (-1, 1):
            cyl((x, -.05, 2.95 + s * .21), .07, .035, GOLD, "brass")
        tube([(x, -.05, 2.74), (x, -.05, 2.5)], .016, "#C0392B", "linen"); tube([(x, -.05, 3.17), (x, -.05, TOP)], .006, GOLD, "brass", smooth=False); light((x, -.2, 2.9), 12 if night() else 8, "#FFB45E", .15)
    rug(0, -.45, 1.5, 2.0, "#A3271F", GOLD); spots((-.4, .4), power=1.2, z=1.2)


ROOMS = dict(cafe=cafe, office=office, home=home, wardrobe=wardrobe, shop=shop, bedroom=bedroom, kitchen=kitchen, classroom=classroom, library=library, studio=studio, bank=bank, gym=gym, warehouse=warehouse, museum=museum, palace=palace)


# ------------------------------------------------------------------ outdoors, at golden hour

def open_air(low="#FFC27A", high="#1F7FDB", ground="#8FA866", finish="stone", hills_=("#8FB08A", "#7DA47C")):
    """Sky with soft clouds, far hills in haze, and the ground."""
    n = night(); a, b = ("#4A4F86", "#0E1434") if n else (low, high)
    me = bpy.data.meshes.new("sky"); me.from_pydata([(-24, 24, -3), (24, 24, -3), (24, 24, 20.5), (-24, 24, 20.5)], [], [(0, 1, 2, 3)])
    m = gradient(a, b); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new("sky", me))
    t, l = m.node_tree.nodes, m.node_tree.links                       # clouds: stretched noise over the gradient
    e = next(x for x in t if x.type == "EMISSION"); under = e.inputs[0].links[0].from_socket
    co, mp, z, r, mix = (t.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "ValToRGB", "Mix"))
    mp.inputs["Scale"].default_value = (5, 1, 12); z.inputs["Detail"].default_value = 6; z.inputs["Scale"].default_value = 1.1
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .52, .74
    r.color_ramp.elements[1].color = (.45, .45, .45, 1) if n else (.85, .85, .85, 1)
    mix.data_type = "RGBA"; sock = [i for i in mix.inputs if i.type == "RGBA"]; sock[1].default_value = (.12, .14, .32, 1) if n else (1, .95, .88, 1)
    l.new(co.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], z.inputs[0]); l.new(z.outputs[0], r.inputs[0]); l.new(r.outputs[0], mix.inputs[0]); l.new(under, sock[0]); l.new(next(o for o in mix.outputs if o.type == "RGBA"), e.inputs[0])
    if n:
        g = rand("stars")
        for _ in range(70):
            ball((g.uniform(-9, 9), 23, g.uniform(5, 15)), g.uniform(.015, .035), "#FFFFFF", "glow")
        ball((3.4, 22, 9.6), .75, "#FFF3D0", "glow")
    if ground:
        box((0, 8, -.05), (46, 30, .1), ground, finish, r=0)
    for i, c in enumerate(hills_ or ()):
        for x, w, h in ((-7 + i * 2, 5, 2.6 - i * .5), (1 + i * 3, 6, 3.2 - i * .6), (8 - i, 5, 2.3 - i * .3)):
            ball((x, 19 - i * 3, 0), (w, 1.5, h), "#26315C" if n else c, "leafy")


def grass(x0, x1, y0, y1, n, h=.12, colours=("#7E9C4B", "#92AE57", "#678A40"), key=0):
    """Blades of grass, as one mesh per colour."""
    g = rand("grass", key, x0)
    for c in colours:
        bm = bmesh.new()
        for _ in range(n // len(colours)):
            x, y, k, a = g.uniform(x0, x1), g.uniform(y0, y1), h * g.uniform(.6, 1.4), g.uniform(0, 3.14)
            dx, dy, bx, by = .006 * math.cos(a) * (1 + h), .006 * math.sin(a), g.uniform(-.4, .4) * k, g.uniform(-.3, .3) * k
            bm.faces.new([bm.verts.new(p) for p in ((x - dx, y - dy, 0), (x + dx, y + dy, 0), (x + bx * .5 + dx * .7, y + by * .5, k * .6), (x + bx, y + by, k), (x + bx * .5 - dx * .7, y + by * .5, k * .6))])
        me = bpy.data.meshes.new("grass"); bm.to_mesh(me); bm.free(); add(me, c, "leafy", smooth=False)


def flowers(points, colours=("#F3B6C0", "#FFFFFF", "#F2C14E", "#B79BE0"), h=.22):
    g = rand("flowers", len(points))
    for x, y in points:
        k, c = h * g.uniform(.7, 1.2), str(g.choice(colours)); tube([(x, y, 0), (x + .02, y, k)], .005, "#5E8C4C", smooth=False); ball((x + .02, y - .01, k), .016, "#F7D774")
        for i in range(5):
            a = i * 2 * math.pi / 5; ball((x + .02 + .028 * math.cos(a), y, k + .028 * math.sin(a)), (.02, .008, .02), c)


def silk_lantern(x, y, z, colour, k=1.0, top=None):
    lathe((x, y, z), [(.05 * k, -.18 * k), (.13 * k, -.12 * k), (.185 * k, 0), (.13 * k, .12 * k), (.05 * k, .18 * k)], colour, "lamp" if night() else "soft", n=16)
    for s in (-1, 1):
        cyl((x, y, z + s * .19 * k), .055 * k, .03 * k, "#4A2E1C", "wood")
    tube([(x, y, z - .2 * k), (x, y, z - .40 * k)], .014 * k, "#C0392B")
    if top:
        tube([(x, y, z + .2 * k), (x, y, top)], .004, "#3A2C25", smooth=False)
    if night():
        light((x, y - .22 * k, z), 3.5 * k, "#FFB560", .1)


def roof_tiles(x, y, z, w, d, rise, colour="#A9563A", side=0):
    """A sloping roof made of rows of round tiles. The front edge is at y, lower than the back."""
    for i in range(int(w / .13)):
        q = x - w / 2 + .065 + i * .13
        tube([(q, y, z), (q, y + d * .5, z + rise * .45), (q, y + d, z + rise)], .052, colour, "stone", smooth=False)
    box((x, y + d / 2, z + rise / 2 - .05), (w, math.hypot(d, rise), .04), "#6B3524", "stone", r=0, rot=(math.degrees(math.atan2(rise, d)), 0, 0))


def shophouse(x, y, w, h, colour, face=0, shutter="#35625A", key=0):
    """A yellow old-town house. face 0: towards the camera; -1 or 1: the wall of a street, seen from inside it."""
    n, g = night(), rand("house", key)
    p = (lambda u, v, z: (x + u, y - v, z)) if face == 0 else (lambda u, v, z: (x - face * v, y + u, z))
    b = lambda u, v, z, a, d, c, col, fin="matt", r=.006: box(p(u, v, z), (a, d, c) if face == 0 else (d, a, c), col, fin, r=r)
    b(0, -1, h / 2, w, 2, h, colour, "plaster", .01); b(0, .06, h - .1, w + .06, .16, .1, "#EFE3CC", "plaster"); b(0, .04, 1.98, w, .1, .07, "#EFE3CC", "plaster")
    for q in np.arange(-w / 2 + .06, w / 2, .12):                      # the edge of the tiled roof
        o = cyl(p(q, .13, h + .05), .05, .3, "#A9563A", "stone", rot=(78, 0, 0) if face == 0 else (0, -78 * face, 0), bevel=.004)
    for z in np.arange(2.62, h - .5, 1.05):
        for u in (-w * .24, w * .24):
            b(u, .0, z, .44, .06, .86, "#F0983A" if n else "#3A454C", "ember" if n else "shiny", 0); b(u, .03, z + .46, .56, .1, .05, "#EFE3CC", "plaster"); b(u, .06, z - .46, .56, .16, .05, "#EFE3CC", "plaster")
            for s in (-1, 1):
                b(u + s * .30, .05, z, .2, .035, .84, shutter, "wood")
                for i in range(7):
                    b(u + s * .30, .072, z - .33 + i * .11, .15, .012, .03, "#2A4F48" if shutter == "#35625A" else shutter, "wood", 0)
            if g.random() < .75:
                box(p(u, .15, z - .40), (.44, .10, .07) if face == 0 else (.10, .44, .07), "#7A4A30", "wood", r=.006)       # a box of flowers
                pink = str(g.choice(["#D9598C", "#E8799E", "#F2A93B", "#F4EDE6"]))
                for i in range(46):
                    q = p(u + g.uniform(-.21, .21), .15 + g.uniform(-.05, .09), z - .36 + g.uniform(0, .10)); leaf(q, g.uniform(.05, .08), g.uniform(-20, 60), g.uniform(0, 360), str(g.choice(["#5B8C4A", "#6FA552", "#47763C"])), .5)
                for i in range(12):
                    ball(p(u + g.uniform(-.20, .20), .17 + g.uniform(-.02, .09), z - .30 + g.uniform(-.05, .07)), (.021, .021, .018), pink)
    b(0, .0, .93, w * .8, .06, 1.8, "#E58A34" if n else "#4A3226", "ember" if n else "wood", 0)
    for u in np.linspace(-w * .4, w * .4, 6):
        b(u, .04, .93, .035, .05, 1.8, "#5E3B26", "wood", .003)
    c = str(g.choice(["#A8583A", "#2F6B5E", "#D9A94E"]))
    if face == 0:
        sheet(lambda u, v: (x - w * .46 + w * .92 * u, y - .05 - .55 * v, 1.92 - .32 * v + .012 * np.sin(u * 40)), 60, 6, c, "linen", thick=.012)
    else:
        sheet(lambda u, v: (x - face * (.05 + .55 * v), y - w * .46 + w * .92 * u, 1.92 - .32 * v + .012 * np.sin(u * 40)), 60, 6, c, "linen", thick=.012)
    if n:
        light(p(0, .5, 1.5), 5, "#FFB868", .2)


def cobbles(x0, x1, y0, y1, colour="#A79B8C", s=.26):
    g = rand("cobble")
    for j in range(int((y1 - y0) / s)):
        for i in range(int((x1 - x0) / (s * 1.4)) + 1):
            box((x0 + (i + .5 * (j % 2)) * s * 1.4, y0 + (j + .5) * s, -.01), (s * 1.4 - .012, s - .012, .05 + g.uniform(0, .008)), colour, "stone", r=.012)


def street():
    open_air(ground="#8D8274"); cobbles(-1.5, 1.5, -1.6, 6.5)
    for s, cs in ((-1, ("#E9B44C", "#E3A23F", "#D9C08A", "#E9B44C")), (1, ("#EBC06A", "#C97F55", "#E9B44C", "#DDB05A"))):
        for i, c in enumerate(cs):
            shophouse(s * 1.62, -.5 + i * 1.9, 1.84, (3.5, 4.2, 3.7, 4.4)[(i + (s > 0)) % 4], c, face=s, key=(s, i))
        box((s * 1.5, 2.4, .04), (.34, 8.4, .1), "#C9BDAA", "stone", r=.01)
    shophouse(-.8, 8.2, 1.6, 3.6, "#E3A23F", key="a"); shophouse(.85, 8.4, 1.7, 4.3, "#EBC06A", key="b"); tree((0, 7.6, 0), 2.1)
    for j, (y, z) in enumerate(((.2, 3.45), (1.6, 3.4), (3.2, 3.35), (5.0, 3.3))):
        xs = np.linspace(-1.55, 1.55, 30); f = lambda x: z - .26 * (1 - (x / 1.55) ** 2); tube([(x, y, f(x)) for x in xs], .006, "#3A2C25", smooth=False)
        for i, x in enumerate((-1.1, -.55, 0, .55, 1.1)):
            silk_lantern(x, y, f(x) - .3, ("#D9402F", "#F2A93B", "#3F9C8F", "#E9607A", "#F2C84E", "#7A5BC0")[(i * 2 + j) % 6], .95 - .05 * j)
    # a parked scooter and flower pots
    for y in (-.02, .72):
        cyl((1.12, y, .19), .19, .08, "#24262A", "matt", rot=(0, 90, 0)); cyl((1.12, y, .19), .10, .09, "#C9CDD2", "metal", rot=(0, 90, 0))
    sheet(lambda u, v: (1.12 + .13 * np.cos(np.pi * u), .25 + .62 * v, .30 + (.22 + .20 * np.sin(np.pi * np.clip(v * 1.1, 0, 1))) * np.sin(np.pi * u)), 20, 14, "#2F8F88", "lacquer", thick=.03); box((1.12, .55, .72), (.22, .55, .09), "#6A3B26", "leather", r=.04)
    box((1.12, .02, .55), (.26, .05, .62), "#2F8F88", "lacquer", r=.05, rot=(12, 0, 0)); tube([(1.12, .02, .4), (1.12, .1, .98)], .025, "#2F8F88", "lacquer"); tube([(.88, .16, 1.0), (1.12, .1, 1.02), (1.36, .16, 1.0)], .014, "#24262A", "metal"); ball((1.12, .04, .93), (.08, .06, .08), "#FFF0CC", "lit")
    for x, y, k in ((-1.22, .1, .75), (-1.2, 1.5, .85), (1.22, 1.7, .8)):
        plant(x, y, k, "#B8653F", "palm")


def park():
    open_air(ground="#7E9C4B", finish="leafy"); g = rand("park")
    sheet(lambda u, v: ((-.25 + .9 * np.sin(v * 2.6)) + (u - .5) * (1.7 - .9 * v), -1.8 + 10 * v, .012 + 0 * u), 8, 40, "#D9C6A2", "stone", thick=.01)
    for x, y, h, c in ((-1.95, 1.9, 4.6, "#6FA552"), (1.95, 2.4, 5.0, "#7DB05A"), (-3.2, 5, 5.2, "#5B9350"), (3.4, 6, 5.4, "#6FA552"), (-1.6, 8, 4.4, "#8CBB5E"), (1.9, 9.5, 4.2, "#E3A852"), (.1, 12, 4.4, "#6FA552"), (-4.4, 10, 5, "#D98F4A")):
        tree((x, y, 0), h, c)
    ball((-2.6, 6.8, -.05), (2.0, 1.7, .08), "#7FB6CF", "mirror")
    grass(-2.6, -.75, -1.6, 3, 5200, .13, key=1); grass(1.0, 2.8, -1.6, 3, 5200, .13, key=2)
    flowers([(g.uniform(.95, 2.0), g.uniform(-.9, 1.4)) for _ in range(34)] + [(g.uniform(-2.0, -1.0), g.uniform(-1.0, -.3)) for _ in range(14)])
    for i in range(4):                                               # a bench of oak and iron
        box((-1.35, .35 + i * .1, .46), (1.25, .085, .035), OAK, "woodx", r=.008)
    for i in range(3):
        box((-1.35, .73 + i * .02, .62 + i * .12), (1.25, .03, .09), OAK, "woodx", r=.008)
    for x in (-1.85, -.85):
        tube([(x, .32, 0), (x, .34, .44), (x, .72, .46), (x, .8, .95)], .02, "#23282B", "metal", smooth=False); tube([(x, .7, .45), (x, .78, 0)], .02, "#23282B", "metal", smooth=False)
    tube([(1.25, 1.0, 0), (1.25, 1.0, 2.75)], .028, "#23282B", "metal", smooth=False); lathe((1.25, 1.0, 2.75), [(.05, 0), (.11, .06), (.13, .3), (.03, .4)], "#FFE9C4", "glow" if night() else "lit"); cyl((1.25, 1.0, .06), .08, .12, "#23282B", "metal")
    if night():
        light((1.25, .8, 2.8), 60, "#FFC67E", .15); light((-1.3, -.5, 2.8), 30, "#FFC67E", .3)


def village():
    open_air(ground="#7E9C4B", finish="leafy", hills_=("#8FAFA0", "#7DA47C", "#6B9A62")); g = rand("village")
    for i in range(4):                                               # rice fields with banks, and water that mirrors the sky
        y = 2.6 + i * 2.0
        box((0, y + .9, .012), (22, 1.7, .02), "#9FB59A", "mirror", r=0); box((0, y - .02, .05), (22, .16, .12), "#7A6A42", "stone", r=.03); grass(-7, 7, y + .15, y + 1.75, 6000, .34 + .05 * i, ("#A9C24E", "#C3CC5C", "#8DB045"), key=i)
    grass(-2.8, -.62, -1.6, 2.4, 5200, .09, key=9); grass(.78, 2.9, -1.6, .8, 3200, .09, key=10)
    sheet(lambda u, v: (.1 + .25 * np.sin(v * 3) + (u - .5) * (1.3 - .3 * v), -1.8 + 4.3 * v, .012 + 0 * u), 8, 24, "#C9A775", "stone", thick=.01)
    # a house of brick and thatch
    box((1.85, 1.7, .9), (1.9, 1.5, 1.8), "#D9B878", "plaster", r=.01); box((1.85, 1.68, .12), (1.98, 1.56, .24), "#A3623F", "stone", r=.01)
    for i in range(5):
        for q in np.arange(.75, 3.0, .035):
            tube([(q + g.uniform(-.01, .01), .62 + i * .17, 1.76 + i * .17), (q, .92 + i * .17, 2.03 + i * .17)], .022, str(g.choice(["#C39A55", "#B0863F", "#D0AC68"])), "linen", smooth=False)
    box((1.55, .94, .85), (.62, .05, 1.35), "#5E3B26", "wood", r=.006); box((2.25, .94, 1.1), (.5, .05, .6), "#F0983A" if night() else "#4A3226", "ember" if night() else "wood", r=.006)
    for e in (-.18, -.06, .06, .18):
        box((2.25 + e, .905, 1.1), (.025, .03, .6), "#7A5232", "wood", r=.003)
    for x in (1.02, 2.0):
        cyl((x, .68, .9), .045, 1.8, "#7A5232", "wood")
    for i, (x, y, h) in enumerate(((-1.75, 1.3, 4.2), (-1.5, 1.6, 4.7), (-1.95, 1.7, 4.5), (-1.25, 1.35, 3.6), (-2.2, 1.4, 4.0))):       # bamboo
        q = np.array((g.uniform(.1, .5), 0, 0)); f = lambda t: np.array((x, y, 0)) + q * t ** 2 + np.array((0, 0, h * t))
        tube([f(t) for t in np.linspace(0, 1, 10)], .032, "#8DA84A", "lacquer", taper=[1, .8, .35])
        for t in np.linspace(.08, .92, 11):
            cyl(tuple(f(t)), .036 * (1 - .5 * t), .014, "#6C8636", "matt")
        for t in np.linspace(.35, 1, 16):
            for k in range(6):
                leaf(f(t) + g.normal(size=3) * .05, g.uniform(.2, .36), g.uniform(-35, 25), g.uniform(0, 360), str(g.choice(["#8FB04C", "#A6C45E", "#7A9E42"])), .13)
    lathe((-.98, .35, 0), [(.12, 0), (.25, .14), (.27, .32), (.18, .5), (.2, .54), (.17, .54), (.15, .5)], "#8C4A2E", "stone"); lathe((-1.4, .1, 0), [(.1, 0), (.19, .1), (.2, .24), (.14, .36), (.15, .39)], "#A3623F", "stone")
    flowers([(g.uniform(-2.0, -.8), g.uniform(-.9, 0)) for _ in range(12)], ("#F2C14E", "#FFFFFF"))
    if night():
        silk_lantern(1.02, .5, 1.5, "#F2A93B", .8); silk_lantern(2.0, .5, 1.5, "#D9402F", .8); light((-1.0, -.6, 2.6), 26, "#FFC67E", .3)


def market():
    open_air(ground="#8D8274"); cobbles(-1.6, 1.6, -1.6, 6); g = rand("market")
    for i, (x, c) in enumerate(((-2.6, "#E9B44C"), (-.85, "#D9C08A"), (.9, "#E3A23F"), (2.65, "#C97F55"))):
        shophouse(x, 6.2, 1.75, (3.9, 4.4, 3.7, 4.3)[i], c, key=("m", i))
    for s in (-1, 1):
        for row in range(2):
            x, y = s * 1.5, .2 + row * 2.2
            for q in np.arange(-.72, .73, .09):
                box((x + q, y - .38, .42), (.08, .03, .8), str(g.choice(["#8A5F41", "#7A4F33"])), "wood", r=.004)
            box((x, y, .4), (1.5, .7, .78), "#4A3226", "wood", r=.004)
            for e in (-.74, .74):
                tube([(x + e, y - .36, 0), (x + e, y - .36, 2.35)], .024, "#6A432B", "wood", smooth=False)
            sheet(lambda u, v, x=x, y=y: (x - .88 + 1.76 * u, y + .6 - 1.35 * v, 2.72 - .45 * v + .015 * np.sin(u * 50)), 80, 8, ("#A8583A", "#2F6B5E")[(row + (s > 0)) % 2], "linen", thick=.012)
            for t in range(2):                                       # baskets stepped up, full of fruit
                for q in range(3):
                    cx, cy, cz = x - .48 + q * .48, y - .18 + t * .3, .80 + t * .2
                    lathe((cx, cy, cz), [(.13, 0), (.2, .12), (.215, .125), (.2, .11)], "#C39A62", "linen"); k = int(g.integers(0, 6)); c = ("#D9822B", "#B5342B", "#8FAE4B", "#6E3B73", "#E3B24A", "#4F8A45")[k]
                    for i in range(17):
                        a, r = i * 2.4, .155 * math.sqrt(i / 17); ball((cx + r * math.cos(a), cy + r * math.sin(a), cz + .145 + .055 * (1 - i / 17)), (.046, .046, .044 if k != 5 else .06), c, "lacquer" if k != 5 else "leafy")
            ball((x, y - .1, 2.12), .05, "#FFE3B4", "glow"); tube([(x, y - .1, 2.16), (x, y - .1, 2.5)], .005, "#23282B", smooth=False); light((x, y - .15, 2.0), 22 if night() else 5, "#FFC67E", .1)
    for i, x in enumerate((-.9, -.3, .3, .9)):
        silk_lantern(x, 1.2, 3.35 - .1 * (i in (1, 2)), ("#D9402F", "#F2A93B", "#3F9C8F", "#E9607A")[i], .95)
    tube([(-1.8, 1.2, 3.75), (-.6, 1.2, 3.52), (.6, 1.2, 3.52), (1.8, 1.2, 3.75)], .006, "#3A2C25"); tree((-3.4, 4.4, 0), 4.4); tree((3.5, 4.6, 0), 4.6, "#7DB05A")


def citadel():
    open_air(ground="#B9A98E"); cobbles(-2.6, 2.6, -1.6, 3, "#BBAA90", .34); g = rand("citadel"); y = 3.3
    for j in range(10):                                              # walls of old brick
        for i in range(-10, 11):
            box(((i + .5 * (j % 2)) * .52, y, .16 + j * .27), (.512, .6, .262), str(g.choice(["#B98C62", "#AD7F57", "#C39A70", "#A5774F"])), "stone", r=.012)
    box((0, y - .05, 2.9), (11, .8, .13), "#E5D5B5", "stone", r=.02)
    for x, w, h in ((0, 1.15, 2.05), (-1.95, .8, 1.6), (1.95, .8, 1.6)):
        out = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 24)]
        plate([(a * 1.2, b * 1.06) for a, b in out], .10, "#E5D5B5", "stone", at=(x, y - .32, 0), r=.01); plate(out, .05, "#7A1D18", "wood", at=(x, y - .365, 0), r=0); box((x, y - .4, h * .43), (.02, .03, h * .84), "#3A120E", r=0)
        for i in range(4):
            for q in range(5):
                for s in (-1, 1):
                    ball((x + s * (.1 + i * w * .105), y - .4, .22 + q * h * .16), .022, BRASS, "brass")
    for i in range(-10, 11):                                         # balustrade
        box((i * .42, y - .3, 3.12), (.07, .07, .34), "#EFE3CC", "stone", r=.01)
    box((0, y - .3, 3.32), (9, .12, .06), "#EFE3CC", "stone", r=.01)
    for x in np.linspace(-1.5, 1.5, 6):
        cyl((x, y + .35, 3.55), .075, 1.3, "#8E1F1B", "lacquer")
    box((0, y + .9, 3.5), (3.2, .3, 1.2), "#5A120F", "wood", r=0)
    def hall(z, w, rise, d):
        roof_tiles(0, y - .25, z, w, d, rise, "#D9A03A")
        for s in (-1, 1):                                            # corners that curl up like a wing
            tube([(s * w * .36, y - .27, z - .02), (s * w * .5, y - .3, z + .02), (s * (w * .5 + .22), y - .34, z + .24)], .05, "#E9B94E", "brass", taper=[1, 1, .3])
        tube([(-w / 2, y - .3, z - .02), (w / 2, y - .3, z - .02)], .045, "#E9B94E", "brass", smooth=False)
    hall(4.1, 4.0, .62, .8); hall(4.95, 2.6, .6, .7); box((0, y + .4, 4.8), (2.2, .5, .5), "#8E1F1B", "wood", r=0); tube([(-1.3, y + .42, 5.58), (1.3, y + .42, 5.58)], .07, "#E9B94E", "brass", smooth=False)
    for s in (-1, 1):
        lathe((s * 1.62, .9, 0), [(.3, 0), (.36, .06), (.4, .36), (.44, .4), (.40, .41), (.38, .36)], "#2F4E7C", "stone"); cyl((s * 1.62, .9, .35), .385, .03, "#5A4330", "stone"); tube([(s * 1.62, .9, .4), (s * 1.55, .9, .85), (s * 1.72, .9, 1.2), (s * 1.58, .9, 1.65)], .05, "#6B4C36", "stone", taper=[1.2, .9, .5])
        for i, (dx, z, r) in enumerate(((-.2, 1.0, .2), (.18, 1.3, .22), (-.06, 1.72, .27))):
            ball((s * 1.62 + dx, .9, z), (r * 1.05, r * .84, r * .42), "#2F5B33", "leafy")
            q = rand("bonsai", s, i)
            for _ in range(620):
                a, e = q.uniform(0, 6.28), q.uniform(-.7, 1.45); leaf((s * 1.62 + dx + r * 1.2 * math.cos(a) * math.cos(e), .9 + r * .95 * math.sin(a) * math.cos(e), z + r * .5 * math.sin(e)), .062, q.uniform(-10, 55), q.uniform(0, 360), str(q.choice(["#4F8A45", "#66A04F", "#3F7540"])), .5)
        tube([(s * 1.06, 1.7, 0), (s * 1.06, 1.7, 3.6)], .028, "#8E1F1B", "lacquer", smooth=False)
        sheet(lambda u, v, s=s: (s * 1.06 + s * (.04 + .55 * u), 1.7 + .05 * np.sin(u * 7 + 3 * v), 3.5 - 1.15 * v), 24, 24, "#D9402F", "linen", thick=.008); sheet(lambda u, v, s=s: (s * 1.06 + s * (.12 + .39 * u), 1.68 + .05 * np.sin((.14 + .7 * u) * 7 + 3 * (.12 + .76 * v)), 3.36 - .87 * v), 24, 24, "#F0C24F", "linen", thick=.008)
    if night():
        for x in (-1.0, 1.0):
            light((x, 1.9, .5), 60, "#FFB560", .3, aim=(x, 3.2, 3.4))
        for x in (-.7, .7):
            silk_lantern(x, 2.7, 2.35, "#D9402F", 1.1)


def beach():
    open_air(low="#FFC79A", ground=None, hills_=("#8FAFB8", "#7DA4A0")); n = night(); g = rand("beach")
    sheet(lambda u, v: (-12 + 24 * u, 2.0 + 19 * v, -.06 + (.05 * np.sin(v * 90 + 2 * np.sin(u * 14)) + .02 * np.sin(u * 60)) * (.4 + v)), 200, 150, "#1E3A6B" if n else "#3FA3B5", "lacquer", thick=0)
    sheet(lambda u, v: (-8 + 16 * u, -4.5 + 7.4 * v, .10 - .22 * v ** 3 + .012 * np.sin(u * 60 + v * 22) + .01 * np.sin(v * 70 + u * 9)), 160, 90, "#E9CFA0", "stone", thick=0)
    for i in range(3):                                               # lines of foam
        sheet(lambda u, v, i=i: (-8 + 16 * u, 2.25 + i * .8 + .16 * np.sin(u * 22 + i) + .1 * v * (1 + .6 * np.sin(u * 70)), .004 + .03 * np.sin(np.pi * v)), 240, 5, "#FFFFFF", "matt", thick=.004)
    for s, x, lean, h in ((-1, -1.75, .55, 4.1), (1, 1.95, -.7, 4.5)):
        f = lambda t: np.array((x + lean * t ** 1.6, 1.0, h * t)); tube([f(t) for t in np.linspace(0, 1, 12)], .085, "#9C7A58", "stone", taper=[1.4, .9, .7])
        for t in np.linspace(.04, .96, 22):
            cyl(tuple(f(t)), .088 * (1.25 - .5 * t), .016, "#7E5F42", "stone")
        top = f(1)
        for i in range(13):
            a, m = i * 137.5, g.uniform(1.0, 1.4); d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)) * .8, 0)); lift = g.uniform(.2, .75)
            q = lambda t: top + d * m * t + np.array((0, 0, lift * t - 1.05 * t * t)); tube([q(t) for t in np.linspace(0, 1, 8)], .012, "#6A8E3A")
            for t in np.linspace(.1, 1, 24):
                for e in (-1, 1):
                    leaf(q(t), .34 * (1.1 - .6 * t), -38, a - 90 + e * 58, ("#5F9150", "#6FA552")[i % 2], .2)
        for i in range(4):
            ball(tuple(top + (.11 * math.cos(i * 1.6), .11 * math.sin(i * 1.6), -.1)), .085, "#7A5232", "stone")
    tube([(-1.0, .75, 0), (-1.05, .75, 1.95)], .02, OAK, "wood", smooth=False)                       # a parasol, two wooden loungers
    a0 = lambda u: u * 2 * np.pi
    sheet(lambda u, v: (-1.05 + .82 * v * np.cos(a0(u)), .75 + .82 * v * np.sin(a0(u)), 2.0 - .34 * v ** 1.6 - .02 * np.abs(np.sin(u * 8 * np.pi)) * v), 97, 10, "#F3EADB", "linen", thick=.01)
    for x in (-1.45, -.62):
        box((x, .1, .30), (.52, 1.05, .05), OAK, "woody", r=.01); box((x, .1, .35), (.48, 1.0, .07), "#F3EADB", "linen", r=.03); box((x, .72, .55), (.48, .07, .6), "#F3EADB", "linen", r=.03, rot=(-32, 0, 0)); box((x, .62, .46), (.34, .08, .14), "#A8583A", "linen", r=.03, rot=(-32, 0, 0))
        for e in (-.22, .22):
            for b in (-.38, .5):
                box((x + e, b, .15), (.04, .04, .3), OAK, "wood", r=.004)
    table(-1.04, .25, .14, .42, OAK, "wood"); lathe((-1.04, .25, .435), [(.03, 0), (.045, .13), (.04, .13), (.026, .01)], "#F2A93B", "lacquer")
    for x, y, r in ((1.35, .1, .035), (1.55, -.2, .028), (.95, .35, .03)):
        ball((x, y, .11), (r * 1.4, r, r * .7), "#F6E3D0", "lacquer")
    if n:
        for x in (-1.9, 1.1):
            light((x, .1, 2.4), 32, "#FFC67E", .3)
        for i in range(12):
            ball((-1.6 + i * .3, .95, 2.75 - .3 * math.sin(i * math.pi / 11)), .03, "#FFD9A0", "glow")


OUTDOORS = dict(street=street, park=park, village=village, market=market, citadel=citadel, beach=beach)
