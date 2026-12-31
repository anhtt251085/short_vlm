"""Things people talk about, one picture each, shown at the moment they are mentioned.

  python objects.py --out ../../assets/character/props [--only scarf coffee]

Each is about 2 units across, centred on the origin, and faces the camera (-Y).
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fox_model import spline  # noqa: E402
from kit import ball, box, cyl, lathe, plate, rand, rounded, sheet, tube  # noqa: E402

smooth_line = lambda pts, n=40: [(max(r, 0.0), z) for r, _, z in spline([(r, 0, z) for r, z in pts], n)]      # rounder profiles for the wheel
FACE = (90, 0, 0)          # turns a disc towards the camera
arc = lambda r, a, b, n=24, x=0, z=0, y=0: [(x + r * math.cos(q), y, z + r * math.sin(q)) for q in np.radians(np.linspace(a, b, n))]


# food and drink

def coffee():
    lathe((0, 0, -.75), [(.5, 0), (.95, .06), (1.0, .12), (.5, .06)], "#F7F1E6", "shiny"); lathe((0, 0, -.65), [(.35, 0), (.6, .3), (.68, .85), (.62, .85), (.55, .3), (.3, .08)], "#F7F1E6", "shiny")
    cyl((0, 0, .1), .62, .04, "#6B3E22", "shiny"); ball((0, -.1, .13), (.3, .2, .02), "#E8C49A"); tube(arc(.27, -100, 100, x=.62, z=-.2), .075, "#F7F1E6", "shiny")
    for x, d in ((-.25, 1), (.08, -1), (.38, 1)):
        tube([(x + .08 * d * math.sin(t * 5), 0, .3 + t * .6) for t in np.linspace(0, 1, 12)], .04, "#FFFFFF", "soft", taper=[.4, 1, .1])


def noodles():
    lathe((0, 0, -.75), [(.35, 0), (.38, .1), (.85, .5), (1.0, .85), (.94, .85), (.8, .5), (.3, .15)], "#F7F1E6", "shiny"); tube([(.985 * math.cos(a), .985 * math.sin(a), 0) for a in np.linspace(0, 6.28, 50)], .03, "#2F6F9F", closed=True)
    cyl((0, 0, .02), .92, .04, "#D9924A", "shiny"); g = rand("pho")
    for i in range(16):
        x, y, r = g.uniform(-.5, .5), g.uniform(-.5, .4), g.uniform(.12, .28)
        tube([(x + r * math.cos(a), y + r * math.sin(a), .07 + .02 * i % .1) for a in np.linspace(0, 5, 20)], .03, "#FFF6E0")
    for x, y, a in ((-.4, -.45, 10), (.1, -.55, -15), (.5, -.3, 25)):
        box((x, y, .14), (.42, .28, .04), "#A8593F", r=.02, rot=(12, 0, a))
    for i in range(22):
        ball((g.uniform(-.7, .7), g.uniform(-.6, .4), .17), (.06, .035, .02), "#4F9A4B", rot=(0, 0, g.uniform(0, 180)))
    for s in (0, .13):
        tube([(.25 + s, .1, .2), (1.02 + s * .4, .3, 1.05)], .03, "#8A5A35", smooth=False)


def bread():
    ball((0, 0, -.28), (1.05, .42, .28), "#D98E3F", "shiny"); ball((0, .08, .14), (1.08, .42, .32), "#E09A48", "shiny", rot=(-14, 0, 0))
    for i in range(11):
        x = -.82 + i * .164
        ball((x, -.33 - .06 * math.cos(x), -.06 + .04 * (-1) ** i), (.13, .1, .06), ["#5FAE4A", "#E4574C", "#F28C28", "#F7F1E3"][i % 4], "shiny", rot=(0, 20 * (-1) ** i, 0))
    for x in (-.5, 0, .5):
        tube([(x - .14, -.2, .39), (x, -.12, .46), (x + .14, 0, .44)], .03, "#F7D9A0", taper=[.2, 1, .2])


def rice():
    lathe((0, 0, -.8), [(.35, 0), (.36, .12), (.8, .45), (.92, .8), (.86, .8), (.74, .45), (.3, .16)], "#3E6E8E", "shiny"); ball((0, 0, -.05), (.84, .84, .5), "#FFFDF5"); g = rand("rice")
    for _ in range(150):
        a, e = g.uniform(0, 6.28), g.uniform(.05, 1.5)
        ball((.85 * math.cos(a) * math.cos(e), .85 * math.sin(a) * math.cos(e), -.05 + .51 * math.sin(e)), (.06, .025, .025), "#FFFFFF", "shiny", rot=(0, 0, g.uniform(0, 180)))
    for s in (0, .14):
        tube([(-.9, -.35 - s, .5), (1.05, -.3 - s * .5, .72)], .032, "#A5312A", "shiny", smooth=False)


def vegetables():
    lathe((0, 0, -.85), [(.6, 0), (.92, .6), (.86, .6), (.55, .05)], "#C98F5E", "fabric")
    for z in (.15, .32, .47):
        tube([((.62 + .52 * z) * math.cos(a), (.62 + .52 * z) * math.sin(a), -.85 + z) for a in np.linspace(0, 6.28, 40)], .035, "#A8703F", closed=True)
    for x, a in ((-.62, -28), (-.38, -12)):
        lathe((x, .0, -.25), [(.02, -.35), (.13, .25), (.12, .45), (.03, .5)], "#F28C28", "shiny", rot=(0, a, 0))
        for d in (-.1, 0, .1):
            tube([(x + math.radians(a) * .45, 0, .2), (x + math.radians(a) * .6 + d, 0, .52)], .03, "#5FAE4A", taper=[1, .4])
    ball((.0, -.35, -.02), .28, "#E4574C", "shiny"); tube([(0, -.35, .24), (.03, -.35, .34)], .025, "#4F9A4B")
    for dx, dz in ((0, .25), (-.2, .1), (.2, .1), (.1, .32), (-.1, .32)):
        ball((.5 + dx, 0, .1 + dz), .2, "#4F9A4B", "fabric")
    tube([(.5, 0, -.3), (.5, 0, .15)], .1, "#A9CF7A")


def apple():
    lathe((0, 0, -.7), smooth_line([(.05, .06), (.35, 0), (.66, .22), (.8, .65), (.72, 1.05), (.42, 1.25), (.15, 1.17), (.02, 1.08)]), "#E4473C", "shiny"); tube([(0, 0, .4), (.04, 0, .62), (.12, 0, .78)], .045, "#6B4329"); ball((.34, 0, .72), (.26, .1, .1), "#5FAE4A", "shiny", rot=(0, -25, 0))


def water():
    lathe((0, 0, -.9), [(.46, 0), (.56, 1.3)], "#6FC3EC", "shiny"); cyl((0, 0, -.88), .47, .1, "#E3F4FB", "shiny"); lathe((0, 0, .4), [(.56, 0), (.6, .5), (.57, .5), (.53, 0)], "#D9F1FB", "shiny"); cyl((0, 0, .43), .54, .03, "#A9DEF5", "shiny")
    for x, z in ((-.18, .2), (.1, -.1), (.22, .22), (-.05, -.45)):
        ball((x, -.5, z), .035, "#FFFFFF", "soft")
    box((-.12, -.1, .82), (.3, .3, .3), "#EAF7FD", "shiny", r=.05, rot=(20, 15, 20)); tube([(.15, 0, .4), (.4, 0, 1.1), (.75, 0, 1.15)], .045, "#E4574C", "shiny")


# clothes and beauty

def scarf():
    f = lambda u, v: (-.85 + 1.5 * u + .10 * np.sin(v * 5), -.12 * np.sin(u * 9 + v * 3) - .1 * v, .85 - .55 * u ** 2 - v * (1.15 + .3 * u) + .05 * np.sin(u * 12))
    sheet(f, 60, 40, "#C2314A", "shiny", .02)
    for v0 in (.80, .88):
        tube([[float(q) - (.02 if i == 1 else 0) for i, q in enumerate(f(np.array(u), np.array(v0)))] for u in np.linspace(0, 1, 40)], .02, "#F2C14B", "shiny", smooth=False)
    for u, v in ((.2, .25), (.5, .45), (.8, .3), (.25, .62), (.72, .66)):
        x, y, z = (float(q) for q in f(np.array(u), np.array(v)))
        for a in range(5):
            q = a * 1.257
            ball((x + .075 * math.cos(q), y - .03, z + .075 * math.sin(q)), (.05, .015, .05), "#FFE3C2")
        ball((x, y - .045, z), .035, "#F2C14B")
    tube([(-.9, -.02, .92), (.0, -.02, .98), (.75, -.02, .5)], .1, "#D9435C", "shiny", taper=[.8, 1.1, .8])


def earrings():
    for s in (-1, 1):
        x = s * .48
        ball((x, 0, .78), .13, "#F2C14B", "metal"); tube([(x, 0, .7), (x, 0, .42)], .025, "#F2C14B", "metal", smooth=False); tube([(x + .3 * math.cos(a), 0, .1 + .32 * math.sin(a)) for a in np.linspace(0, 6.28, 40)], .045, "#F2C14B", "metal", closed=True)
        lathe((x, 0, -.02), [(.01, .22), (.09, .1), (.16, -.08), (.12, -.22), (.02, -.28)], "#1FA38A", "shiny")
        for d, l in ((-.18, .35), (0, .5), (.18, .35)):
            tube([(x + d, 0, -.2), (x + d, 0, -.2 - l)], .018, "#F2C14B", "metal", smooth=False); ball((x + d, 0, -.24 - l), .065, "#FFF6E8", "shiny")


def handbag():
    lathe_pts = rounded(1.7, 1.15, .22); plate(lathe_pts, .5, "#A8432F", "shiny", at=(0, 0, -.35), r=.08); plate([(-.85, .3), (.85, .3), (.75, -.3), (.35, -.48), (-.35, -.48), (-.75, -.3)], .06, "#8E3524", "shiny", at=(0, -.36, -.08), r=.03)
    tube(arc(.55, 0, 180, z=.2), .07, "#8E3524", "shiny"); box((0, -.44, -.42), (.26, .06, .2), "#F2C14B", "metal", r=.03)
    for s in (-1, 1):
        cyl((s * .55, -.12, .2), .09, .1, "#F2C14B", "metal", rot=FACE)


def dress():
    plate([(-.2, 1.0), (-.3, .95), (-.34, .55), (-.27, .15), (-.85, -.95), (.85, -.95), (.27, .15), (.34, .55), (.3, .95), (.2, 1.0), (.1, .75), (-.1, .75)], .22, "#D94F70", "fabric", r=.07)
    box((0, 0, .17), (.66, .38, .13), "#F2C14B", "shiny", r=.04)
    for x0, x1 in ((-.1, -.42), (0, 0), (.1, .42)):
        tube([(x0, -.2, .05), (x1, -.2, -.9)], .02, "#B93A5A")
    for x, z in ((-.4, -.55), (.15, -.4), (.45, -.75), (-.12, -.75), (-.15, .5), (.14, .42)):
        ball((x, -.19, z), (.06, .02, .06), "#FFE3C2")
    for s in (-1, 1):
        ball((s * .36, 0, .82), (.18, .16, .2), "#D94F70", "fabric")


def ao_dai():
    plate([(-.16, 1.0), (-.32, .92), (-.36, .5), (-.25, .2), (-.52, -1.0), (.52, -1.0), (.25, .2), (.36, .5), (.32, .92), (.16, 1.0)], .16, "#1F8A7A", "shiny", r=.05); cyl((0, 0, 1.03), .15, .16, "#1F8A7A", "shiny")
    for s in (-1, 1):
        tube([(s * .3, 0, .84), (s * .55, 0, .4), (s * .72, -.05, -.05)], .11, "#1F8A7A", "shiny", taper=[1.1, 1, 1.15])
    tube([(.05, -.14, .95), (.2, -.14, .75), (.3, -.14, .5)], .018, "#F2C14B", "metal")
    for x, z, r in ((-.2, -.7, .13), (.12, -.5, .1), (.24, -.82, .11), (-.05, -.3, .08)):
        for a in range(5):
            q = a * 1.257 + x
            ball((x + r * .6 * math.cos(q), -.14, z + r * .6 * math.sin(q)), (r * .42, .02, r * .42), "#FFE9C9", "shiny")
        ball((x, -.165, z), r * .25, "#F2C14B")


def shoes():
    for d, y in ((-.18, .32), (.12, -.32)):
        def upper(u, v, d=d, y=y):
            op = np.where(v < .55, 1.15, np.clip((.76 - v) / .21, 0, 1) * 1.15); q = (2 * u - 1) * (np.pi - op)
            w = (.17 + .10 * np.sin(np.clip(v * 1.25 - .2, 0, 1) * np.pi)) * np.sqrt(np.clip((1.0 - v) / .22, 0.02, 1)); h = .16 + .16 * np.clip(1 - v * 2.2, 0, 1) - .07 * v
            return d - .85 + 1.65 * v, y + w * np.sin(q), .42 * (1 - np.clip(v / .62, 0, 1)) ** 1.5 * 1.7 - .72 + h * (1 - np.cos(q))
        sheet(upper, 40, 60, "#C2314A", "shiny", .035)
        lathe((d - .76, y, -.8), [(.045, 0), (.05, .3), (.13, .82)], "#8E1230", "shiny"); ball((d + .5, y, -.7), (.32, .2, .05), "#8E1230", "shiny")
        ball((d + .62, y - .02, -.5), (.08, .08, .06), "#F2C14B", "metal")


def sneaker():
    ball((.05, 0, -.45), (1.0, .38, .2), "#FFFFFF"); ball((.5, 0, -.2), (.55, .36, .3), "#F0502F", "fabric"); ball((-.4, 0, -.02), (.58, .36, .46), "#F0502F", "fabric"); lathe((-.52, 0, .25), [(.36, 0), (.34, .2), (.25, .2), (.25, .02)], "#23283A", "fabric", rot=(0, -8, 0))
    for i in range(4):
        tube([(-.08 + i * .13, -.32 + .04 * i, .22 - i * .1), (.1 + i * .13, -.1, .34 - i * .12)], .035, "#FFFFFF")
    tube([(-.75, -.37, -.2), (-.3, -.42, -.28), (.2, -.4, .0)], .05, "#FFFFFF")


def lipstick():
    cyl((-.25, 0, -.45), .34, .95, "#23283A", "shiny"); cyl((-.25, 0, .1), .29, .3, "#F2C14B", "metal"); lathe((-.25, 0, .2), [(.22, 0), (.22, .3)] + smooth_line([(.22, .32), (.21, .5), (.15, .67), (.01, .74)], 16), "#D1254A", "shiny", rot=(0, 12, 0)); cyl((.52, -.15, -.6), .34, .62, "#23283A", "shiny", rot=(0, 0, 0)); cyl((.52, -.15, -.27), .345, .05, "#F2C14B", "metal")


def mirror():
    cyl((0, 0, .25), .72, .12, "#F2C14B", "metal", rot=FACE); cyl((0, -.06, .25), .62, .06, "#CFEAF5", "soft", rot=FACE); tube([(0, 0, -.45), (0, 0, -.85)], .07, "#F2C14B", "metal", smooth=False); cyl((0, 0, -.9), .42, .08, "#F2C14B", "metal")
    for a, l in ((-.18, .5), (.08, .32)):
        tube([(a - l * .3, -.1, .25 - l * .5), (a + l * .3, -.1, .25 + l * .5)], .035, "#FFFFFF", "soft", smooth=False)


# technology

def laptop():
    box((0, .28, .22), (1.75, .07, 1.15), "#C9CED6", "metal", r=.04, rot=(-12, 0, 0)); box((0, .23, .23), (1.62, .03, 1.02), "#17305C", "shiny", r=.02, rot=(-12, 0, 0)); box((0, -.42, -.42), (1.75, 1.15, .08), "#C9CED6", "metal", r=.04)
    for r in range(4):
        for c in range(11):
            box((-.7 + c * .14, .0 - r * .15, -.37), (.11, .11, .02), "#23283A", r=.01)
    box((0, -.75, -.375), (.5, .28, .01), "#AEB5C0", r=0)
    for i, (w, c) in enumerate(((.7, "#7CF0C0"), (.5, "#FFC45E"), (.85, "#8AB8FF"), (.4, "#F58CC8"), (.65, "#7CF0C0"))):
        box((-.65 + w / 2 + (i % 2) * .1, .13 + .03 * i, .56 - i * .15), (w, .02, .06), c, "soft", r=0, rot=(-12, 0, 0))


def robot():
    box((0, 0, .32), (1.15, .85, .85), "#F4F6FA", "shiny", r=.22); box((0, -.42, .34), (.9, .08, .52), "#17203A", "shiny", r=.12); box((0, 0, -.55), (.8, .6, .62), "#F4F6FA", "shiny", r=.16); tube([(0, 0, .74), (0, 0, .98)], .035, "#9AA3B2", "metal"); ball((0, 0, 1.02), .09, "#E84FC0", "soft")
    for s in (-1, 1):
        ball((s * .2, -.48, .38), (.09, .03, .12), "#28D5E8", "glow"); cyl((s * .62, 0, .32), .16, .12, "#7B61FF", "shiny", rot=(0, 90, 0)); tube([(s * .42, 0, -.4), (s * .72, -.1, -.5), (s * .74, -.3, -.25)], .085, "#D5DAE4", "shiny"); ball((s * .74, -.32, -.2), .13, "#7B61FF", "shiny")
    tube(arc(.13, 200, 340, y=-.47, z=.25), .022, "#28D5E8", "glow"); cyl((0, -.31, -.5), .12, .04, "#28D5E8", "soft", rot=FACE)


def lock():
    box((0, 0, -.32), (1.3, .5, 1.05), "#F2B52C", "shiny", r=.14); tube([(-.4, 0, .1), (-.4, 0, .45)] + arc(.4, 180, 0, z=.45) + [(.4, 0, .1)], .11, "#C9CED6", "metal", smooth=False); cyl((0, -.25, -.22), .15, .05, "#23283A", rot=FACE); box((0, -.26, -.48), (.12, .05, .38), "#23283A", r=.02)


def camera():
    box((0, 0, -.1), (1.8, .55, 1.1), "#2B3346", "shiny", r=.12); box((0, 0, .55), (.7, .45, .3), "#2B3346", "shiny", r=.08); box((0, -.28, .2), (1.8, .02, .2), "#C9CED6", "metal", r=0)
    for r, y, c in ((.48, -.4, "#17203A"), (.4, -.56, "#3B4866"), (.3, -.6, "#4FA3E0")):
        cyl((0, y, -.12), r, .28, c, "shiny", rot=FACE)
    ball((-.1, -.76, .0), .06, "#FFFFFF", "soft"); cyl((.62, 0, .5), .11, .1, "#E4574C", "shiny"); box((-.65, -.29, .28), (.22, .03, .14), "#FFF1CF", "soft", r=.02)


def shield():
    p = [(0, 1.0), (.8, .72), (.76, -.1), (.5, -.62), (0, -1.0), (-.5, -.62), (-.76, -.1), (-.8, .72)]
    plate(p, .18, "#2F80ED", "shiny", r=.08); plate([(x * .8, z * .8) for x, z in p], .08, "#5BA4F5", "shiny", at=(0, -.16, 0), r=.03); tube([(-.34, -.26, .02), (-.08, -.26, -.27), (.38, -.26, .34)], .1, "#FFFFFF", "shiny", smooth=False)


def warning():
    t = np.radians((90, 210, 330)); pts = []
    for a in t:
        pts += [(.82 * math.cos(a) + .18 * math.cos(b), .82 * math.sin(a) - .12 + .18 * math.sin(b)) for b in np.linspace(a - 1.047, a + 1.047, 8)]
    plate(pts, .16, "#F2B52C", "shiny", r=.07); tube([(0, -.2, .42), (0, -.2, -.12)], .11, "#23283A", smooth=False, taper=[1.15, .7]); ball((0, -.2, -.36), .115, "#23283A")


# study

def book():
    for s in (-1, 1):
        box((s * .5, .05, -.1), (1.02, .06, 1.4), "#2F6F8F", r=.03, rot=(0, 0, s * 14)); box((s * .48, -.05, -.08), (.94, .14, 1.28), "#FFFDF5", r=.04, rot=(0, 0, s * 14))
        for i in range(6):
            tube([(s * .16 + (0 if s > 0 else -.0), -.18 + .02, .38 - i * .17), (s * (.82 if i % 3 else .62), -.0 - .02, .38 - i * .17)], .02, "#B9C0CC", smooth=False)
    plate([(-.07, 0), (.07, 0), (.07, -.5), (0, -.42), (-.07, -.5)], .02, "#E4574C", at=(.25, -.2, .55))


def pencil():
    r = (0, 40, 0); d = np.array((math.sin(math.radians(40)), 0, math.cos(math.radians(40))))
    cyl(tuple(d * .05), .17, 1.35, "#F2B52C", "shiny", rot=r); cyl(tuple(d * .78), .175, .14, "#C9CED6", "metal", rot=r); cyl(tuple(d * .93), .165, .2, "#F2847B", rot=r, bevel=.05); lathe(tuple(d * -.62), [(.02, -.38), (.17, 0)], "#F3D9B0", rot=r); lathe(tuple(d * -.62), [(.005, -.4), (.065, -.26)], "#23283A", rot=r)
    tube([(-.75, 0, -.85), (-.45, 0, -.72), (-.15, 0, -.9), (.2, 0, -.75), (.6, 0, -.88)], .03, "#2F80ED")


def graduation():
    box((0, 0, .32), (1.45, 1.45, .08), "#23283A", "shiny", r=.03, rot=(14, 0, 45)); lathe((0, 0, -.35), [(.55, 0), (.52, .55), (.5, .55), (.5, .02)], "#23283A", "fabric"); ball((0, 0, .4), .06, "#F2B52C", "shiny")
    tube([(0, -.02, .4), (.6, -.5, .26), (.74, -.6, -.1)], .03, "#F2B52C"); lathe((.74, -.6, -.42), [(.11, 0), (.08, .28), (.05, .34)], "#F2B52C", "fabric"); cyl((-.1, -.5, -.72), .14, 1.1, "#FFF6E0", rot=(0, 80, 0)); cyl((-.1, -.5, -.72), .15, .12, "#E4574C", "shiny", rot=(0, 80, 0))


def calendar():
    box((0, 0, -.1), (1.6, .2, 1.55), "#FFFFFF", r=.08); box((0, -.02, .5), (1.6, .22, .4), "#E4574C", "shiny", r=.08)
    for x in (-.45, .45):
        tube([(x, -.05, .55), (x, -.05, .9)], .05, "#C9CED6", "metal", smooth=False)
    for r in range(4):
        for c in range(5):
            box((-.56 + c * .28, -.11, .12 - r * .25), (.18, .03, .16), "#2FB463" if r * 5 + c < 9 else "#D9DEE6", r=.03)


def magnifier():
    tube([(-.15 + .55 * math.cos(a), 0, .25 + .55 * math.sin(a)) for a in np.linspace(0, 6.28, 40)], .09, "#3B4866", "shiny", closed=True); cyl((-.15, 0, .25), .52, .05, "#BFE6F7", "shiny", rot=FACE); tube([(.27, 0, -.17), (.8, 0, -.72)], .11, "#E4574C", "shiny", smooth=False); tube(arc(.36, 100, 160, x=-.15, z=.25, y=-.06), .035, "#FFFFFF", "soft")


def speech():
    plate([(x, z + .2) for x, z in rounded(1.7, 1.15, .32)], .2, "#2F80ED", "shiny", r=.06); plate([(-.5, -.25), (-.1, -.25), (-.6, -.8)], .2, "#2F80ED", "shiny", r=.05)
    for x in (-.42, 0, .42):
        ball((x, -.18, .2), .12, "#FFFFFF", "shiny")


# health

def dumbbell():
    r = (0, 78, 0); d = np.array((math.sin(math.radians(78)), 0, math.cos(math.radians(78)))); cyl((0, 0, 0), .09, 1.3, "#C9CED6", "metal", rot=r)
    for s in (-1, 1):
        for k, q, c in ((.5, .48, "#F0502F"), (.7, .4, "#23283A"), (.87, .28, "#F0502F")):
            cyl(tuple(d * s * k), q, .17, c, "shiny", rot=r, bevel=.04)


def heart():
    for s in (-1, 1):
        ball((s * .3, 0, .14), (.47, .36, .84), "#E4374C", "shiny", rot=(0, s * 38, 0))
    tube([(-.98, -.42, 0), (-.4, -.42, 0), (-.25, -.42, .32), (-.05, -.42, -.4), (.12, -.42, .2), (.22, -.42, 0), (.98, -.42, 0)], .045, "#FFFFFF", "soft", smooth=False)


def moon():
    out = [(.85 * math.cos(a), .85 * math.sin(a)) for a in np.radians(np.linspace(50, 310, 40))]; t = np.radians(np.linspace(310, 50, 30)) ; inner = [(.38 + .68 * math.cos(a) * 1.0, .66 * math.sin(a)) for a in np.radians(np.linspace(262, 98, 30))]
    plate([(x - .1, z) for x, z in out + inner], .24, "#FFD869", "soft", r=.08); tube(arc(.12, 200, 340, x=-.58, z=.05, y=-.24), .025, "#B8862A")
    for x, z, k in ((.45, .1, .5), (.68, .42, .38), (.86, .68, .27)):
        tube([(x - .22 * k, -.1, z + .22 * k), (x + .22 * k, -.1, z + .22 * k), (x - .22 * k, -.1, z - .22 * k), (x + .22 * k, -.1, z - .22 * k)], .05, "#8AB8FF", "soft", smooth=False)


def lotus():
    for n, r, h, c in ((9, .8, .35, "#F29BB8"), (8, .58, .62, "#F7B6CB"), (6, .32, .8, "#FBD3DF")):
        for i in range(n):
            a = i * 2 * math.pi / n + r
            ball((r * .62 * math.cos(a), r * .5 * math.sin(a), -.25 + h * .45), (.2, .07, .42), c, "shiny", rot=(math.degrees(-math.sin(a)) * .75 * r, math.degrees(math.cos(a)) * .85 * r, 0))
    cyl((0, 0, .02), .2, .25, "#F2C14B"); ball((0, .1, -.55), (1.0, .7, .06), "#4F9A4B", "shiny")


# money and business

def wallet():
    for i, c in enumerate(("#6BB37A", "#8CC79A")):
        box((-.05 + i * .12, .06 - i * .05, .42 + i * .08), (1.25, .03, .7), c, r=.03, rot=(0, -6 + i * 8, 0))
    box((0, 0, -.2), (1.75, .36, 1.1), "#8A5638", "shiny", r=.12); box((.68, -.2, -.2), (.5, .08, .34), "#6B4028", "shiny", r=.08); ball((.58, -.26, -.2), .07, "#F2C14B", "metal")
    for z in (.27, -.67):
        tube([(-.78, -.19, z), (.4, -.19, z)], .012, "#E8C49A", smooth=False)


def piggy():
    ball((0, 0, -.05), (.88, .62, .66), "#F29BB0", "shiny"); cyl((-.82, -.22, -.02), .21, .2, "#F7B6C6", "shiny", rot=(90, 0, -60), bevel=.05)
    for d in (-.07, .07):
        ball((-.92 + d * .5, -.32 - abs(d) * .2, -.02 + d), .035, "#B85C74")
    ball((-.55, -.47, .2), .06, "#23283A", "shiny")
    for x in (-.5, .48):
        for y in (-.3, .3):
            cyl((x, y, -.72), .14, .3, "#E88AA0", "shiny")
    for y in (-.25, .3):
        plate([(-.15, 0), (.15, 0), (-.05, .32)], .06, "#E88AA0", "shiny", at=(-.42, y, .5), r=.03)
    tube([(.85, 0, .05), (1.0, -.05, .15), (.94, -.1, .28), (.86, 0, .2)], .035, "#E88AA0"); box((.05, 0, .6), (.4, .06, .04), "#8E3F55", r=.01); cyl((.05, 0, .82), .24, .06, "#F2B52C", "metal", rot=FACE)


def card():
    box((.1, .12, .2), (1.75, .05, 1.1), "#F28C28", "shiny", r=.024, rot=(0, -14, 0)); box((-.02, 0, -.12), (1.75, .05, 1.1), "#2F5FD0", "shiny", r=.024, rot=(0, 8, 0)); box((-.52, -.04, .1), (.28, .03, .22), "#F2C14B", "metal", r=.012, rot=(0, 8, 0))
    for i in range(4):
        box((-.62 + i * .36, -.04, -.27 - i * .05), (.26, .02, .06), "#DCE6FA", r=0, rot=(0, 8, 0))
    for x, c in ((.48, "#E4574C"), (.64, "#F2B52C")):
        cyl((x, -.045 - (x > .5) * .01, -.5), .13, .02, c, "shiny", rot=FACE)


def banknotes():
    for i, c in enumerate(("#4F9A6A", "#6BB37A", "#5AA874")):
        box((.0 + i * .05, .1 - i * .1, -.45 + i * .28), (1.8, .05, .8), c, r=.02, rot=(0, -10 + i * 9, 0))
        box((.0 + i * .05, .065 - i * .1, -.45 + i * .28), (1.62, .02, .64), "#CFE9D4", r=0, rot=(0, -10 + i * 9, 0)); cyl((.0 + i * .05, .05 - i * .1, -.45 + i * .28), .23, .02, c, rot=FACE)
    box((0, -.2, .1), (.22, .06, .86), "#F2C14B", r=.02, rot=(0, 8, 0))


def house():
    box((0, 0, -.35), (1.35, 1.0, 1.05), "#FFF1D6", r=.04)
    for s in (-1, 1):
        box((s * .43, 0, .48), (1.08, 1.25, .12), "#D65745", "shiny", r=.04, rot=(0, s * 38, 0))
    plate([(-.66, 0), (.66, 0), (0, .55)], .96, "#FFF1D6", at=(0, 0, .15)); box((-.3, -.51, -.55), (.36, .05, .65), "#8A5638", r=.02); ball((-.19, -.55, -.55), .03, "#F2C14B"); box((.32, -.51, -.28), (.4, .05, .4), "#8FD0F0", "soft", r=.02); box((.32, -.54, -.28), (.03, .03, .4), "#FFFFFF", r=0); box((.32, -.54, -.28), (.4, .03, .03), "#FFFFFF", r=0); box((.45, .1, .72), (.2, .2, .5), "#B5533C", r=.02); ball((.75, -.35, -.75), (.25, .22, .2), "#5FAE4A", "fabric"); box((0, 0, -.9), (1.9, 1.4, .07), "#8CC46A", r=.03)


def parcel():
    box((0, 0, -.15), (1.4, 1.1, 1.15), "#C99A66", r=.03, rot=(0, 0, 18)); box((0, 0, .43), (1.42, .22, .02), "#EBD9B4", r=0, rot=(0, 0, 18)); box((.17, -.53, .2), (.22, .04, .5), "#EBD9B4", r=0, rot=(0, 0, 18)); box((-.28, -.655, -.35), (.46, .03, .32), "#FFFFFF", r=0, rot=(0, 0, 18))
    for i in range(7):
        box((-.44 + i * .05, -.72 + i * .017, -.33), (.022, .01, .16), "#23283A", r=0, rot=(0, 0, 18))


def gift():
    box((0, 0, -.35), (1.3, 1.1, 1.0), "#E4574C", "shiny", r=.04); box((0, 0, .22), (1.45, 1.25, .26), "#F0705F", "shiny", r=.04); box((0, 0, -.27), (.24, 1.14, 1.24), "#FFE3A0", "shiny", r=.01); box((0, -.6, .22), (.26, .1, .28), "#FFE3A0", "shiny", r=.01)
    for s in (-1, 1):
        tube([(0, -.1, .4), (s * .3, -.1, .78), (s * .56, -.1, .62), (s * .36, -.1, .42), (0, -.1, .4)], .075, "#FFE3A0", "shiny")
    ball((0, -.12, .43), .12, "#FFD56B", "shiny")


def target():
    for r, c, y in ((.95, "#E4574C", 0), (.72, "#FFFFFF", -.05), (.5, "#E4574C", -.1), (.27, "#FFFFFF", -.15), (.12, "#E4574C", -.2)):
        cyl((-.08, y, -.05), r, .12, c, "shiny", rot=FACE)
    tube([(-.08, -.25, -.05), (.72, -.75, .75)], .035, "#8A5638", smooth=False)
    for d in ((.12, 0), (0, .12)):
        plate([(0, 0), (.26, .26), (.26 + d[0], .26 + d[1]), (d[0], d[1])], .03, "#2F80ED", "shiny", at=(.6, -.72, .62))


def rocket():
    r = (0, 28, 0); q = math.radians(28); p = lambda x, z: (x * math.cos(q) + z * math.sin(q), 0, -x * math.sin(q) + z * math.cos(q))
    lathe(p(0, -.45), [(.24, 0), (.36, .35), (.38, .7), (.28, 1.1)], "#F7F8FA", "shiny", rot=r); lathe(p(0, .65), [(.28, 0), (.16, .25), (.02, .42)], "#E4574C", "shiny", rot=r); x, y, z = p(0, .28); cyl((x, -.36, z), .16, .06, "#C9CED6", "metal", rot=FACE); cyl((x, -.39, z), .115, .06, "#4FA3E0", "soft", rot=FACE)
    for s in (-1, 1):
        plate([(s * .28, .15), (s * .62, -.35), (s * .24, -.05)], .08, "#E4574C", "shiny", at=p(0, -.35), rot=(0, 28, 0), r=.03)
    for k, c in ((.26, "#F28C28"), (.17, "#FFD869")):
        x, y, z = p(0, -.62); ball((x, -.1 if k < .2 else 0, z), (k, k * .8, k * 1.9), c, "soft", rot=r)


def megaphone():
    r = (0, 70, 0); lathe((-.35, 0, .0), [(.17, 0), (.22, .35), (.62, 1.15), (.56, 1.15), (.16, .35)], "#E4574C", "shiny", rot=r); lathe((-.62, 0, -.1), [(.2, 0), (.2, .3)], "#FFFFFF", "shiny", rot=r); tube([(-.25, 0, -.12), (-.2, 0, -.65)], .09, "#23283A", smooth=False)
    for a in (-22, 5, 32):
        q = math.radians(a); tube([(.85 + .12 * math.cos(q), 0, .42 + .35 * math.sin(q)), (.85 + .34 * math.cos(q), 0, .42 + .8 * math.sin(q))], .045, "#F2B52C", "soft", smooth=False)


def scales():
    tube([(0, 0, -.8), (0, 0, .75)], .06, "#F2C14B", "metal", smooth=False); cyl((0, 0, -.85), .42, .1, "#F2C14B", "metal"); ball((0, 0, .8), .1, "#F2C14B", "metal"); tube([(-.8, 0, .72), (0, 0, .62), (.8, 0, .5)], .05, "#F2C14B", "metal", smooth=False)
    for x, z in ((-.8, .72), (.8, .5)):
        for d in (-.28, .28):
            tube([(x, 0, z), (x + d, 0, z - .72)], .014, "#B8862A", smooth=False)
        lathe((x, 0, z - .9), [(.05, 0), (.25, .05), (.36, .18), (.33, .18), (.2, .08)], "#F2C14B", "metal")
    cyl((-.8, 0, -.02), .16, .1, "#F2B52C", "shiny"); ball((.8, 0, -.2), .14, "#E4374C", "shiny")


def sprout():
    lathe((0, 0, -.9), [(.42, 0), (.6, .6), (.68, .62), (.68, .75), (.56, .75), (.52, .65)], "#D9774A", "shiny"); cyl((0, 0, -.22), .54, .06, "#5B3A27"); tube([(0, 0, -.25), (.03, 0, .15), (0, 0, .5)], .055, "#5FAE4A")
    for s in (-1, 1):
        ball((s * .36, 0, .58 + .12 * (s > 0)), (.38, .12, .19), "#6BC255", "shiny", rot=(0, s * -28, 0))


# Vietnam, travel, and celebrations

def conical_hat():
    lathe((0, 0, -.42), [(1.05, 0), (.02, .95), (.0, .97)], "#F0DDB0", "fabric", rot=(-14, 0, 0))
    for k in np.linspace(.12, .95, 9):
        tube([(1.06 * k * math.cos(a), 1.06 * k * math.sin(a) * .97 + .25 * (.95 - .95 * k) - .0, -.42 + .95 * (1 - k) - .24 * k * math.sin(a)) for a in np.linspace(0, 6.28, 50)], .013, "#C9A96B", closed=True)
    tube([(-.72, -.35, -.35), (-.35, -.5, -.85), (.3, -.5, -.9), (.72, -.35, -.35)], .05, "#E4709A", "shiny")


def lantern():
    lathe((0, 0, .05), [(.12 + .55 * math.cos(a), .58 * math.sin(a)) for a in np.linspace(-1.45, 1.45, 20)], "#E4473C", "soft")
    for i in range(10):
        a = i * math.pi / 5
        tube([((.13 + .55 * math.cos(q)) * math.cos(a), (.13 + .55 * math.cos(q)) * math.sin(a), .05 + .58 * math.sin(q)) for q in np.linspace(-1.45, 1.45, 16)], .014, "#B8322A")
    for z in (-.56, .66):
        cyl((0, 0, z), .22, .1, "#F2C14B", "metal")
    tube([(0, 0, .7), (0, 0, 1.0)], .025, "#8A5638"); lathe((0, 0, -1.02), [(.13, 0), (.09, .3), (.04, .42)], "#F2C14B", "fabric")


def drum():
    """A bronze drum like the ones from Đông Sơn, tilted to show its face."""
    lathe((0, 0, -.8), [(.72, 0), (.6, .5), (.62, .8), (.86, 1.05), (.9, 1.25), (.8, 1.3)], "#A9713B", "metal", rot=(28, 0, 0))
    c, s = math.cos(math.radians(28)), math.sin(math.radians(28)); on = lambda x, y, z=1.315: (x, y * c - z * s, -.8 + y * s + z * c)
    for r in (.22, .42, .6, .76):
        tube([on(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 6.28, 50)], .016, "#F0C98A", "metal", closed=True)
    for i in range(14):
        a = i * 2 * math.pi / 14; b = math.pi / 14; tube([on(.07 * math.cos(a - b), .07 * math.sin(a - b)), on(.2 * math.cos(a), .2 * math.sin(a)), on(.07 * math.cos(a + b), .07 * math.sin(a + b))], .016, "#F0C98A", "metal", smooth=False)
        for q in (.0, .17):
            tube([on(.48 * math.cos(a + q), .48 * math.sin(a + q)), on(.54 * math.cos(a + q + .08), .54 * math.sin(a + q + .08))], .014, "#F0C98A", "metal", smooth=False)


def boat():
    """An old royal boat with a dragon-red hull and a square sail."""
    hull = [(-1.0, .02), (-.86, -.34), (-.6, -.52), (.55, -.52), (.84, -.34), (1.02, .1), (.72, -.08), (-.7, -.08)]
    plate(hull, .5, "#8E2F22", "shiny", at=(0, 0, -.2), r=.03)
    tube([(-1.02, -.27, -.16), (-.7, -.27, -.27), (.72, -.27, -.27), (1.04, -.27, -.08)], .035, "#F0C24A", "metal")
    for x in (-.5, -.2, .1, .4):
        cyl((x, -.27, -.46), .06, .03, "#F0C24A", "metal", rot=FACE)
    cyl((0, 0, .38), .035, 1.35, "#6B4429")
    sheet_pts = [(-.62, .95), (.62, .95), (.7, .5), (.62, .0), (-.62, .0), (-.54, .5)]
    plate(sheet_pts, .03, "#F6E3B4", "fabric", at=(0, -.08, .0), r=.01)
    for z in (.95, .64, .32, .0):
        tube([(-.64, -.12, z), (.66, -.12, z)], .022, "#8A5638")
    plate([(0, 0), (.42, -.09), (0, -.2)], .02, "#E0463C", "fabric", at=(0, 0, 1.2), r=.005)
    for i, c in enumerate(("#4FA3C7", "#7CC4DC")):
        tube([(-1.15 + .1 * i, -.34 - .06 * i, -.7 - .1 * i)] + [(x, -.34 - .06 * i, -.7 - .1 * i + .045 * math.sin(x * 9 + i * 2)) for x in np.linspace(-1.0, 1.0, 22)], .05, c, "shiny")


def dragon():
    """A golden dragon in the long, waving shape of the Lý kings' time, rising to the sky."""
    t = np.linspace(0, 1, 70)
    body = [(-.62 + 1.0 * q + .0, .12 * math.cos(q * 15), -.92 + 1.45 * q + .0) for q in t]
    body = [(x + .36 * math.sin(q * 15.5) * (1 - .35 * q), y, z) for (x, y, z), q in zip(body, t)]
    tube(body, .16, "#F2B92F", "shiny", taper=[.12, .5, .8, 1, 1.05, 1.0, .95])
    for k in range(5, 66, 3):                                              # a red crest along the back
        x, y, z = body[k]; ball((x, y - .02, z + .15 * (.45 + .55 * k / 66)), (.035, .035, .075), "#D8432F", "shiny")
    hx, hy, hz = body[-1]
    ball((hx + .06, hy - .05, hz + .08), (.25, .2, .2), "#F2B92F", "shiny"); ball((hx + .29, hy - .09, hz + .03), (.19, .15, .12), "#F7CC55", "shiny")
    ball((hx + .24, hy - .09, hz - .08), (.15, .11, .05), "#C23A2B", "shiny")
    for d in (-.07, .07):
        ball((hx + .43, hy - .16 + d, hz + .1), .03, "#8A5A14")
    ball((hx + .12, hy - .23, hz + .17), .075, "#FFFFFF", "shiny"); ball((hx + .145, hy - .295, hz + .17), .038, "#1E1712", "shiny")
    for d in (-.12, .1):
        tube([(hx - .02, hy + d, hz + .24), (hx - .14, hy + d, hz + .42), (hx - .1, hy + d, hz + .58)], .035, "#FFF0C2", taper=[1.2, .8, .3])
    for k, (a, c) in enumerate(((.34, .0), (.1, -.14), (-.12, -.2), (-.02, .16))):
        tube([(hx - .1, hy - .04, hz + .1 + c * .4), (hx - .28, hy - .04, hz + .1 + c), (hx - .42, hy - .04, hz + .2 + c + a * .3)], .05, "#D8432F", taper=[1.2, .8, .15])
    for d in (-.13, .02):
        tube([(hx + .4, hy + d - .06, hz + .02), (hx + .56, hy + d - .1, hz - .1), (hx + .5, hy + d - .1, hz - .28)], .018, "#FFF0C2", taper=[1, .8, .3])
    for k in (24, 46):                                                     # legs
        x, y, z = body[k]
        tube([(x, y - .1, z), (x + .16, y - .22, z - .12), (x + .3, y - .24, z - .04)], .055, "#F2B92F", "shiny", taper=[1.2, 1, .7])
        for e in (-.07, 0, .07):
            ball((x + .35, y - .24, z - .04 + e), (.05, .02, .018), "#FFF0C2")
    for x, z, r in ((-.72, -.62, .17), (-.5, -.72, .2), (-.25, -.68, .16), (.62, -.12, .13), (.8, -.16, .16)):
        ball((x, -.3, z), (r, r * .6, r * .62), "#FFFFFF")


def peach_blossom():
    lathe((0, 0, -.95), [(.2, 0), (.34, .3), (.24, .6), (.2, .72), (.17, .72), (.2, .55)], "#3E6E8E", "shiny"); br = [((0, 0, -.3), (-.1, 0, .2), (-.5, 0, .85)), ((0, 0, -.2), (.2, 0, .3), (.6, 0, .7)), ((-.05, 0, .1), (.05, 0, .5), (.02, 0, 1.0)), ((-.2, 0, .35), (-.55, 0, .35), (-.8, 0, .5)), ((.25, 0, .35), (.6, 0, .25), (.85, 0, .3))]
    g = rand("dao")
    for a, b, c in br:
        tube([a, b, c], .035, "#6B4329", taper=[1.3, .9, .4]); a, b, c = map(np.array, (a, b, c))
        for t in np.linspace(.35, 1, 5):
            p = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c + np.array((g.uniform(-.07, .07), -.08, g.uniform(-.07, .07)))
            for i in range(5):
                q = i * 1.257 + t; ball((p[0] + .075 * math.cos(q), p[1], p[2] + .075 * math.sin(q)), (.06, .02, .06), "#F47C9E" if i % 2 else "#F990AE", "shiny")
            ball((p[0], p[1] - .025, p[2]), .03, "#FFE08A")


def scooter():
    for x in (-.68, .68):
        cyl((x, 0, -.6), .3, .16, "#23283A", rot=FACE, bevel=.05); cyl((x, -.06, -.6), .15, .1, "#C9CED6", "metal", rot=FACE)
    box((-.45, 0, -.15), (.85, .34, .42), "#4FB3BF", "shiny", r=.18); box((-.45, 0, .12), (.8, .32, .14), "#6B3E22", "shiny", r=.06); box((.12, 0, -.5), (.6, .32, .1), "#4FB3BF", "shiny", r=.04); box((.52, 0, -.02), (.12, .38, .9), "#4FB3BF", "shiny", r=.05, rot=(0, -16, 0)); tube([(.42, 0, .4), (.36, 0, .62)], .045, "#C9CED6", "metal"); tube([(.3, -.4, .62), (.4, 0, .62), (.3, .4, .62)], .04, "#23283A"); ball((.5, -.02, .52), .14, "#FFF1CF", "soft"); ball((.68, 0, -.35), (.36, .14, .18), "#4FB3BF", "shiny")


def suitcase():
    box((0, 0, -.15), (1.2, .5, 1.45), "#F2B52C", "shiny", r=.14); tube([(-.3, 0, .55), (-.3, 0, .95), (.3, 0, .95), (.3, 0, .55)], .045, "#5B6472", "metal", smooth=False)
    for x in (-.36, -.12, .12, .36):
        box((x, -.25, -.15), (.07, .04, 1.2), "#D99A1E", r=.02)
    for x in (-.42, .42):
        ball((x, 0, -.93), .09, "#23283A")
    cyl((.28, -.29, .2), .17, .03, "#E4574C", rot=FACE); box((-.25, -.29, -.4), (.36, .03, .24), "#3E8EA8", r=.02, rot=(0, 14, 0))


def globe():
    ball((0, 0, .15), .72, "#4FA3E0", "shiny"); g = rand("land")
    for x, z, w, h, a in ((-.3, .45, .3, .2, 20), (.22, .3, .34, .26, -10), (.05, -.12, .2, .3, 10), (-.4, .0, .16, .24, 30)):
        y = -math.sqrt(max(.0, .72 ** 2 - x * x - (z - .15) ** 2)); ball((x, y * .93, z), (w, .09, h), "#6BC255", "shiny", rot=(0, a, math.degrees(math.atan2(x, -y))))
    tube(arc(.85, -75, 95, z=.15), .045, "#F2C14B", "metal"); tube([(.2, 0, -.68), (0, 0, -.85)], .05, "#F2C14B", "metal"); cyl((0, 0, -.9), .42, .1, "#8A5638", "shiny")


def sun():
    ball((0, 0, 0), .56, "#FFC933", "soft")
    for i in range(12):
        a = i * math.pi / 6; k = .98 if i % 2 else .9
        tube([(.7 * math.cos(a), 0, .7 * math.sin(a)), (k * math.cos(a), 0, k * math.sin(a))], .06, "#FFB020", "soft", smooth=False)


def umbrella():
    for i in range(8):
        a, b = i * math.pi / 4, (i + 1) * math.pi / 4
        sheet(lambda u, v, a=a, b=b: (.98 * np.sin(v * 1.45) * np.cos(a + (b - a) * u), .98 * np.sin(v * 1.45) * np.sin(a + (b - a) * u), .05 + .8 * np.cos(v * 1.45) - .08 * v ** 4 * np.sin(u * math.pi) * -1), 8, 14, "#2F80ED" if i % 2 else "#F7F8FA", "shiny", .02)
    tube([(0, 0, .95), (0, 0, -.7)], .035, "#8A5638", smooth=False); tube(arc(.15, 180, 360, x=.15, z=-.7), .045, "#8A5638")
    for x, z in ((-.7, -.35), (-.45, -.75), (.55, -.3), (.8, -.7)):
        lathe((x, -.2, z), [(.0, .2), (.06, .02), (.075, -.05), (.04, -.11)], "#6FC3EC", "shiny")


ALL = {f.__name__: f for f in (
    coffee, noodles, bread, rice, vegetables, apple, water, scarf, earrings, handbag, dress, ao_dai, shoes, sneaker, lipstick, mirror, laptop, robot, lock, camera, shield, warning,
    book, pencil, graduation, calendar, magnifier, speech, dumbbell, heart, moon, lotus, wallet, piggy, card, banknotes, house, parcel, gift, target, rocket, megaphone, scales, sprout,
    conical_hat, lantern, drum, boat, dragon, peach_blossom, scooter, suitcase, globe, sun, umbrella)}


def main():
    import render_fox
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--only", nargs="+", default=list(ALL), choices=list(ALL))
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--size", type=int, default=720)
    a = p.parse_args()
    from PIL import Image
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in a.only:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ALL[name]()
        cam = render_fox.stage()
        sc = bpy.context.scene
        bpy.data.objects["floor"].hide_render = True
        cam.data.type, cam.data.ortho_scale = "ORTHO", 2.5
        cam.location = Vector((3.2, -12, 3.0))
        cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
        for o in bpy.data.lights:
            o.energy *= 0.55
        r = sc.render
        r.resolution_x = r.resolution_y = a.size
        sc.cycles.samples = a.samples
        r.image_settings.color_mode = "RGBA"
        r.filepath = str(out / f"prop_{name}.png")
        bpy.ops.render.render(write_still=True)
        Image.open(r.filepath).save(out / f"prop_{name}.webp", quality=88, method=6)
        Path(r.filepath).unlink()
        print("object", name, flush=True)


if __name__ == "__main__":
    main()
