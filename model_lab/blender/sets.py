"""The places where stories happen, built as small stage sets, in daylight and in the evening.

  python sets.py --out ../../assets/places [--only cafe market] [--night]

Units are metres. The back wall stands at y = 0 and the camera at y = -4.2, so about 3.4 m of wall is visible,
from the floor up to 3.9 m. The character stands in front, in the middle or left: keep the interesting things
beside and above them.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fox_model import lin  # noqa: E402
import premium  # noqa: E402
from kit import ball, box, circle, cyl, gradient, lathe, light, paint, plate, rand, rounded, sheet, text, tube  # noqa: E402

W, H = 1600, 2160              # wider than the video, so the camera can look around
NIGHT = False


# ------------------------------------------------------------------ parts shared by several sets

def room(wall, floor, trim="#F6F1E7", low=None, tiles=0, planks=False):
    """Back wall, two side walls, and a floor. `low` paints the lower part of the wall."""
    box((0, 0.06, 2.2), (6, 0.12, 4.8), wall, r=0)
    for s in (-1, 1):
        box((s * 2.0, -2, 2.2), (0.12, 4.2, 4.8), wall, r=0)
    if low:
        box((0, -0.012, 0.5), (4, 0.03, 1.0), low, r=0.005)
        box((0, -0.03, 1.02), (4, 0.06, 0.05), trim, r=0.01)
    box((0, -0.025, 0.06), (4, 0.05, 0.12), trim, r=0.01)
    box((0, -2.5, -0.05), (6, 6, 0.1), floor, r=0)
    if planks:
        for i in range(-9, 10):
            box((i * 0.22, -2.5, 0.001), (0.008, 6, 0.004), "#5B4231", r=0)
    for i in range(-tiles, tiles + 1):
        box((i * 0.45, -2.5, 0.001), (0.012, 6, 0.004), trim, r=0)
        box((0, -0.3 - (i + tiles) * 0.45, 0.001), (6, 0.012, 0.004), trim, r=0)


def sky(low, high):
    """A painted sky: light by itself, so sun and shadows do not touch it."""
    me = bpy.data.meshes.new("sky")
    me.from_pydata([(-13, 9, -.5), (13, 9, -.5), (13, 9, 10), (-13, 9, 10)], [], [(0, 1, 2, 3)])
    me.materials.append(gradient(low, high))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("sky", me))


def hills(x, z, w, h, items, colour="#8CC57A", y=-.035):
    """Rounded bushes cut off at the window sill."""
    for i, (dx, r) in enumerate(items):
        plate([(r * w * math.cos(a), r * h * math.sin(a)) for a in np.linspace(0, math.pi, 24)], .004, colour, at=(x + dx * w, y - .006 * i, z), r=0)


def outdoors(ground="#9CCB6B", day=("#BFE4F7", "#6DB8EC"), night=("#33437A", "#131A3C")):
    low, high = night if NIGHT else day
    sky(low, high)
    box((0, 2, -0.05), (26, 16, 0.1), ground, r=0)
    if NIGHT:
        g = rand("stars")
        for _ in range(60):
            ball((g.uniform(-4, 4), 8.8, g.uniform(3.2, 9)), 0.018, "#FFFFFF", "glow")
        ball((1.9, 8.6, 6.4), 0.42, "#FFF3C4", "soft")
    else:
        for x, z, k in ((-1.9, 6.4, 1.0), (2.2, 7.3, .8), (.6, 5.3, .5)):
            for dx, r in ((-.55, .26), (0, .42), (.5, .30)):
                plate([(r * 1.4 * k * math.cos(a), max(-.12 * k, r * k * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40)], .02, "#FFFFFF", "glow", at=(x + dx * k, 8.7, z), r=0)


def window(x, z, w, h, frame="#FFFFFF", view="#BFE3F5"):
    c = "#1E2A55" if NIGHT else view
    box((x, -0.02, z), (w, 0.03, h), c, "soft", r=0)
    if NIGHT:
        g = rand("w", x)
        for _ in range(9):
            box((x + g.uniform(-.42, .42) * w, -0.04, z - h * g.uniform(.1, .42)), (.05, .01, .07), "#FFD37A", "glow", r=0)
    else:
        ball((x - w * .2, -.03, z + h * .2), (w * .18, .01, h * .06), "#FFFFFF", "soft")
        hills(x, z - h / 2, w, h, ((-.28, .2), (.05, .27), (.3, .18)))
    for a, b, p, q in ((x - w / 2, z, .06, h), (x + w / 2, z, .06, h), (x, z + h / 2, w + .06, .06), (x, z - h / 2, w + .14, .08), (x, z, .035, h), (x, z, w, .035)):
        box((a, -.06, b), (p, .07, q), frame, r=.012)


def pendant(x, y, z, colour, r=0.2, top=4.4):
    tube([(x, y, z + .1), (x, y, top)], .008, "#2B2B2B", smooth=False)
    lathe((x, y, z), [(.04, .20), (.07, .17), (r, 0), (r - .012, 0), (.05, .15)], colour, "shiny")
    ball((x, y, z + .03), .065, "#FFE9B8", "glow")
    light((x, y, z - .08), 26 if NIGHT else 9, "#FFCF8A", .12)


def plant(x, y, z=0.0, k=1.0, pot="#E9E2D6", leaf="#4E9A55", kind="leafy"):
    lathe((x, y, z), [(.11 * k, 0), (.16 * k, .26 * k), (.17 * k, .28 * k), (.14 * k, .28 * k), (.13 * k, .24 * k)], pot, "shiny")
    g = rand("plant", x, z)
    for i in range(13):
        a, t = i * 2.4 + g.uniform(-.2, .2), g.uniform(.35, 1.0)
        tip = np.array((math.cos(a) * .34 * t, math.sin(a) * .22 * t, (.52 + .42 * (1 - t) + g.uniform(0, .12)))) * k
        base = np.array((x, y, z + .24 * k))
        if kind == "leafy":
            tube([base, base + tip * (.45, .45, .75), base + tip], .010 * k, leaf)
            ball(tuple(base + tip), (.095 * k, .025 * k, .15 * k), leaf, "shiny", rot=(math.degrees(math.sin(a)) * .4, 60 * math.cos(a), 0))
        else:
            tube([base, base + tip * (.5, .5, .9), base + tip * (1.5, 1.5, .8)], .03 * k, leaf, taper=[1, .8, .1])


def books(x, y, z, width, key, tall=.24):
    g, at = rand("books", key), x
    while at < x + width - .03:
        t, h = g.uniform(.028, .055), tall * g.uniform(.72, 1)
        box((at + t / 2, y, z + h / 2), (t * .94, .17, h), str(g.choice(["#D65745", "#2F6F8F", "#E8B04A", "#4F8A5B", "#7A5BA6", "#F0E6D2", "#C9743F", "#24324F"])), r=.006)
        at += t


def shelf(x, z, w, y=-.13, colour="#B9835A", d=.26):
    box((x, y, z), (w, d, .045), colour, r=.01)


def frame(x, z, w, h, art, border="#3A2C25"):
    box((x, -.025, z), (w, .04, h), border, r=.008)
    box((x, -.045, z), (w - .06, .02, h - .06), "#FBF6EC", r=0)
    for c, dx, dz, a, b in art:
        ball((x + dx * w, -.058, z + dz * h), (a * w, .004, b * h), c)


def bunting(z, colours, y=-.25, w=2.9):
    xs = np.linspace(-w / 2, w / 2, 40)
    f = lambda x: z - .22 * (1 - (2 * x / w) ** 2)
    tube([(x, y, f(x)) for x in xs], .006, "#6B5A4A", smooth=False)
    for i, x in enumerate(np.linspace(-w / 2 + .12, w / 2 - .12, 11)):
        plate([(-.095, 0), (.095, 0), (0, -.2)], .008, colours[i % len(colours)], at=(x, y - .01, f(x)))


def lantern(x, y, z, colour, k=1.0):
    """A silk lantern from Hội An."""
    lathe((x, y, z), [(.05 * k, -.18 * k), (.13 * k, -.12 * k), (.19 * k, 0), (.13 * k, .12 * k), (.05 * k, .18 * k)], colour, "soft" if not NIGHT else "glow")
    for s in (-1, 1):
        cyl((x, y, z + s * .19 * k), .055 * k, .03 * k, "#5A3A22")
    tube([(x, y, z - .2 * k), (x, y, z - .38 * k)], .016 * k, colour)
    tube([(x, y, z + .2 * k), (x, y, z + 1.5)], .005, "#3A2C25", smooth=False)
    if NIGHT:
        light((x, y - .1, z), 5, colour, .15)


def tree(x, y, h, crown="#5FA657", trunk="#7B5638", k=1.0):
    tube([(x, y, -.1), (x + .05 * k, y, h * .5), (x, y, h)], .11 * k, trunk, taper=[1.3, .9, .6])
    for dx, dz, r in ((0, .35, .62), (-.48, .05, .46), (.48, .1, .48), (.1, .75, .42)):
        ball((x + dx * k, y + abs(dx) * .3, h + dz * k), (r * k, r * k * .85, r * k * .85), crown, "fabric")


def person(x, y, z, shirt, skin="#D9A47C", hair="#2C211E", k=1.0):
    """Somebody in the background: simple and faceless, so nobody looks away from the presenter."""
    ball((x, y, z + 1.42 * k), (.155 * k, .15 * k, .175 * k), skin)
    ball((x, y + .03 * k, z + 1.48 * k), (.168 * k, .155 * k, .15 * k), hair)
    lathe((x, y, z), [(.17 * k, .62 * k), (.21 * k, .95 * k), (.20 * k, 1.14 * k), (.07 * k, 1.27 * k), (.06 * k, 1.3 * k)], shirt, "fabric")
    for s in (-1, 1):
        tube([(x + s * .19 * k, y, z + 1.12 * k), (x + s * .27 * k, y - .04, z + .9 * k), (x + s * .2 * k, y - .16, z + .72 * k)], .052 * k, shirt)
        tube([(x + s * .08 * k, y, z + .66 * k), (x + s * .09 * k, y, z)], .075 * k, "#39435A", smooth=False)


# ------------------------------------------------------------------ the sets

def cafe():
    room("#E9CBA5", "#A5714A", low="#2F6B5E", planks=True)
    for z, k in ((1.95, 0), (2.5, 1)):                          # shelves of cups, jars, and bags behind the bar
        shelf(.72, z, 1.05)
        for i in range(5):
            x = .31 + i * .2
            if (i + k) % 3 == 0:
                lathe((x, -.13, z + .02), [(.06, 0), (.075, .05), (.075, .2), (.05, .23), (.05, .27)], "#B7793F", "shiny")
            elif (i + k) % 3 == 1:
                lathe((x, -.13, z + .02), [(.04, 0), (.07, .1), (.062, .1), (.035, .015)], "#FFFFFF", "shiny")
                tube([(x + .06, -.13, z + .1), (x + .11, -.13, z + .08), (x + .055, -.13, z + .045)], .009, "#FFFFFF")
            else:
                box((x, -.13, z + .13), (.12, .1, .22), "#6E3B25", r=.015); box((x, -.185, z + .12), (.08, .01, .07), "#F4E3C3", r=0)
    box((.75, -.62, .55), (1.3, .5, 1.1), "#8A5638", r=.02); box((.75, -.62, 1.12), (1.42, .6, .07), "#F0E2CC", "shiny", r=.02)
    for i in range(6):
        box((.2 + i * .22, -.88, .55), (.18, .02, .85), "#9C6544", r=.01)
    box((.98, -.6, 1.38), (.52, .36, .42), "#C43D34", "shiny", r=.05); box((.98, -.79, 1.33), (.4, .03, .2), "#D9DDE2", "metal", r=.02)    # coffee machine
    for x in (.88, 1.08):
        tube([(x, -.8, 1.4), (x, -.9, 1.38)], .02, "#2A2A2A"); cyl((x, -.86, 1.2), .035, .07, "#FFFFFF", "shiny")
    box((-.72, -.03, 2.35), (.86, .05, 1.15), "#5B3A27", r=.02); box((-.72, -.06, 2.35), (.76, .03, 1.05), "#26352F", r=.01)       # menu board
    text("CÀ PHÊ", (-.72, -.085, 2.72), .15, "#FFE7BB"); tube([(-1.0, -.08, 2.58), (-.44, -.08, 2.58)], .006, "#FFE7BB", smooth=False)
    for i in range(4):
        z = 2.44 - i * .15
        tube([(-1.02, -.08, z), (-1.02 + .28 + .06 * (i % 2), -.08, z)], .012, "#E9E4D8", smooth=False); tube([(-.52, -.08, z), (-.42, -.08, z)], .012, "#FFC45E", smooth=False)
    cyl((-.95, -.8, .72), .36, .05, "#C98F5E", bevel=.02); cyl((-.95, -.8, .36), .035, .7, "#2F2F33", "metal")
    lathe((-1.02, -.86, .75), [(.035, 0), (.06, .09), (.053, .09), (.03, .012)], "#FFFFFF", "shiny"); plant(-1.24, -.3, 0, 1.35)
    for x in (-.85, 0.05, .85):
        pendant(x, -.6, 3.05, "#2F6B5E")


def shop():
    room("#F4DDD0", "#D9C3A5", low=None, tiles=6)
    for s, x in ((0, -.86), (1, .86)):
        box((x, -.02, 1.75), (.98, .04, 2.7), "#C98F5E", r=.01)
        for i, z in enumerate((.75, 1.3, 1.85, 2.4, 2.95)):
            shelf(x, z, .96, colour="#E8C49A")
            g = rand("shop", s, i)
            for q in range(4):
                c = str(g.choice(["#E4574C", "#3E8EA8", "#F2B84B", "#6BAA75", "#8C6BB1", "#F7F1E3"]))
                a = x - .36 + q * .24
                [lambda: box((a, -.14, z + .13), (.16, .14, .22), c, r=.02), lambda: cyl((a, -.14, z + .12), .07, .19, c, "shiny"),
                 lambda: lathe((a, -.14, z + .02), [(.05, 0), (.075, .08), (.06, .17), (.025, .2), (.025, .25)], c, "shiny")][(q + i) % 3]()
    box((0, -.05, 3.5), (2.5, .08, .42), "#C8443A", "shiny", r=.05); text("CỬA HÀNG", (0, -.11, 3.5), .26, "#FFF6E3", "soft")
    box((.78, -.8, .5), (1.0, .5, 1.0), "#FFFFFF", r=.03); box((.78, -.8, 1.03), (1.08, .58, .06), "#C98F5E", r=.02)
    box((.98, -.8, 1.17), (.32, .26, .18), "#2B3346", r=.03); box((.98, -.86, 1.33), (.3, .04, .2), "#7CC4F5", "soft", r=.02, rot=(-15, 0, 0))
    for i, c in enumerate(("#F2B84B", "#E4574C")):
        box((.42 + i * .2, -.86, 1.17), (.16, .1, .2), c, r=.01); tube([(.38 + i * .2, -.86, 1.27), (.42 + i * .2, -.86, 1.36), (.46 + i * .2, -.86, 1.27)], .007, "#5B4231")
    plant(-1.2, -.6, 0, 1.2)
    for x in (-.8, 0, .8):
        pendant(x, -.7, 3.75, "#F2B84B", .16)


def office():
    room("#DCE6EA", "#8D97A5")
    window(-.72, 2.25, 1.05, 1.75); box((.78, -.03, 2.35), (1.05, .05, .95), "#FFFFFF", "shiny", r=.02)               # whiteboard with sticky notes
    for i, c in enumerate(("#FFD54F", "#FF8A80", "#80CBC4", "#FFD54F", "#90CAF9", "#FF8A80")):
        box((.42 + (i % 3) * .2, -.065, 2.62 - (i // 3) * .2), (.15, .01, .15), c, r=0, rot=(0, (-1) ** i * 4, 0))
    tube([(1.0, -.07, 2.1), (1.08, -.07, 2.3), (1.14, -.07, 2.2), (1.24, -.07, 2.6)], .012, "#2F80ED", smooth=False); tube([(.36, -.07, 2.08), (.84, -.07, 2.08)], .01, "#9AA3B2")
    box((.72, -.65, .98), (1.3, .6, .06), "#D9A877", r=.02)
    for x in (.15, 1.28):
        box((x, -.65, .48), (.05, .5, .95), "#3B4252", r=.01)
    box((.86, -.6, 1.42), (.72, .04, .44), "#23283A", "shiny", r=.02); box((.86, -.625, 1.42), (.66, .02, .38), "#6FB4F0", "soft", r=.01); box((.86, -.58, 1.12), (.08, .05, .2), "#9AA3B2", "metal")
    for i, h in enumerate((.08, .14, .11, .2)):
        box((.66 + i * .12, -.64, 1.28 + h / 2), (.07, .01, h), "#FFFFFF", "soft", r=0)
    lathe((.3, -.75, 1.01), [(.04, 0), (.045, .11), (.038, .11), (.033, .01)], "#E4574C", "shiny"); books(.22, -.52, 1.01, .22, "office", .2)
    cyl((0, -.03, 3.45), .24, .05, "#FFFFFF", "shiny", rot=(90, 0, 0)); tube([(0, -.07, 3.45), (0, -.07, 3.6)], .012, "#23283A"); tube([(0, -.07, 3.45), (.1, -.07, 3.42)], .012, "#E4574C")
    plant(-1.15, -.5, 0, 1.7)
    for x in (-.6, .6):
        box((x, -.8, 4.0), (.9, .16, .05), "#FFFFFF", "glow", r=.01)


def home():
    room("#CFE0D2", "#C69A6B", planks=True)
    window(.72, 2.35, 1.05, 1.5); box((.72, -.08, 3.2), (1.5, .05, .06), "#8A5A35", r=.02)
    for s in (-1, 1):
        sheet(lambda u, v, s=s: (.72 + s * .66 + (u - .5) * .3, -.13 + .035 * np.sin(u * 22), 3.18 - v * 1.75), 30, 8, "#F3E3C8")
    box((-.55, -.5, .45), (1.55, .62, .4), "#E08A5B", "fabric", r=.12); box((-.55, -.2, .85), (1.6, .22, .75), "#E08A5B", "fabric", r=.1)          # sofa
    for x in (-1.32, .24):
        box((x, -.5, .62), (.22, .66, .5), "#D67D4E", "fabric", r=.1)
    for x, c, a in ((-1.0, "#F4D9A0", 14), (-.1, "#4F8A8B", -12)):
        box((x, -.42, .86), (.4, .14, .38), c, "fabric", r=.07, rot=(-12, a, 0))
    frame(-.78, 2.35, .62, .78, [("#F2B84B", 0, .12, .16, .13), ("#6BAA75", -.1, -.22, .3, .14), ("#3E8EA8", .15, -.26, .25, .1)]); frame(-.2, 2.55, .34, .44, [("#E4574C", 0, 0, .22, .2)]); frame(-.2, 2.05, .34, .4, [("#7A5BA6", 0, -.05, .24, .18)])
    tube([(1.18, -.5, 0), (1.18, -.5, 1.72)], .018, "#3A2C25", smooth=False); cyl((1.18, -.5, .02), .17, .04, "#3A2C25"); lathe((1.18, -.5, 1.62), [(.24, 0), (.15, .32), (.14, .32), (.23, 0)], "#FFE8BD", "glow" if NIGHT else "soft")
    light((1.18, -.55, 1.7), 40 if NIGHT else 8, "#FFCF8A", .15); cyl((.78, -1.0, .38), .32, .05, "#A8703F", bevel=.02); cyl((.78, -1.0, .19), .04, .36, "#A8703F"); plant(.78, -1.0, .4, .55)


def bedroom():
    room("#B9C3E6" if not NIGHT else "#8E99C9", "#B98E66", planks=True)
    window(0.72, 2.45, .95, 1.4)
    for s in (-1, 1):
        sheet(lambda u, v, s=s: (.72 + s * .6 + (u - .5) * .28, -.13 + .035 * np.sin(u * 20), 3.25 - v * 1.7), 30, 8, "#5E6FB0")
    box((-.35, -.1, 1.0), (1.75, .12, 1.25), "#7D5A3E", r=.08); box((-.35, -.9, .42), (1.7, 1.6, .32), "#FFFFFF", "fabric", r=.1); box((-.35, -1.15, .56), (1.76, 1.2, .16), "#F2A7A0", "fabric", r=.07)
    for x in (-.78, .08):
        box((x, -.34, .76), (.62, .2, .4), "#FFFFFF", "fabric", r=.1, rot=(-20, 0, 0))
    box((.95, -.35, .34), (.5, .42, .66), "#A8784F", r=.02); lathe((.98, -.35, .67), [(.09, 0), (.05, .08), (.03, .22)], "#F2B84B", "shiny"); lathe((.98, -.35, .88), [(.17, 0), (.11, .2), (.1, .2), (.16, 0)], "#FFE8BD", "glow" if NIGHT else "soft")
    light((.98, -.45, .95), 30 if NIGHT else 6, "#FFC27A", .12); cyl((.76, -.45, .78), .07, .035, "#E4574C", "shiny", rot=(90, 0, 0))
    frame(-.78, 2.5, .5, .62, [("#FFE08A", .1, .15, .16, .13), ("#5E6FB0", 0, -.25, .4, .16)]); frame(-.15, 2.6, .36, .46, [("#F2A7A0", 0, 0, .24, .2)])
    g = rand("fairy"); xs = np.linspace(-1.35, 1.35, 30)
    tube([(x, -.1, 3.55 - .16 * abs(math.sin(x * 2.4))) for x in xs], .006, "#4A4A5A", smooth=False)
    for x in xs[::2]:
        ball((x, -.12, 3.52 - .16 * abs(math.sin(x * 2.4))), .026, "#FFE3A0", "glow")


def wardrobe():
    room("#F3D6D3", "#E2C9AE", planks=False)
    for x0, x1, z in ((-1.6, -.36, 2.55), (.36, 1.6, 2.75)):                    # clothes rails
        tube([(x0, -.45, 0), (x0, -.45, z), (x1, -.45, z), (x1, -.45, 0)], .02, "#D7A64A", "metal", smooth=False)
    def garment(x, z, c, kind):
        tube([(x, -.45, z + .03), (x + .02, -.45, z + .08), (x, -.45, z + .1)], .006, "#8A8A8A", "metal")
        L = {"dress": 1.15, "shirt": .72, "coat": 1.25, "skirt": .8}[kind]
        out = {"dress": [(-.05, 0), (-.17, -.06), (-.13, -.42), (-.25, -L), (.25, -L), (.13, -.42), (.17, -.06), (.05, 0)], "shirt": [(-.05, 0), (-.2, -.07), (-.27, -.5), (-.19, -.52), (-.16, -.24), (-.17, -L), (.17, -L), (.16, -.24), (.19, -.52), (.27, -.5), (.2, -.07), (.05, 0)],
               "coat": [(-.06, 0), (-.21, -.06), (-.27, -.72), (-.2, -.74), (-.22, -L), (.22, -L), (.2, -.74), (.27, -.72), (.21, -.06), (.06, 0)], "skirt": [(-.13, 0), (-.27, -L), (.27, -L), (.13, 0)]}[kind]
        plate(out, .07, c, "fabric", at=(x, -.45, z), rot=(0, 0, 58), r=.02)
        if kind in ("shirt", "coat"):
            plate([(-.05, 0), (0, -.14), (.05, 0)], .09, "#FFFFFF", "fabric", at=(x, -.45, z), rot=(0, 0, 58))
    for i, (c, q) in enumerate((("#C2475A", "dress"), ("#F5EBDD", "shirt"), ("#3E6E8E", "shirt"), ("#C39A68", "coat"), ("#E9B44C", "dress"), ("#4B5D4A", "coat"), ("#F2A7A0", "shirt"))):
        garment(-1.46 + i * .155, 2.46, c, q)
    for i, (c, q) in enumerate((("#8E1230", "dress"), ("#24324F", "coat"), ("#F7F1E3", "dress"), ("#7A9E7E", "shirt"), ("#E08A5B", "skirt"))):
        garment(.56 + i * .19, 2.66, c, q)
    shelf(-.75, 3.05, 1.25, colour="#FFFFFF"); shelf(.85, 3.25, 1.1, colour="#FFFFFF")
    for x, z, c in ((-1.1, 3.17, "#E9D3B4"), (.6, 3.37, "#2B2B33"), (-.42, 3.17, "#C2475A")):                       # hats and bags
        cyl((x, -.14, z - .08), .17, .02, c); cyl((x, -.14, z), .1, .15, c, bevel=.04); cyl((x, -.14, z - .05), .104, .035, "#7A2F45")
    for x, z, c in ((-.76, 3.2, "#A8573A"), (1.12, 3.4, "#7A2F45")):
        box((x, -.14, z), (.26, .12, .2), c, "shiny", r=.03); tube([(x - .08, -.14, z + .1), (x, -.14, z + .25), (x + .08, -.14, z + .1)], .012, c); box((x, -.21, z + .02), (.05, .01, .04), "#E8B04A", "metal", r=0)
    for i, c in enumerate(("#C2475A", "#24324F", "#E8B04A")):                                                      # shoes
        for d in (0, .11):
            box((.55 + i * .33 + d, -.6, .1), (.085, .22, .08), c, "shiny", r=.035); box((.55 + i * .33 + d, -.5, .06), (.03, .03, .12), c, "shiny", r=0)
    box((-.0, -.05, 1.75), (.52, .06, 1.9), "#D7A64A", "metal", r=.03); box((0, -.085, 1.75), (.44, .02, 1.8), "#CFE6EE", "soft", r=.02)
    for z in np.linspace(.95, 2.55, 6):
        for s in (-1, 1):
            ball((s * .3, -.09, z), .04, "#FFF1CF", "glow")
    light((0, -.7, 3.4), 40, "#FFE7CF", .4)


def kitchen():
    room("#F7ECD3", "#CDB79A", tiles=6)
    box((0, -.01, 1.45), (4, .02, .9), "#FFFFFF", "shiny", r=0)
    for i in range(-9, 10):
        box((i * .15, -.022, 1.45), (.008, .006, .9), "#D9DCD6", r=0)
    for i in range(6):
        box((0, -.022, 1.02 + i * .17), (4, .006, .008), "#D9DCD6", r=0)
    box((0, -.35, .48), (3.6, .6, .92), "#4F8A8B", r=.02); box((0, -.36, .97), (3.7, .68, .06), "#F3E9DA", "shiny", r=.015)
    for x in (-1.05, -.45, .15, .75, 1.3):
        box((x, -.66, .5), (.54, .02, .78), "#5B9A9B", r=.015); tube([(x + .18, -.69, .72), (x + .18, -.69, .56)], .012, "#D7A64A", "metal")
    window(0, 2.55, .9, 1.05)
    for x in (-1.0, 1.0):
        box((x, -.2, 2.65), (.8, .38, 1.0), "#4F8A8B", r=.02); box((x, -.4, 2.65), (.7, .02, .9), "#5B9A9B", r=.015); ball((x - .25 * np.sign(x), -.42, 2.35), .02, "#D7A64A", "metal")
    box((.92, -.36, 1.02), (.62, .45, .03), "#23283A", "shiny", r=.01); cyl((.92, -.36, 1.17), .19, .22, "#E4574C", "shiny"); cyl((.92, -.36, 1.29), .195, .025, "#E4574C", "shiny"); ball((.92, -.36, 1.33), .03, "#23283A")
    for s in (-1, 1):
        tube([(.92 + s * .19, -.36, 1.22), (.92 + s * .26, -.36, 1.23), (.92 + s * .19, -.36, 1.17)], .012, "#23283A")
    lathe((-.95, -.38, 1.0), [(.08, 0), (.2, .1), (.21, .12), (.19, .12), (.07, .02)], "#C98F5E")
    for dx, dz, c in ((-.08, .14, "#E4574C"), (.07, .15, "#F2B84B"), (0, .22, "#8CC152"), (.12, .12, "#E4574C")):
        ball((-.95 + dx, -.38, 1.0 + dz), .068, c, "shiny")
    box((-.42, -.3, 1.2), (.3, .035, .4), "#C98F5E", r=.03, rot=(-8, 0, 0)); plant(.42, -.3, 1.0, .5)
    for x in (-.6, .6):
        pendant(x, -.8, 3.35, "#F2B84B", .17)


def classroom():
    room("#F6E7C4", "#C99A66", low="#8FBF9F", planks=True)
    box((0, -.03, 2.35), (2.35, .06, 1.35), "#8A5A35", r=.02); box((0, -.065, 2.35), (2.22, .03, 1.22), "#2E5E4E", r=.005); box((0, -.12, 1.66), (2.0, .12, .03), "#8A5A35")
    text("A B C", (-.72, -.085, 2.75), .19, "#F4F6EE"); text("1 + 2 = 3", (.7, -.085, 2.75), .15, "#FFE08A"); tube([(.45, -.085, 2.15), (.95, -.085, 2.15), (.7, -.085, 2.5)], .01, "#F4F6EE", closed=True, smooth=False)
    tube([(x, -.085, 2.2 + .12 * math.sin((x + 1.05) * 12)) for x in np.linspace(-1.05, -.45, 30)], .01, "#9ED7E8")
    bunting(3.68, ["#E4574C", "#F2B84B", "#3E8EA8", "#6BAA75"])
    for x in (-.95, .95):
        box((x, -.75, .72), (.82, .45, .045), "#E3B27A", r=.02)
        for d in (-.34, .34):
            tube([(x + d, -.75, .7), (x + d, -.75, 0)], .018, "#5B6472", "metal", smooth=False)
    books(.72, -.72, .745, .24, "class", .2)
    for i, c in enumerate(("#E4574C", "#2F6F8F", "#E8B04A")):
        box((-.95, -.75, .77 + i * .05), (.32 - i * .03, .22, .045), c, r=.01, rot=(0, 0, i * 7))
    ball((-.95, -.75, .985), (.065, .065, .06), "#E4574C", "shiny"); tube([(-.95, -.75, 1.03), (-.94, -.75, 1.08)], .007, "#5B4231")
    ball((1.15, -.72, .98), .13, "#3E8EA8", "shiny"); ball((1.13, -.745, 1.0), (.1, .115, .07), "#6BAA75"); cyl((1.15, -.72, .8), .08, .03, "#8A5A35"); tube([(1.15, -.72, .8), (1.15, -.72, .87)], .012, "#D7A64A", "metal")


def library():
    room("#7D5236", "#9B6B45", planks=True)
    for x in (-.88, .88):
        box((x, -.1, 1.9), (1.05, .24, 3.7), "#6B4329", r=.01)
        for i, z in enumerate(np.arange(.3, 3.5, .42)):
            box((x, -.17, z + .19), (.96, .16, .36), "#3E2818", r=0); shelf(x, z, .98, -.18, "#8B5A38", .28)
            books(x - .46, -.2, z + .022, .62 + .3 * ((i + (x > 0)) % 2), (x, i), .32)
    box((0, -.02, 2.2), (.72, .03, 2.4), "#E9D3AE", r=0); window(0, 2.55, .58, 1.3, "#6B4329")
    box((.62, -.85, .98), (1.5, .6, .06), "#A8703F", r=.02); box((1.25, -.85, .48), (.06, .5, .95), "#8B5A38"); box((.0, -.85, .48), (.06, .5, .95), "#8B5A38")
    tube([(1.0, -.8, 1.01), (1.0, -.8, 1.4), (.85, -.85, 1.5)], .015, "#D7A64A", "metal"); lathe((.8, -.87, 1.42), [(.13, 0), (.05, .14), (.04, .14), (.12, 0)], "#2F6B5E", "shiny"); ball((.8, -.87, 1.43), .045, "#FFE9B8", "glow")
    light((.8, -.9, 1.36), 24 if NIGHT else 8, "#FFCF8A", .08)
    for s in (-1, 1):
        box((.4 + s * .11, -.95, 1.03), (.22, .3, .025), "#FFFDF5", r=.008, rot=(0, s * 7, 0))
    for i, c in enumerate(("#D65745", "#2F6F8F", "#E8B04A", "#4F8A5B")):
        box((1.12, -.8, 1.035 + i * .05), (.26, .2, .045), c, r=.008, rot=(0, 0, (-1) ** i * 6))
    light((0, -1.6, 3.6), 45, "#FFD9A0", .5)


def studio():
    """A streamer's desk, lit by screens and light strips."""
    room("#2C2450", "#241E3E")
    for i in range(3):
        for j in range(5):                                                       # sound panels
            box((-1.05 + i * .42, -.04, 1.85 + j * .42), (.38, .06, .38), "#3B2F7A" if (i + j) % 2 else "#4A3A94", "fabric", r=.05)
    for pts, c in ((((.3, 3.55), (1.3, 3.55), (1.3, 1.6)), "#28D5E8"), (((-1.32, 3.9), (1.32, 3.9)), "#E84FC0")):
        tube([(x, -.06, z) for x, z in pts], .02, c, "glow", smooth=False); light((pts[0][0], -.4, pts[0][1]), 14, c, .3)
    shelf(.82, 2.75, .95, colour="#4A3A94"); books(.4, -.13, 2.775, .3, "tech", .22)
    box((.95, -.14, 2.9), (.2, .16, .2), "#F2F2F5", "shiny", r=.05); box((.95, -.225, 2.92), (.14, .02, .07), "#23283A", "shiny", r=.03)                                   # small robot
    for s in (-1, 1):
        ball((.95 + s * .035, -.24, 2.92), .014, "#28D5E8", "glow")
    tube([(.95, -.14, 3.0), (.95, -.14, 3.08)], .006, "#9AA3B2"); ball((.95, -.14, 3.09), .018, "#E84FC0", "glow"); plant(1.2, -.14, 2.775, .5, "#28D5E8")
    box((.3, -.6, .98), (2.3, .62, .06), "#1B1730", "shiny", r=.02); tube([(-.84, -.92, .94), (1.44, -.92, .94)], .012, "#E84FC0", "glow", smooth=False)
    for x, w, a in ((.42, .72, 8), (1.12, .56, -16)):
        box((x, -.5, 1.55), (w, .04, .46), "#0E0C1A", "shiny", r=.02, rot=(0, 0, a)); box((x, -.53, 1.55), (w - .05, .02, .41), "#1E3A6B", "soft", r=.01, rot=(0, 0, a)); box((x, -.45, 1.15), (.07, .05, .32), "#2A2A3A")
    g = rand("code")
    for i in range(8):
        w = g.uniform(.1, .32); d = (i % 3) * .04
        box((.16 + d + w / 2, -.565 + .02 * d, 1.7 - i * .043), (w, .008, .016), str(g.choice(["#7CF0C0", "#FFC45E", "#8AB8FF", "#F58CC8"])), "glow", r=0, rot=(0, 0, 8))
    for i, h in enumerate((.1, .2, .14, .26)):
        box((.98 + i * .09, -.56 + .03 * i, 1.4 + h / 2), (.055, .008, h), "#28D5E8", "glow", r=0, rot=(0, 0, -16))
    box((.45, -.78, 1.02), (.5, .16, .025), "#23203A", r=.01)
    for i in range(9):
        box((.25 + i * .05, -.78, 1.04), (.035, .1, .012), ["#E84FC0", "#28D5E8", "#7B61FF"][i % 3], "glow", r=0)
    light((.2, -1.8, 3.2), 40, "#B9A8FF", .8)


def bank():
    room("#E3E8EE", "#B9C0CA", tiles=6)
    for x in (-1.25, 1.25):
        cyl((x, -.2, 1.9), .16, 3.6, "#F7F4EC", "shiny"); box((x, -.2, .1), (.46, .44, .2), "#EDE7DA"); box((x, -.2, 3.75), (.46, .44, .18), "#EDE7DA")
    box((0, -.04, 3.35), (1.9, .08, .5), "#1F4E79", "shiny", r=.04); text("NGÂN HÀNG", (0, -.1, 3.35), .24, "#FFE08A", "soft")
    cyl((.52, -.1, 2.2), .72, .16, "#8E98A6", "metal", rot=(90, 0, 0)); cyl((.52, -.2, 2.2), .58, .08, "#B4BDC9", "metal", rot=(90, 0, 0))                                         # vault door
    for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
        cyl((.52 + .65 * math.cos(a), -.2, 2.2 + .65 * math.sin(a)), .035, .05, "#5D6673", "metal", rot=(90, 0, 0))
    for a in (0, 60, 120):
        q = math.radians(a); tube([(.52 - .3 * math.cos(q), -.32, 2.2 - .3 * math.sin(q)), (.52 + .3 * math.cos(q), -.32, 2.2 + .3 * math.sin(q))], .024, "#E8B04A", "metal", smooth=False)
    tube([(.52 + .3 * math.cos(a), -.32, 2.2 + .3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .022, "#E8B04A", "metal", closed=True); ball((.52, -.34, 2.2), .07, "#E8B04A", "metal")
    box((-.72, -.05, 2.3), (.62, .06, .8), "#23283A", "shiny", r=.03); text("%", (-.72, -.09, 2.42), .34, "#5CD6A0", "glow"); tube([(-.95, -.09, 2.05), (-.8, -.09, 2.13), (-.68, -.09, 2.08), (-.5, -.09, 2.2)], .012, "#5CD6A0", "glow", smooth=False)
    box((0, -.75, .52), (3.2, .45, 1.04), "#8A5A35", r=.02); box((0, -.75, 1.07), (3.3, .55, .06), "#F4EFE4", "shiny", r=.015)
    for i in range(9):
        box((-1.4 + i * .35, -.98, .52), (.3, .02, .86), "#9C6A42", r=.015)
    for x, n in ((.85, 5), (1.05, 3)):
        for i in range(n):
            cyl((x, -.78, 1.115 + i * .028), .075, .026, "#F2B52C", "metal")
    plant(-1.05, -.72, 1.1, .6)


def market():
    """A morning market: striped awnings, baskets of fruit, and shoppers."""
    outdoors("#C9A57A")
    for x, c in ((-1.25, "#E4574C"), (1.25, "#2F8F6B")):
        for i in range(8):                                                                         # striped awning
            a, b = x - .92 + i * .23, x - .92 + (i + 1) * .23
            sheet(lambda u, v, a=a, b=b: (a + (b - a) * u, .5 - 1.25 * v, 3.05 - .5 * v - .03 * np.sin(v * 3)), 4, 10, c if i % 2 else "#FFF6E6", thick=.02)
            plate([(-.115, 0), (.115, 0), (.1, -.1), (0, -.15), (-.1, -.1)], .015, c if i % 2 else "#FFF6E6", at=((a + b) / 2, -.76, 2.55))
        for s in (-.85, .85):
            tube([(x + s, -.7, 0), (x + s, -.7, 2.6)], .025, "#8A5A35", smooth=False)
        box((x, -.35, .8), (1.7, .7, .08), "#B07B4C", r=.02); box((x, -.68, .42), (1.7, .04, .7), "#C98F5E", r=.01); box((x, .2, 1.2), (1.7, .5, .08), "#B07B4C", r=.02)
        for q, (y, z) in enumerate(((-.4, .84), (.2, 1.24))):
            for i in range(3):
                bx = x - .55 + i * .55
                lathe((bx, y, z), [(.17, 0), (.25, .13), (.235, .13), (.15, .02)], "#D9A86A", "fabric")
                f = [("#F28C28", .07), ("#E4574C", .065), ("#8CC152", .07), ("#F2C230", .065), ("#8C4B8E", .06), ("#6BAA3F", .075)][(i + q * 3 + (x > 0)) % 6]
                g = rand("fruit", x, q, i)
                for _ in range(16):
                    a, r = g.uniform(0, 6.28), .17 * g.uniform(0, 1) ** .5
                    ball((bx + r * math.cos(a), y + r * math.sin(a), z + .15 + .10 * (1 - r / .17)), f[1], f[0], "shiny")
    if NIGHT:                                                                                                 # bulbs over the stalls
        for x in (-1.25, -.75, .75, 1.25):
            tube([(x, -.3, 3.0), (x, -.3, 2.35)], .006, "#2B2B2B", smooth=False); ball((x, -.3, 2.3), .06, "#FFE9B8", "glow"); light((x, -.35, 2.2), 22, "#FFC878", .1)
    person(-.1, 1.5, 0, "#F2B84B", k=1.12); person(.42, 2.6, 0, "#3E8EA8", k=1.1); person(-.62, 3.3, 0, "#C2475A", k=1.1)
    lathe((-.1, 1.5, 1.66), [(.36, 0), (.01, .22)], "#F1DDB0", "fabric"); lathe((-.62, 3.3, 1.64), [(.36, 0), (.01, .22)], "#F1DDB0", "fabric")                                             # nón lá
    for x, c, h in ((-2.4, "#F2C879", 3.6), (-.9, "#E9A66B", 4.3), (.8, "#A9CBB7", 3.9), (2.4, "#F0D9B5", 4.6)):
        house(x, 5.5, 1.6, h, c)


def house(x, y, w, h, c, roof="#B5533C", shutter="#3F7F72"):
    """A narrow old-quarter house."""
    box((x, y, h / 2), (w, 1.2, h), c, r=.02); box((x, y - .1, h + .06), (w + .16, 1.4, .14), roof, r=.03)
    for z in np.arange(1.95, h - .5, 1.05):
        for dx in (-.35, .35):
            box((x + dx * w * .7, y - .61, z), (.4, .04, .62), "#FFC96B" if NIGHT else "#4C5B66", "lit" if NIGHT else "shiny", r=0)
            for s in (-1, 1):
                box((x + dx * w * .7 + s * .27, y - .64, z), (.16, .05, .66), shutter, r=.01)
        box((x, y - .75, z - .42), (w * .9, .3, .05), "#F4EBDD", r=.01)


def street():
    outdoors("#8E929B")
    box((0, -1, .0), (3.0, 12, .02), "#6D727D", r=0)
    for y in (-1, 1, 3):
        box((0, y, .015), (.08, .9, .01), "#F6F1E7", r=0)
    for s, items in ((-1, (("#F2C879", 3.7), ("#E08A6B", 4.4), ("#9CC5B8", 3.8))), (1, (("#EFD9B0", 4.3), ("#A9BFDB", 3.6), ("#E9A66B", 4.5)))):
        for i, (c, h) in enumerate(items):
            y = -.4 + i * 1.7
            box((s * 2.05, y, h / 2), (1.4, 1.62, h), c, r=.02); box((s * 2.0, y, h + .06), (1.56, 1.7, .14), "#B5533C", r=.03)
            for z in np.arange(1.9, h - .4, .95):
                for d in (-.38, .38):
                    box((s * 1.34, y + d, z), (.04, .34, .58), "#FFC96B" if NIGHT else "#4C5B66", "lit" if NIGHT else "shiny", r=0)
                    for e in (-1, 1):
                        box((s * 1.31, y + d + e * .22, z), (.05, .12, .62), "#3F7F72", r=.01)
            box((s * 1.33, y, .85), (.04, .9, 1.2), "#FFC772" if NIGHT else "#6B4A35", "lit" if NIGHT else "matt", r=0)
            sheet(lambda u, v, y=y: (s * (1.36 - .5 * v), y - .75 + 1.5 * u, 1.75 - .28 * v), 4, 6, ["#E4574C", "#2F8F6B", "#F2B84B"][(i + (s > 0)) % 3], thick=.02)
    house(-.75, 7.6, 1.5, 3.4, "#F0D9B5"); house(.75, 7.8, 1.5, 4.0, "#E9A66B"); ball((.1, 6.4, .3), (.95, .4, .6), "#6BAA5A", "fabric")
    for i, (y, c) in enumerate(((-.6, "#E4574C"), (.7, "#F2B84B"), (2.0, "#3E8EA8"))):                       # lanterns over the street
        tube([(x, y, 3.35 - .3 * (1 - (x / 1.35) ** 2)) for x in np.linspace(-1.35, 1.35, 24)], .008, "#3A2C25", smooth=False)
        for x in (-.85, -.28, .28, .85):
            z = 3.35 - .3 * (1 - (x / 1.35) ** 2) - .28
            lathe((x, y, z), [(.05 + .10 * math.cos(q), .14 * math.sin(q)) for q in np.linspace(-1.5, 1.5, 14)], ["#E4574C", "#F2B84B", "#F28C28", "#3E8EA8"][(i + int(x * 4)) % 4], "glow" if NIGHT else "soft")
    if NIGHT:
        light((0, -.4, 2.7), 60, "#FFB765", .6); light((0, 2, 2.7), 60, "#FFB765", .6)
    x, y = .92, -.75                                                                                      # a parked scooter
    for d in (-.38, .38):
        cyl((x, y + d, .22), .2, .09, "#23283A", rot=(0, 90, 0)); cyl((x, y + d, .22), .1, .1, "#C9CED6", "metal", rot=(0, 90, 0))
    box((x, y + .3, .52), (.24, .6, .28), "#4FB3BF", "shiny", r=.1); box((x, y + .3, .7), (.24, .55, .1), "#5B3A27", "shiny", r=.045); box((x, y, .3), (.24, .4, .07), "#4FB3BF", "shiny", r=.03)
    box((x, y - .3, .62), (.3, .09, .62), "#4FB3BF", "shiny", r=.04, rot=(12, 0, 0)); ball((x, y - .4, .92), .09, "#FFF1CF", "glow" if NIGHT else "shiny"); tube([(x - .24, y - .22, 1.0), (x, y - .3, .98), (x + .24, y - .22, 1.0)], .018, "#23283A")
    person(-.72, 1.8, 0, "#F7F1E3", k=1.05)


def village():
    """Rice fields, a thatched house, bamboo, and hills."""
    outdoors("#8FBF5A")
    for x, y, r, h, c in ((-3.2, 8.0, 3.4, 2.7, "#6FA88A"), (2.6, 8.2, 3.8, 3.3, "#7FB497"), (0, 8.4, 3, 2.1, "#8FC2A5")):
        ball((x, y, 0), (r, .5, h), c)
    for i in range(7):                                                                                      # paddies with young rice
        y = 1.1 + i * .85
        box((0, y, .02), (14, .62, .03), "#A9D8DF" if i % 2 else "#B8D66A", "shiny" if i % 2 else "matt", r=0); box((0, y + .38, .05), (14, .14, .1), "#7FA84C", r=.03)
        if not i % 2:
            g = rand("rice", i)
            for _ in range(70):
                x = g.uniform(-3, 3); yy = y + g.uniform(-.25, .25)
                tube([(x, yy, 0), (x + g.uniform(-.05, .05), yy, .24)], .018, "#6FAE3E", smooth=False, taper=[1, .2])
    for s, x in ((1, .98),):                                                                              # house on the right
        box((x, 1.1, .7), (1.5, 1.2, 1.4), "#E3C08E", r=.02); box((x - .3, .47, .6), (.42, .05, 1.15), "#7B5638", r=.01); box((x + .38, .47, .85), (.42, .05, .42), "#FFC96B" if NIGHT else "#6B4A35", "lit" if NIGHT else "matt", r=.01)
        sheet(lambda u, v: (x - 1.05 + 2.1 * u, .1 + 1.05 * v, 1.28 + 1.0 * v + .012 * np.sin(u * 90)), 90, 10, "#C79A55", thick=.1)
        for p in (-.72, 0.02, .72):
            tube([(x + p, .28, 0), (x + p, .28, 1.45)], .035, "#8A6239", smooth=False)
    for x, h in ((-1.42, 3.9), (-1.22, 3.4), (-1.05, 3.65), (-1.6, 3.2)):                                 # bamboo on the left
        top = (x + .45 * (h - 2.6), .3, h)
        tube([(x, .4, 0), (x + .04, .4, h * .6), top], .035, "#7FAE4A", taper=[1.2, 1, .4])
        g = rand("bamboo", x)
        for _ in range(22):
            t = g.uniform(.45, 1); px = x + (top[0] - x) * t ** 3; a = g.uniform(-60, 60)
            ball((px + g.uniform(-.26, .26), .3 + g.uniform(-.15, .15), h * t), (.16, .02, .028), str(g.choice(["#6FA53C", "#8CBF52"])), rot=(0, a, g.uniform(0, 60)))
    lathe((-.95, -.45, 0), [(.16, 0), (.25, .2), (.24, .42), (.17, .5), (.19, .54), (.165, .54), (.15, .5)], "#A8573A", "shiny")                                      # water jar
    if NIGHT:
        light((1.2, .1, 1.1), 20, "#FFB765", .3)


def citadel():
    """An old gate in the style of Huế."""
    outdoors("#C9B48E")
    box((0, 3.2, 1.35), (5.4, 1.6, 2.7), "#C7A27A", r=.03)
    for r in range(9):
        for i in range(-8, 9):
            box((i * .34 + (r % 2) * .17, 2.385, .16 + r * .3), (.32, .03, .275), ["#C99F74", "#BF9268", "#D3AC82"][(i * 7 + r * 3) % 3], r=.01)
    for x, w, h in ((-1.35, .5, 1.5), (0, .72, 1.9), (1.35, .5, 1.5)):
        plate([(-w / 2, 0), (w / 2, 0), (w / 2, h - w / 2)] + [(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 16)[1:-1]] + [(-w / 2, h - w / 2)], .06, "#4A2E22", at=(x, 2.36, .02))
    box((0, 3.1, 2.8), (5.6, 1.7, .16), "#E9D9B8", r=.03)
    for x in np.linspace(-2.6, 2.6, 21):
        box((x, 2.35, 2.98), (.06, .06, .28), "#E9D9B8", r=.01)
    box((0, 2.32, 3.14), (5.6, .1, .07), "#E9D9B8", r=.01)
    for z, w in ((2.75, 1.55), (4.0, 1.0)):                                                                    # two curved yellow-tiled roofs
        for x in np.linspace(-w * .8, w * .8, 4):
            cyl((x, 2.75, z + .3), .07, .7, "#A5312A", "shiny")
        box((0, 3.0, z + .3), (w * 1.7, .4, .64), "#7E2A22", r=.01)
        for s, y0 in ((1, 0),):
            sheet(lambda u, v: ((2 * u - 1) * w * (1.0 - .32 * v), 2.1 + .95 * v, z + .55 + 1.15 * v ** .85 + .34 * np.abs(2 * u - 1) ** 5 * (1 - v) + .012 * np.sin(u * 150)), 160, 14, "#D9982B", "shiny", .1)
        tube([(x, 3.05, z + 1.75 + .10 * (abs(x) / w) ** 3) for x in np.linspace(-w * .7, w * .7, 20)], .05, "#C27F1E", "shiny")
    if NIGHT:                                                                                                    # the gate is lit from below
        for x in (-1.2, 0, 1.2):
            light((x, 1.5, .3), 55, "#FFB765", .2)
        light((0, 1.9, 3.3), 45, "#FFC878", .3)
    for x in (-1.12, 1.12):                                                                                      # flags and pots
        tube([(x, .9, 0), (x, .9, 3.3)], .022, "#A5312A", smooth=False)
        sheet(lambda u, v, x=x: (x + .55 * u * (1 if x < 0 else -1), .9 + .06 * np.sin(u * 7), 3.25 - .95 * v), 24, 8, "#E8B22E", thick=.01)
        sheet(lambda u, v, x=x: (x + (.1 + .35 * u) * (1 if x < 0 else -1), .88 + .06 * np.sin((.1 + .35 * u) / .55 * 7), 3.08 - .61 * v), 24, 8, "#B8322A", thick=.012)
    for x in (-1.05, 1.05):
        lathe((x, -.2, 0), [(.2, 0), (.28, .3), (.3, .42), (.24, .42), (.22, .36)], "#3E6E8E", "shiny"); tube([(x, -.2, .4), (x + .06, -.2, .7), (x - .03, -.2, 1.0)], .04, "#7B5638", taper=[1, .8, .5])
        for dx, dz, r in ((-.1, 1.05, .2), (.13, .88, .15), (.02, 1.25, .15)):
            ball((x + dx, -.2, dz), (r, r * .8, r * .7), "#5C9A4B", "fabric")


def gym():
    room("#CFD9DC", "#3B4252")
    box((0, -.02, 1.1), (4, .03, .5), "#12908F", r=0); box((0, -.025, 1.42), (4, .03, .08), "#F0502F", r=0)
    window(-.7, 2.6, 1.15, 1.2)
    text("KHỎE", (.75, -.05, 3.2), .34, "#F0502F"); text("MỖI NGÀY", (.75, -.05, 2.9), .16, "#23283A")
    box((.86, -.4, .78), (1.05, .4, .05), "#23283A", r=.01); box((.86, -.4, 1.25), (1.05, .4, .05), "#23283A", r=.01)                                      # dumbbell rack
    for x in (.36, 1.36):
        box((x, -.4, .72), (.05, .42, 1.4), "#5B6472", "metal", r=.01)
    for z, r in ((.88, .09), (1.35, .075)):
        for i, c in enumerate(("#F0502F", "#F2B84B", "#12908F")):
            x = .54 + i * .32
            cyl((x, -.42, z), .022, .2, "#C9CED6", "metal", rot=(0, 90, 0))
            for s in (-1, 1):
                cyl((x + s * .09, -.42, z), r, .07, c, "shiny", rot=(0, 90, 0))
    for i, c in enumerate(("#7B61C4", "#F2A7A0", "#6BAA75")):
        cyl((.55 + i * .28, -.25, 1.78), .1, .5, c, "fabric", rot=(90, 0, 0))
    shelf(.85, 1.66, 1.1, -.2, "#23283A", .4); ball((-1.0, -.6, .42), .42, "#F2B84B", "shiny")
    box((-.1, -1.2, .02), (.62, 1.9, .03), "#7B61C4", "fabric", r=.01)
    for x in (-.6, .6):
        box((x, -.7, 4.0), (1.0, .12, .05), "#FFFFFF", "glow", r=.01)


def park():
    outdoors("#8CC45F")
    ball((-2.6, 7.5, 0), (3.2, .6, 1.7), "#79B573"); ball((2.9, 7.8, 0), (3.6, .6, 2.1), "#6BAA6A")
    sheet(lambda u, v: ((.25 + .9 * np.sin(v * 2.4)) + (u - .5) * (1.7 - 1.15 * v), -2.5 + 9.0 * v, np.full_like(u, .02)), 6, 30, "#E9D3AE", "matt", 0)
    ball((-1.9, 4.2, -.02), (1.9, 1.3, .05), "#7CC8E8", "shiny")
    tree(1.35, 1.3, 2.35); tree(-1.75, 2.0, 2.6, "#4F9A57", k=1.15); tree(2.6, 4.2, 2.7, "#7DB95C"); tree(-.9, 6.2, 2.0, "#5FA657", k=.9); tree(.9, 6.6, 1.8, "#8CC46A", k=.8)
    box((-.98, .15, .48), (.95, .32, .05), "#B07B4C", r=.02); box((-.98, .32, .8), (.95, .05, .28), "#B07B4C", r=.02, rot=(-8, 0, 0))                                           # bench
    for x in (-1.36, -.6):
        box((x, .2, .24), (.06, .34, .48), "#3B4252", r=.01)
    tube([(.86, .4, 0), (.86, .4, 2.55)], .03, "#2F3A3A", smooth=False); lathe((.86, .4, 2.55), [(.06, 0), (.13, .22), (.05, .32)], "#FFF1CF", "glow" if NIGHT else "soft")
    g = rand("flowers")
    for _ in range(46):
        s = g.choice([-1, 1]); x, y = s * g.uniform(.75, 1.7), g.uniform(-1.2, 1.4)
        tube([(x, y, 0), (x, y, .13)], .008, "#4F9A57", smooth=False); ball((x, y, .15), (.04, .04, .03), str(g.choice(["#F2A7A0", "#FFE08A", "#FFFFFF", "#C28BD6"])))
    person(.18, 4.4, 0, "#F0502F")
    if NIGHT:
        light((.86, .2, 2.7), 60, "#FFD9A0", .2)


def beach():
    outdoors("#F3DDAE", day=("#D6F1FA", "#5DB4E6"), night=("#4A4F8C", "#171B40"))
    box((0, 6.2, .03), (26, 5.6, .06), "#2F9FC4" if not NIGHT else "#22457A", "shiny", r=0)
    for i, (y, w) in enumerate(((3.45, .16), (3.9, .1), (4.7, .07))):                                      # foam lines
        tube([(x, y + .1 * math.sin(x * 2 + i * 2), .06) for x in np.linspace(-6, 6, 60)], w * .5, "#FFFFFF", smooth=False)
    ball((-3.0, 8.4, 0), (2.2, .4, 1.5), "#5E9C86"); ball((-1.0, 8.5, 0), (1.3, .4, .9), "#76B09A"); ball((3.4, 8.4, 0), (1.5, .4, 1.9), "#5E9C86")
    for x, y, h, d in ((1.35, .5, 3.3, -1), (-1.75, 1.6, 3.6, 1)):                                          # coconut palms
        top = np.array((x + d * .45, y, h))
        tube([(x, y, -.1), (x + d * .1, y, h * .5), tuple(top)], .085, "#9A7450", taper=[1.4, 1, .75])
        for a in np.linspace(0, 2 * math.pi, 9, endpoint=False):
            v = np.array((math.cos(a), math.sin(a) * .6, 0))
            for t in np.linspace(.12, 1, 15):
                p = top + v * 1.05 * t + np.array((0, 0, .32 * math.sin(t * 2.6) - .55 * t * t))
                ball(tuple(p), (.085, .19 * math.sin(math.pi * min(t * .85 + .12, 1)) + .02, .018), "#4F9A4B" if int(a * 3) % 2 else "#6BB255", "shiny", rot=(0, 25 * math.cos(a), math.degrees(a)))
        for q in (-.09, .05, .12):
            ball((top[0] + q, y - .1, h - .08), .08, "#8A5A35")
    tube([(-.85, .7, 0), (-.85, .7, 2.0)], .02, "#FFFFFF", smooth=False)                                    # parasol and chair
    for i in range(12):
        a, b = i * math.pi / 6, (i + 1) * math.pi / 6
        sheet(lambda u, v, a=a, b=b: (-.85 + .85 * v * np.cos(a + (b - a) * u), .7 + .85 * v * np.sin(a + (b - a) * u), 2.05 - .42 * v ** 2), 5, 8, "#E4574C" if i % 2 else "#FFF6E6", thick=.015)
    box((-.72, .35, .3), (.5, .9, .06), "#3E8EA8", "fabric", r=.02); box((-.72, .8, .55), (.5, .06, .6), "#3E8EA8", "fabric", r=.02, rot=(-25, 0, 0))
    ball((.95, -.35, .16), .16, "#F2B84B", "shiny"); lathe((.45, .1, 0), [(.0, 0), (.1, .01), (.12, .2), (.1, .2)], "#E4574C", "shiny", rot=(20, 10, 0))


def warehouse():
    """Where online orders are packed."""
    room("#E4E0D8", "#B8B2A6")
    for x in (-1.0, 1.0):
        for s in (-.66, .66):
            box((x + s, -.35, 1.9), (.06, .5, 3.8), "#2F6F9F", r=.008)
        for i, z in enumerate((.35, 1.25, 2.15, 3.05)):
            box((x, -.35, z), (1.32, .52, .06), "#F28C28", r=.01)
            g, at = rand("parcel", x, i), x - .58
            while at < x + .42:
                w, h = g.uniform(.2, .36), g.uniform(.2, .55)
                w = min(w, x + .6 - at); c = str(g.choice(["#C99A66", "#D8AE7B", "#BC8B58"]))
                box((at + w / 2, -.38, z + .03 + h / 2), (w - .02, .38, h), c, r=.012); box((at + w / 2, -.575, z + .03 + h / 2), (.045, .006, h), "#EBD9B4", r=0)
                if g.uniform() > .4:
                    box((at + w * .28, -.578, z + .03 + h * .3), (w * .3, .006, .07), "#FFFFFF", r=0)
                at += w
    box((0, -.02, 2.3), (.5, .03, 3.0), "#F3EFE6", r=0); text("ĐƠN HÀNG", (0, -.06, 3.35), .085, "#2F6F9F"); cyl((0, -.05, 2.8), .17, .04, "#FFFFFF", "shiny", rot=(90, 0, 0)); tube([(0, -.09, 2.8), (0, -.09, 2.91)], .009, "#23283A"); tube([(0, -.09, 2.8), (.08, -.09, 2.8)], .009, "#E4574C")
    box((.75, -.95, .86), (1.5, .55, .06), "#D9A877", r=.02); box((.1, -.95, .42), (.06, .5, .84), "#5B6472"); box((1.4, -.95, .42), (.06, .5, .84), "#5B6472")
    box((.95, -.95, 1.05), (.42, .34, .32), "#C99A66", r=.015); box((.95, -1.125, 1.05), (.05, .006, .32), "#EBD9B4", r=0); cyl((.42, -.98, .93), .09, .07, "#EBD9B4", "shiny"); cyl((.42, -.98, .93), .05, .075, "#8A5A35")
    for i, (x, h) in enumerate(((-1.15, .5), (-.8, .36))):
        box((x, -1.0, h / 2), (.42, .4, h), "#C99A66", r=.015); box((x, -1.205, h / 2), (.05, .006, h), "#EBD9B4", r=0)
    for x in (-.8, .8):
        box((x, -.9, 4.0), (1.0, .14, .05), "#FFFFFF", "glow", r=.01)


ALL = {f.__name__: f for f in (cafe, shop, office, home, bedroom, wardrobe, kitchen, classroom, library, studio, bank, market, street, village, citadel, gym, park, beach, warehouse)}
OUTSIDE = {"market", "street", "village", "citadel", "park", "beach"}
ALL.update(premium.ROOMS | premium.OUTDOORS)


def shoot(name, night, out, samples, size=1.0):
    global NIGHT
    NIGHT = night
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    premium.state["night"] = night
    fine, golden = name in premium.ROOMS, name in premium.OUTDOORS
    ALL[name]()
    world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
    b = world.node_tree.nodes["Background"]
    inside = name not in OUTSIDE
    b.inputs[0].default_value = (*lin("#5A6FB5" if night else "#EAF2FF"), 1)
    b.inputs[1].default_value = (0.24 if inside else 0.6) if night else (0.55 if inside else 0.8)
    if fine:                                                          # low sun from behind through the windows, soft light from the front, lamps
        b.inputs[0].default_value = (*lin("#4A5C9A" if night else "#DCE8FA"), 1); b.inputs[1].default_value = .25 if night else .9
        s = bpy.data.lights.new("sun", "SUN"); s.energy, s.angle, s.color = (.35, .05, lin("#8FA6FF")) if night else (6.5, .02, lin("#FFD9A6"))
        o = bpy.data.objects.new("sun", s); o.rotation_euler = (math.radians(-52), 0, math.radians(24)); sc.collection.objects.link(o)
        light((-1.5, -3.9, 3.0), 34 if night else 62, "#FFD9B0" if night else "#FFF1E0", 1.6, aim=(.3, .4, 1.2)); light((1.9, -3.6, 1.6), 10 if night else 18, "#A9BEFF" if night else "#DDE8FF", 1.2, aim=(0, .6, 1.2))
    elif golden:                                                      # late sun from the side, long shadows, blue sky light
        b.inputs[0].default_value = (*lin("#4A5CA8" if night else "#BFD8F5"), 1); b.inputs[1].default_value = .32 if night else .75
        s = bpy.data.lights.new("sun", "SUN"); s.energy, s.angle, s.color = (.5, .05, lin("#93A8FF")) if night else (5.2, .015, lin("#FFCF94"))
        o = bpy.data.objects.new("sun", s); o.rotation_euler = (math.radians(50), 0, math.radians(-42)); sc.collection.objects.link(o)
        light((1.6, -4.0, 2.6), 26 if night else 40, "#FFC98C" if night else "#FFE6C8", 2.0, aim=(0, .5, 1.2))
    elif inside:
        light((-1.2, -3.6, 3.6), 105 if night else 130, "#FFD6A8" if night else "#FFF4E4", 2.0, aim=(0, 0, 1.6))
    else:
        s = bpy.data.lights.new("sun", "SUN"); s.energy, s.angle, s.color = (0.5, .1, lin("#9DB2FF")) if night else (3.4, .06, lin("#FFEFD2"))
        o = bpy.data.objects.new("sun", s); o.rotation_euler = (math.radians(48), 0, math.radians(-32)); sc.collection.objects.link(o)
        light((0, -4, 3.5), 95 if night else 90, "#FFE2B8" if night else "#FFF6E8", 3.0, aim=(0, 0, 1))
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera")); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (0, -4.2, 1.35); cam.rotation_euler = (math.radians(90), 0, 0)
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle = 2 * math.atan(2.3 / 4.2); cam.data.shift_y = 0.09
    r = sc.render
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
    if fine or golden:                                                # softer highlights, like film
        sc.view_settings.view_transform, sc.cycles.max_bounces = "AgX", 6
        sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .55 if night else .35
        sc.cycles.sample_clamp_indirect = 4
    else:
        sc.view_settings.view_transform = "Standard"
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(W * size), round(H * size), 100
    r.image_settings.file_format = "PNG"
    f = out / f"{name}{'_night' if night else ''}"
    r.filepath = str(f) + ".png"
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    Image.open(r.filepath).convert("RGB").save(str(f) + ".webp", quality=86, method=6)
    Path(r.filepath).unlink()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--only", nargs="+", default=list(ALL), choices=list(ALL))
    p.add_argument("--when", nargs="+", default=["day", "night"], choices=["day", "night"])
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--size", type=float, default=1.0)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in a.only:
        for w in a.when:
            shoot(name, w == "night", out, a.samples, a.size)
            print("place", name, w, flush=True)


if __name__ == "__main__":
    main()
