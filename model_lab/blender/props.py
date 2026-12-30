"""The ten story props as simple 3D objects, facing the camera (-Y), about 2 units across."""

import math

import numpy as np

import sdf
from fox_model import V, cap, lin, material, spline

rnd = lambda x, z, y=0.0: (x, y, z)


def extra_materials(fox):
    fox.mat |= {
        "gold": material("p_gold", lin("#F3B32B"), 0.28, metal=0.25, coat=0.6),
        "p_yellow": material("p_yellow", lin("#FFC933"), 0.35, coat=0.5, emit=0.25),
        "p_blue": material("p_blue", lin("#3B7BE0"), 0.4, coat=0.4), "p_green": material("p_green", lin("#2FB463"), 0.4, coat=0.4),
        "p_grey": material("p_grey", lin("#9AA3B2"), 0.35, metal=0.5), "p_dark": material("p_dark", lin("#23283A"), 0.35, coat=0.5),
        "p_white": material("p_white", lin("#FBFAF7"), 0.55), "p_red": material("p_red", lin("#E04436"), 0.4, coat=0.4),
        "p_screen": material("p_screen", lin("#7CC4F5"), 0.25, coat=0.6, emit=0.2), "p_skin": material("p_skin", lin("#C98B62"), 0.7),
        "p_line": material("p_line", lin("#B9C0CC"), 0.6),
    }


def blob(fox, name, fn, r, mat, step=0.03):
    return fox.mesh(name, *sdf.mesh(fn, (-r, -r, -r), (r, r, r), step), mat)


def box(fox, c, h, mat, r=0.06):
    c, h = np.array(c, np.float32), np.array(h, np.float32)
    v, f = sdf.mesh(lambda p: sdf.box(p, c, h, min(r, h.min() * 0.9)), c - h - 0.06, c + h + 0.06, max(0.012, float(h.min()) / 6))
    return fox.mesh("box", v, f, mat)


def disc(fox, c, r, d, mat, step=0.025, axis=1):
    c = np.array(c, np.float32)

    def fn(p):
        q = p - c
        o = [i for i in range(3) if i != axis]
        a = np.stack([np.hypot(q[..., o[0]], q[..., o[1]]) - r, np.abs(q[..., axis]) - d], -1) + 0.03
        return np.linalg.norm(np.maximum(a, 0), axis=-1) + np.minimum(a.max(-1), 0) - 0.03
    h = np.full(3, r + 0.08); h[axis] = d + 0.08
    v, f = sdf.mesh(fn, c - h, c + h, step)
    return fox.mesh("disc", v, f, mat)


def lightbulb(fox):
    blob(fox, "bulb", lambda p: sdf.union(sdf.ellipsoid(p, (0, 0, .25), (.68, .68, .68)), sdf.cone(p, (0, 0, -.1), (0, 0, -.55), .42, .28), .25), 1.0, "p_yellow")
    for z in (-.66, -.78, -.90):
        disc(fox, (0, 0, z), .27, .05, "p_grey", axis=2)
    disc(fox, (0, 0, -1.0), .14, .05, "p_dark", axis=2)
    for a in np.linspace(-0.2, math.pi + 0.2, 7):
        fox.tube("ray", [(.88 * math.cos(a), 0, .25 + .88 * math.sin(a)), (1.10 * math.cos(a), 0, .25 + 1.10 * math.sin(a))], .045, "p_yellow")


def chart_up(fox):
    for i, h in enumerate((.35, .60, .85, 1.25)):
        box(fox, (-.72 + .48 * i, 0, -.9 + h / 2), (.17, .15, h / 2), "p_blue")
    box(fox, (0, 0, -.97), (1.05, .22, .06), "p_grey")
    fox.tube("line", [rnd(-.9, -.25, -.3), rnd(-.35, .10, -.3), rnd(.05, -.02, -.3), rnd(.72, .72, -.3)], .07, "p_green")
    fox.mesh("tip", [(.98, -.3, 1.0), (.50, -.3, .84), (.84, -.3, .48), (.98, -.18, 1.0), (.50, -.18, .84), (.84, -.18, .48)],
             [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], "p_green", smooth=False)


def checklist(fox):
    box(fox, (0, .05, -.05), (.78, .06, 1.0), "p_blue", .05)
    box(fox, (0, -.03, -.10), (.66, .04, .86), "p_white", .03)
    box(fox, (0, -.08, .92), (.28, .09, .12), "p_grey", .06)
    for z in (.42, -.08, -.58):
        fox.tube("tick", [rnd(-.50, z, -.12), rnd(-.38, z - .13, -.12), rnd(-.16, z + .16, -.12)], .05, "p_green")
        fox.tube("row", [rnd(.02, z, -.1), rnd(.48, z, -.1)], .04, "p_line")


def coins(fox):
    for x, n in ((-.52, 3), (.42, 5)):
        for i in range(n):
            disc(fox, (x + .03 * (-1) ** i, 0, -.88 + .20 * i), .42, .085, "gold", axis=2)
    disc(fox, (-.42, -.25, .42), .42, .08, "gold")
    disc(fox, (-.42, -.34, .42), .31, .02, "p_yellow")
    fox.tube("mark", spline([(-.32, -.38, .56), (-.47, -.38, .60), (-.52, -.38, .48), (-.42, -.38, .42), (-.32, -.38, .35), (-.38, -.38, .24), (-.53, -.38, .28)], 24), .03, "gold")
    fox.tube("mark", [(-.42, -.38, .68), (-.42, -.38, .16)], .024, "gold")


def phone(fox):
    box(fox, (0, 0, 0), (.58, .09, 1.05), "p_dark", .08)
    box(fox, (0, -.08, .02), (.50, .03, .90), "p_screen", .025)
    fox.mesh("play", [(-.16, -.15, .30), (-.16, -.15, -.14), (.24, -.15, .08), (-.16, -.10, .30), (-.16, -.10, -.14), (.24, -.10, .08)],
             [(0, 1, 2), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], "p_white", smooth=False)
    for z, w in ((-.45, .34), (-.60, .22)):
        fox.tube("row", [(-.34, -.12, z), (-.34 + 2 * w, -.12, z)], .03, "p_white")
    for i, r in enumerate((.13, .10)):   # hearts floating off the screen
        x, z = .62 + .16 * i, .55 + .36 * i
        blob(fox, "heart", lambda p, x=x, z=z, r=r: np.minimum(np.minimum(sdf.cone(p, (x - r * .5, -.2, z + r * .3), (x, -.2, z - r), r * .62, r * .12),
             sdf.cone(p, (x + r * .5, -.2, z + r * .3), (x, -.2, z - r), r * .62, r * .12)), 9), 1.2, "p_red", .02)


def question(fox):
    q = spline([rnd(-.48, .42), rnd(-.36, .78), rnd(.02, .95), rnd(.42, .74), rnd(.46, .36), rnd(.18, .06), rnd(.02, -.16), rnd(.0, -.42)], 40)
    fox.tube("hook", q, .17, "p_yellow", res=8)
    fox.mesh("dot", *cap(V(0, 0, -.86), .20, (0, -1, 0), math.pi * .98, 32, 24), "p_yellow")


def cart(fox):
    for z, x0, x1 in ((.42, -.62, .92), (.12, -.55, .84), (-.18, -.48, .76)):
        fox.tube("rail", [(x0, -.35, z), (x1, -.35, z), (x1, .35, z), (x0, .35, z)], .05, "p_red", closed=True)
    for x0, x1 in ((-.62, -.48), (-.24, -.18), (.14, .13), (.52, .44), (.92, .76)):
        fox.tube("rib", [(x0, -.35, .42), (x1, -.35, -.18)], .04, "p_red")
    fox.tube("handle", spline([(-1.02, -.35, .72), (-.78, -.35, .70), (-.62, -.35, .42), (-.48, -.35, -.18), (-.38, -.35, -.52), (.70, -.35, -.52)], 40), .055, "p_grey")
    for x in (-.26, .58):
        disc(fox, (x, -.35, -.76), .17, .06, "p_dark")
    for c, m in (((-.12, 0, .52), "p_blue"), ((.38, .05, .60), "p_yellow")):
        box(fox, c, (.24, .22, .36), m, .05)


def clock(fox):
    disc(fox, (0, 0, 0), .98, .14, "p_blue")
    disc(fox, (0, -.12, 0), .82, .05, "p_white")
    for i in range(12):
        a = math.pi * i / 6
        k = .60 if i % 3 == 0 else .67
        fox.tube("mark", [(k * math.sin(a), -.19, k * math.cos(a)), (.73 * math.sin(a), -.19, .73 * math.cos(a))], .035 if i % 3 == 0 else .02, "p_dark")
    fox.tube("hour", [(0, -.21, 0), (-.27, -.21, .27)], .055, "p_dark")
    fox.tube("minute", [(0, -.23, 0), (.40, -.23, .38)], .04, "p_red")
    disc(fox, (0, -.24, 0), .08, .04, "p_dark")


def customer(fox):
    for x, z, k, m in ((-.52, -.08, .78, "p_green"), (.52, -.08, .78, "p_blue"), (0, 0, 1.0, "p_red")):
        y = -.3 if k == 1 else .2
        fox.mesh("face", *cap(V(x, y, z + .45 * k), .36 * k, (0, -1, 0), math.pi * .98, 36, 26), "p_skin")
        blob(fox, "body", lambda p, x=x, z=z, k=k, y=y: np.maximum(sdf.ellipsoid(p, (x, y, z - .62 * k), (.55 * k, .34 * k, .60 * k)), -.85 - p[..., 2]), 1.35, m, .035)


def trophy(fox):
    def cup(p):
        r = np.hypot(p[..., 0], p[..., 1])
        t = np.clip((p[..., 2] + .15) / 1.05, 0, 1)
        d = np.maximum(np.maximum(r - (.18 + .46 * np.sqrt(t)), -.2 - p[..., 2]), p[..., 2] - .9) * .7
        return np.maximum(d, -(np.hypot(p[..., 0], p[..., 1]) - .52 + 2.2 * np.maximum(.8 - p[..., 2], 0)) * .6)
    blob(fox, "cup", cup, 1.0, "gold", .025)
    for s in (1, -1):
        fox.tube("ear", spline([(s * .56, 0, .70), (s * .92, 0, .72), (s * .92, 0, .30), (s * .46, 0, .10)], 30), .06, "gold")
    fox.tube("stem", [(0, 0, -.1), (0, 0, -.62)], .10, "gold", taper=[1.6, 1.0])
    disc(fox, (0, 0, -.60), .32, .06, "gold", axis=2)
    box(fox, (0, 0, -.82), (.48, .34, .16), "p_dark", .05)


ALL = {f.__name__: f for f in (lightbulb, chart_up, checklist, coins, phone, question, cart, clock, customer, trophy)}
