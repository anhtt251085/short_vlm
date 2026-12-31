"""The worldwide cast, sculpted by script: Pip the penguin, Otto the octopus, Miso the cat.

  python trio.py --who pip --look A --out out                 one design on a studio background
  python trio.py --who otto --look A --wear boss --out out    Otto in a disguise (boss, courier, banker)
  python trio.py --who team --out out                         all three together, first looks

One unit is about the height of a character. Everything faces -Y. Bodies are signed distance shapes (see sdf.py),
coloured by a function of position, so a new look is a new row in LOOKS.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import sdf  # noqa: E402
from fox_model import frames, grow, lin, material, sample_surface, smoothstep, spline  # noqa: E402
from kit import ball, box, cyl, lathe, light, paint, tube  # noqa: E402

RNG = np.random.default_rng(4)

LOOKS = {
    "pip": {
        "A": dict(back="#1B2A4A", face="#FFF8EE", blush="#FFB59A", beak="#FF9A2E", iris="#3B2314", bag="#FFC533", tuft=3, tall=0.0, eye=.098),
        "B": dict(back="#22242E", face="#FFFDF6", blush="#FFC247", beak="#F07A3A", iris="#2A1C14", bag="#E8483F", tuft=0, tall=.16, eye=.082),
        "C": dict(back="#7F92A8", face="#FFFFFF", blush="#FFA9A9", beak="#4A4650", iris="#27405E", bag="#FF7A3D", tuft=5, tall=-.05, eye=.106),
    },
    "otto": {
        "A": dict(skin="#E8443A", low="#FF9C79", spot="#B4212F", cup="#FFD3BC", iris="#FFC94A", lid=8, bulb=1.0),
        "B": dict(skin="#7A3FC4", low="#C58BF2", spot="#4F2496", cup="#F3D3FF", iris="#FFD65C", lid=4, bulb=1.16),
        "C": dict(skin="#128C8C", low="#7ED9C4", spot="#0A5F6E", cup="#E4FFF2", iris="#FF8F3F", lid=14, bulb=.90),
    },
    "miso": {
        "A": dict(fur="#F3DFC3", dark="#5B3A2C", pale="#FFF6E8", nose="#8C5A4C", iris="#39B7C4", mark="points", collar="#D8433B", ear=1.0),
        "B": dict(fur="#7C8797", dark="#56606F", pale="#F4F2EE", nose="#E08E8E", iris="#F2B53A", mark="bib", collar="#F2C230", ear=.80),
        "C": dict(fur="#F6EFE6", dark="#2E2A2E", pale="#FFFDF9", nose="#F09A94", iris="#8CC152", mark="patches", collar="#2F9C95", ear=1.0),
    },
}
BACKDROP = {"pip": "#4F9FC4", "otto": "#183B56", "miso": "#D9857B", "team": "#3E7C8C"}


# ------------------------------------------------------------------ parts every character uses

def coloured(name, v, f, col, normals=None, parent=None, **mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(f, int).tolist())
    me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.c_[np.clip(col, 0, 1), np.ones(len(v))].astype(np.float32).ravel())
    if normals is not None:
        me.normals_split_custom_set_from_vertices(np.asarray(normals, float).tolist())
    o = bpy.data.objects.new(name, me)
    m = material(name, attr="Col", **mat)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Subsurface Scale"].default_value = .06
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def sculpt(name, fn, lo, hi, step, colour, parent=None, **mat):
    v, f = sdf.mesh(lambda p: fn(p.reshape(-1, 3)).reshape(p.shape[:-1]), lo, hi, step)      # shapes here take a list of points
    o = coloured(name, v, f, colour(v), sdf.normals(fn, v, .004), parent, **mat)
    return o, v, f


def fuzz(name, fn, v, f, colour, n, length, parent, comb=(0, .15, -1), keep=None, lift=.5, radius=.0011):
    """Short soft strands over a sculpted shape. `length` is a number or a function of position."""
    p = sample_surface(v, f, n).astype(np.float32)
    if keep is not None:
        p = p[keep(p)]
    nr = sdf.normals(fn, p, .004)
    L = (length(p) if callable(length) else np.full(len(p), length)) * RNG.uniform(.7, 1.15, len(p))
    c = np.array(comb(p) if callable(comb) else np.broadcast_to(comb, p.shape), float)
    pts = grow(p, nr, c, L, lift, k=4)
    n, k = pts.shape[:2]
    h = bpy.data.hair_curves.new(name)
    h.add_curves([k] * n)
    h.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel())
    a = h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")
    a.data.foreach_set("value", np.broadcast_to(radius * np.linspace(1, .15, k), (n, k)).astype(np.float32).ravel())
    col = np.clip(colour(p + RNG.normal(0, .003, p.shape).astype(np.float32)) * RNG.uniform(.90, 1.10, (n, 1)), 0, 1)
    h.attributes.new("Col", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.c_[col, np.ones(n)].astype(np.float32).ravel())
    h.materials.append(material(name, attr="Col", rough=.7, sheen=.15))
    o = bpy.data.objects.new(name, h)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[:, None]


def empty(name, at=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.parent = at, parent
    return o


def eye(at, r, iris, parent, gaze=(0, 0), pupil="round", size=.62, upper=30, lower=38, roll=0, lid="#000000", stretch=1.0, turn=0):
    """One eye that can look and blink. `upper` and `lower` are how far the lids are from the middle, in degrees.
    `roll` tips the upper lid: plus is worried, minus is stern. `turn` faces the whole eye outward."""
    side = 1 if at[0] > 0 else -1
    root = empty("eye", at, parent)
    root.scale = (1, 1, stretch)
    root.rotation_euler = (0, 0, math.radians(turn * side))
    nu, nv = 220, 150
    a, t = np.meshgrid(np.linspace(0, 2 * math.pi, nu, endpoint=False), np.linspace(1e-3, math.pi - 1e-3, nv))
    x, z, y = np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), -np.cos(t)                  # the pole looks at us
    v = np.stack([x, y, z], -1).reshape(-1, 3)
    f = [(i * nu + j, (i + 1) * nu + j, (i + 1) * nu + (j + 1) % nu, i * nu + (j + 1) % nu) for i in range(nv - 1) for j in range(nu)]
    t, a = t.ravel(), a.ravel()
    ux, uz = t * np.cos(a), t * np.sin(a)
    I = lin(iris)
    k = t / size
    c = np.tile(lin("#FBF7F2"), (len(v), 1)) * (1 - .25 * smoothstep(.9, 1.6, t))[:, None]
    rays = 1 + .10 * np.sin(a * 23) * np.sin(a * 9 + 1)
    tint = I * (.42 + .95 * np.clip(.5 - .75 * uz / size, 0, 1) * k)[:, None] * rays[:, None]
    tint = mix(tint, I * .16, smoothstep(.80, .97, k))
    c = mix(c, tint, 1 - smoothstep(.985, 1.03, k))
    px, pz = {"round": (.56, .56), "slot": (.72, .27), "slit": (.25, .66)}[pupil]
    q = np.abs(ux / (px * size)) ** 2.6 + np.abs(uz / (pz * size)) ** 2.6
    c = mix(c, lin("#080506"), 1 - smoothstep(.88, 1.08, q))
    b = coloured("eyeball", v * r, f, c, v, root, rough=.08, coat=1.0)
    look = (Matrix.Rotation(math.radians(gaze[0] - turn * side), 4, "Z") @ Matrix.Rotation(math.radians(-gaze[1]), 4, "X"))
    b.matrix_local = look
    for d, s in (((-.36, .40), .150), ((.30, -.30), .065)):
        g = ball((0, 0, 0), (r * s, r * .03, r * s), "#FFFFFF", "glow")
        g.parent = b
        n = Vector((d[0], -math.sqrt(1 - d[0] ** 2 - d[1] ** 2), d[1]))
        g.location = n * r * 1.004
        g.rotation_euler = n.to_track_quat("-Y", "Z").to_euler()
    for up, ang in ((1, upper), (-1, lower)):
        R, th = r * 1.075, np.linspace(.02, math.pi / 2, 26)
        prof = [(R * math.sin(q), R * math.cos(q)) for q in th] + [(r * 1.055, -r * .035), (r * 1.02, -r * .02)] + [(r * 1.012 * math.sin(q), r * 1.012 * math.cos(q)) for q in th[::-1]]
        o = lathe((0, 0, 0), prof, "#FFFFFF", n=72)
        o.data.materials[0] = lid
        o.parent = root
        o.matrix_local = Matrix.Rotation(math.radians(roll * side if up > 0 else 0), 4, "Y") @ Matrix.Rotation(math.radians(-up * ang + (180 if up < 0 else 0)), 4, "X")
    return root


def on_front(fn, x, z):
    return sdf.front(fn, x, z)


def ring_path(fn, tilt, z, n=90, off=.012):
    """A line round the body on a tilted plane, for straps and collars: tilt is (side, front) slope."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    d = np.c_[np.cos(a), np.sin(a), tilt[0] * np.cos(a) + tilt[1] * np.sin(a)]
    lo, hi = np.zeros(n), np.full(n, .8)
    for _ in range(26):
        m = (lo + hi) / 2
        inside = fn((d * m[:, None] + (0, 0, z)).astype(np.float32)) < off
        lo, hi = np.where(inside, m, lo), np.where(inside, hi, m)
    return d * lo[:, None] + (0, 0, z)


def put(o, parent):
    o.parent = parent
    return o


# ------------------------------------------------------------------ Pip, the penguin

def pip(look, gaze=(0, 4), worry=8):
    L = LOOKS["pip"][look]
    root = empty("pip")
    up = L["tall"]
    H = np.array((0, -.01, .87 + up))                                      # middle of the head
    rh = np.array((.300, .270, .262)) * (1 - .35 * max(up, 0))

    def body(p):
        d = sdf.union(sdf.ellipsoid(p, (0, .01, .39 + up * .45), (.325 - .2 * max(up, 0), .285, .37 + up * .5)), sdf.ellipsoid(p, H, rh), .15)
        d = sdf.union(d, sdf.cone(p, (0, .22, .16), (0, .37, .10), .08, .025), .08)
        for i in range(L["tuft"]):
            s = i - (L["tuft"] - 1) / 2
            a, b, c = (H + (s * .012, .0, rh[2] - .03), H + (s * .030 + .012, .010, rh[2] + .065 - .012 * abs(s)), H + (s * .070 + .045, -.030, rh[2] + .125 - .030 * abs(s)))
            d = sdf.union(d, np.minimum(sdf.cone(p, a, b, .020, .016), sdf.cone(p, b, c, .016, .003)), .012)
        return d

    ex, ez, R = .118 - .1 * max(up, 0), H[2] + .015, L["eye"]
    back, face, blush = lin(L["back"]), lin(L["face"]), lin(L["blush"])

    def paintwork(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        e = np.hypot((x - ex * .92) / 1.0, (z - ez + .012) / 1.08) - (.148 - .12 * max(up, 0))      # a heart round the eyes
        b = np.hypot(x / .245, (z - .36 - up * .45) / (.36 + up * .5)) * .25 - .25
        n = np.maximum(x - .10, np.abs(z - (ez + .42 + up * .45) / 2) - .22)
        m = sdf.union(sdf.union(e, b, .05), n, .06)
        m = np.where(y < .10, m, .1)
        c = mix(face, back * (1 + .25 * smoothstep(.2, 1.1, z))[:, None], smoothstep(-.006, .006, m))
        k = (1 - smoothstep(.030, .066, np.hypot(x - ex - .068, (z - ez + .125) * 1.25))) * (y < 0)
        if look == "B":                                                    # gold patches at the sides of the neck
            k = (1 - smoothstep(-.012, .012, np.hypot((x - .185) / .8, (z - ez + .11) / 1.5) - .055)) * (y < .1)
        return mix(c, blush, k * (.95 if look == "B" else .62))

    _, v, f = sculpt("pip_body", body, (-.42, -.38, -.02), (.42, .46, 1.32 + up), .0085, paintwork, root, rough=.7, sheen=.2, soft=.12)
    ey = on_front(body, ex, ez) + R * .60
    away = lambda p: (np.linalg.norm((np.c_[np.abs(p[:, 0]), p[:, 1:]] - (ex, ey, ez)), axis=1) > R * 1.09)  # noqa: E731
    fuzz("pip_down", body, v, f, paintwork, 230000, lambda p: .020 + .010 * smoothstep(.0, .3, p[:, 1]), root, keep=away)
    skin = material("pip_lid", face * .93, .7, sheen=.2, soft=.1)
    for s in (-1, 1):
        eye((s * ex, ey, ez), R, L["iris"], root, gaze, "round", .80, 52, 58, worry, skin, 1.10, 10)
        q = [(s * (ex + dx), 0, ez + R * 1.32 + dz) for dx, dz in ((-.045, .012 + worry * .0012), (0, .022), (.045, .006 - worry * .0008))]
        q = [(x, on_front(body, x, z) - .006, z) for x, _, z in q]
        put(tube(q, .0105, L["back"], taper=(.5, 1, 1, .5)), root)
    bz = ez - .085
    by = on_front(body, 0, bz)
    beak = lin(L["beak"])

    def bill(p):
        q = p - np.array((0, by, bz), np.float32)
        top = sdf.ellipsoid(q, (0, -.012, .010 - 0), (.066, .092, .034))
        low = sdf.ellipsoid(q, (0, -.004, -.030), (.052, .070, .022))
        gap = np.abs(q[:, 2] + .014 - 1.8 * q[:, 0] ** 2) - .0045
        return sdf.cut(sdf.union(top, low, .006), np.maximum(gap, q[:, 1] + .02), .004)

    def bill_colour(p):
        q = p - np.array((0, by, bz), np.float32)
        deep = (np.abs(q[:, 2] + .014 - 1.8 * q[:, 0] ** 2) < .0062) & (q[:, 1] < -.0)
        return np.where(deep[:, None], lin("#7A2A1A"), beak * (1 + 3.0 * np.clip(q[:, 2:3], -.05, .05)))

    sculpt("pip_beak", bill, (-.09, by - .13, bz - .08), (.09, by + .09, bz + .07), .0032, bill_colour, root, rough=.38, coat=.35, soft=.15)
    wing_col = lambda p: mix(back * .95, mix(back, face, np.full(len(p), .18)), smoothstep(.0, .5, -p[:, 2]))  # noqa: E731

    def wing(p):
        q = p * np.array((2.6, 1, 1), np.float32)
        d = sdf.union(sdf.cone(q, (0, 0, 0), (.0, -.01, -.16), .075, .088), sdf.cone(q, (0, -.01, -.16), (.06, -.05, -.33 - up * .3), .088, .030), .05)
        return d * .5

    for s, rot in ((-1, (0, 34, -14)), (1, (0, -46, 14))):
        w, vv, ff = sculpt("pip_wing", wing, (-.09, -.16, -.42 - up * .3), (.09, .13, .10), .006, wing_col, root, rough=.7, sheen=.2)
        h = fuzz("pip_wing_down", wing, vv, ff, wing_col, 26000, .013, root)
        for o in (w, h):
            o.location, o.rotation_euler = (s * (.262 - .12 * max(up, 0)), -.015, .625 + up * .62), [math.radians(a) for a in rot]

    def foot(p):
        d = sdf.ellipsoid(p, (0, .02, .030), (.062, .085, .034))
        for a in (-.42, 0, .42):
            d = sdf.union(d, sdf.cone(p, (a * .10, -.03, .026), (a * .24, -.145 + abs(a) * .05, .022), .027, .026), .022)
        return np.maximum(d, -p[:, 2] + .001)

    for s in (-1, 1):
        o, *_ = sculpt("pip_foot", foot, (-.15, -.19, -.01), (.15, .13, .08), .005, lambda p: beak * (.92 + 2.4 * p[:, 2:3]), root, rough=.5, coat=.15, soft=.15)
        o.location, o.rotation_euler = (s * .135, -.13, 0), (0, 0, math.radians(s * 16))

    strap = ring_path(body, (-.95, .05), .50 + up * .5, off=.020)
    put(tube(strap, .0125, L["bag"], "fabric", closed=True), root)
    i = int(np.argmin(np.abs(strap[:, 0] - .235) + (strap[:, 1] > 0) * 9))
    c = strap[i] + (.0, -.050, -.035)
    a = math.atan2(c[0], -c[1])
    bag = empty("bag", c, root)
    bag.rotation_euler = (math.radians(-6), 0, a * .8)
    for o in (box((0, 0, 0), (.165, .070, .125), L["bag"], "fabric", r=.030), box((0, -.012, .030), (.172, .066, .070), L["bag"], "fabric", r=.026),
              cyl((0, -.050, .002), .021, .012, "#FFF1C4", "metal", (90, 0, 0))):
        put(o, bag)
    return root, 1.18 + up


# ------------------------------------------------------------------ Otto, the octopus

def arm_path(i, n=60, wave=None):
    """Tentacle i of 8: where it runs, how thick it is, and which side has the cups."""
    a = math.radians(-90 + 22.5 + 45 * i)                                  # 0 and 7 are the two in front
    d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    k = 1 if i % 2 else -1
    if wave:
        p = spline([np.array(q, float) for q in wave], n)
        return p, None
    far = .47 + .05 * math.sin(i * 2.3)
    keys = [d * .10 + (0, 0, .46), d * .21 + (0, 0, .27), d * .33 + (0, 0, .105), d * far + s * k * .03 + (0, 0, .058)]
    c = d * (far + .03) + s * k * .06 + (0, 0, .150)
    for j, q in enumerate(np.linspace(-.35, 4.6, 8)):                      # the tip winds up on itself
        r = .098 - .0098 * j
        keys.append(c + d * math.sin(q) * r + (0, 0, -math.cos(q) * r) + s * k * .010 * j)
    return spline(keys, n), d


WAVES = {1: [(.12, -.05, .44), (.30, -.14, .36), (.47, -.20, .42), (.55, -.23, .60), (.50, -.25, .76), (.41, -.26, .80), (.36, -.265, .73), (.40, -.27, .675), (.445, -.275, .70)],
         6: [(-.12, -.05, .44), (-.29, -.16, .32), (-.44, -.24, .30), (-.52, -.29, .42), (-.46, -.32, .53), (-.38, -.33, .51), (-.375, -.335, .44), (-.42, -.34, .43)]}


def otto(look, gaze=(10, 3), wear=None, smirk=1.0):
    L = LOOKS["otto"][look]
    root = empty("otto")
    B = L["bulb"]
    ex, ey0, ez, R = .150, -.16, .700, .098
    arms = [arm_path(i, wave=WAVES.get(i)) for i in range(8)]
    rad = lambda k: .088 * (1 - k) ** .85 + .013  # noqa: E731
    mz = .560

    def head(p):
        q = p.copy()
        q[:, 1] -= .32 * np.clip(q[:, 2] - .75, 0, 1) ** 1.2                # the bulb leans back
        d = sdf.union(sdf.ellipsoid(q, (0, .0, .90 + .06 * (B - 1)), (.285 * min(B, 1.05), .275, .30 * B)), sdf.ellipsoid(p, (0, -.03, .600), (.222, .195, .165)), .13)
        d = sdf.union(d, sdf.ellipsoid(p, (0, 0, .44), (.165, .160, .12)), .09)
        for s in (-1, 1):
            d = sdf.union(d, sdf.ellipsoid(p, (s * ex, ey0 + .035, ez), (.112, .100, .118)), .05)
            d = sdf.union(d, sdf.ellipsoid(p, (s * .125, -.170, mz + .012), (.050, .040, .040)), .05)     # cheeks
        return d

    def lips(p):
        x = p[:, 0]
        zc = mz - .012 + smirk * (1.6 * x ** 2 + .16 * x)
        h = .0165 * np.sqrt(np.clip(1 - (x / .100) ** 2, 0, 1))
        return np.maximum(np.abs(p[:, 2] - zc) - h, np.abs(x) - .10) * .7

    def body(p):
        d = head(p)
        for path, _ in arms:
            q = path[::2]
            t = np.linspace(0, 1, len(q))
            lo, hi = q.min(0) - .16, q.max(0) + .16
            near = np.all((p > lo) & (p < hi), 1)
            if near.any():
                e = np.full(len(p), 9., np.float32)
                g = np.full(near.sum(), 9., np.float32)
                for a, b, ta, tb in zip(q, q[1:], t, t[1:]):
                    g = np.minimum(g, sdf.cone(p[near], a, b, rad(ta), rad(tb)))
                e[near] = g
                d = np.where(near, sdf.union(d, np.minimum(e, 1), .055), d)
        return sdf.cut(d, np.maximum(lips(p), p[:, 1] + .10), .008)

    skin, low, spot = lin(L["skin"]), lin(L["low"]), lin(L["spot"])
    spots = [(RNG.uniform(-.27, .27), RNG.uniform(-.2, .3), RNG.uniform(.84, 1.2), RNG.uniform(.016, .042)) for _ in range(26)]
    trunk = np.concatenate([p for p, _ in arms])

    def paintwork(p):
        x, y, z = p.T
        c = mix(low, skin, smoothstep(.44, .74, z))
        i = np.concatenate([np.argmin(((q[:, None] - trunk[None]) ** 2).sum(-1), 1) for q in np.array_split(p, max(1, len(p) // 4000))])
        t = (i % 60) / 59
        limb = smoothstep(.50, .38, z) + (np.hypot(x, y) > .26) * (z < .84) * (t > .15)
        c = mix(c, mix(skin, skin * 1.12, smoothstep(.2, 1, t)), np.clip(limb, 0, 1))
        for a, b, k, r in spots:
            g = np.sqrt((x - a) ** 2 + ((y - on[(a, k)]) * .7) ** 2 + (z - k) ** 2)
            c = mix(c, spot, (1 - smoothstep(r * .8, r * 1.1, g)) * .60)
        inside = (np.maximum(lips(p), p[:, 1] + .10) < .0035) & (z < .7)
        return np.where(inside[:, None], lin("#3A0A12"), c)

    on = {(a, k): on_front(head, a, k) for a, b, k, r in spots}
    sculpt("otto_body", body, (-.78, -.78, -.02), (.78, .78, 1.40), .0105, paintwork, root, rough=.42, coat=.28, soft=.18, fabric=.16)
    cupm = material("otto_cup", lin(L["cup"]), .45, coat=.3, soft=.15)
    cup = lathe((0, 0, 0), [(.55, -.25), (.95, .05), (1.0, .28), (.86, .42), (.62, .36), (.40, .12), (.02, .05)], "#FFFFFF", n=24)
    cup.data.materials[0] = cupm
    for (path, d), i in zip(arms, range(8)):
        t, a, b = frames(path)
        mid = path[-28:].mean(0)
        for j in range(16, 58, 2):
            if d is not None:                                              # cups are under the arm, so outside the curl
                n = np.cross(t[j], np.cross(t[j], np.array((0, 0, 1.)))) if j < 26 else path[j] - mid
                w = np.cross(t[j], d if abs(t[j] @ d) < .9 else (0, 0, 1.))
                n = np.cross(w, t[j]); n = n if n @ (path[j] - mid if j > 30 else (0, 0, -1.)) > 0 else -n
            else:                                                          # raised arms show them to us
                n = np.array((0, -1., 0)) - t[j] * -t[j][1]
            n = n - t[j] * (n @ t[j]); n /= np.linalg.norm(n) + 1e-9
            side = np.cross(t[j], n)
            r = rad(j / 59)
            q = n * math.cos(.42) + side * math.sin(.42) * (1 if j % 4 else -1)
            o = bpy.data.objects.new("cup", cup.data)
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location = root, path[j] + q * r * .97
            o.rotation_euler, o.scale = Vector(q).to_track_quat("Z", "Y").to_euler(), (r * .34,) * 3
            if o.location.z < .012:
                bpy.data.objects.remove(o)
    bpy.data.objects.remove(cup)
    lid = material("otto_lid", skin * .86, .42, coat=.28, soft=.15)
    for s in (-1, 1):
        eye((s * ex, ey0 - .012, ez + .004), R, L["iris"], root, gaze, "slot", .74, L["lid"] + (16 if s > 0 else 0), 40, -13 if s < 0 else -5, lid, 1.06, 16)
    if wear:
        disguise(root, wear, head, body)
    return root, 1.30 * (B if B > 1 else 1)


def disguise(root, wear, head, body):
    """What Otto wears to pass for someone else."""
    if wear == "boss":
        for s in (-1, 1):                                                  # a moustache stuck on slightly crooked
            q = [(0, .606), (s * .045, .614), (s * .095, .600), (s * .135, .622)]
            put(tube([(x, on_front(head, x, z) - .012, z + x * .10) for x, z in q], .021, "#2B1B16", "fabric", taper=(.8, 1.1, .8, .15)), root)
        put(tube(ring_path(head, (0, .16), .515, off=.010), .026, "#FFFFFF", "fabric", closed=True), root)
        y = ring_path(head, (0, .16), .515)[67][1] - .022
        put(box((0, y, .478), (.066, .044, .050), "#2456C9", "fabric", r=.016), root)
        z = np.linspace(.455, .225, 9)                                     # the tie lies on the body
        t = np.array([on_front(body, 0, q) - .012 for q in z])
        for a, b, c, e, w in zip(z, z[1:], t, t[1:], np.linspace(.052, .098, 8)):
            put(box((0, (c + e) / 2, (a + b) / 2), (w, .016, math.hypot(a - b, c - e) + .012), "#2456C9" if int(a * 40) % 2 else "#3F73EA", "fabric", r=.006, rot=(-math.degrees(math.atan2(c - e, a - b)), 0, 0)), root)
        for s in (-1, 1):
            put(tube([(s * .150 + .100 * math.cos(a), -.268, .705 + .104 * math.sin(a)) for a in np.linspace(0, 6.28, 40, endpoint=False)], .0085, "#1B1B22", "shiny", closed=True), root)
        put(tube([(-.05, -.272, .712), (0, -.278, .722), (.05, -.272, .712)], .008, "#1B1B22", "shiny"), root)
    if wear == "courier":
        cap = empty("cap", (0, .062, 1.005), root)
        cap.rotation_euler = (math.radians(-13), math.radians(-7), 0)
        put(lathe((0, 0, 0), [(.262, -.02), (.268, .03), (.250, .10), (.19, .165), (.10, .195), (.01, .20)], "#8A5A2B", "fabric", n=60), cap)
        v = [(.02 + .245 * math.cos(a), -.05 + (.30 if math.sin(a) < 0 else .05) * math.sin(a)) for a in np.linspace(0, 6.28, 50, endpoint=False)]
        peak = box((0, -.265, -.012), (.36, .22, .022), "#6E4520", "fabric", r=.010, rot=(9, 0, 0))
        del v
        put(peak, cap); put(ball((0, 0, .20), .018, "#6E4520"), cap)
        put(box((0, -.262, .062), (.12, .014, .072), "#FFC533", "matt", r=.006, rot=(-9, 0, 0)), cap)
        b = empty("parcel", (.02, -.40, .235), root)
        put(box((0, 0, 0), (.30, .20, .22), "#C9945A", "matt", r=.012), b); put(box((0, 0, .001), (.055, .204, .224), "#EBD3A8", "matt", r=.004), b)
        put(box((.09, -.102, .03), (.09, .004, .06), "#FFFFFF", "matt", r=.002), b)
    if wear == "banker":
        for q in ring_path(head, (0, .16), .515, n=44, off=.012):           # pearls
            put(ball(q, .023, "#F6E9D0", "shiny"), root)
        for k in range(150):                                               # a blonde wig, not quite straight
            a = RNG.uniform(-math.pi, math.pi)
            if abs(a + math.pi / 2) < .62:
                a += math.pi * .7
            rr, zt = RNG.uniform(.0, .10), 1.255
            c, s = math.cos(a), math.sin(a)
            p = [(rr * c + .02, .20 + rr * s, zt), (.20 * c, .17 + .20 * s, 1.205), (.285 * c, .14 + .275 * s, 1.09), (.325 * c, .10 + .315 * s, .98), (.315 * c, .07 + .30 * s, .80), (.29 * c + .05 * c, .06 + .30 * s, .62 + RNG.uniform(-.03, .03)), (.37 * c, .06 + .33 * s, .60)]
            put(tube(p, .021, "#F1C65B", "shiny", taper=(.6, 1, 1, .9, .7, .1)), root)
        y = on_front(head, 0, .56)
        put(tube([(x, on_front(head, x, .531 + 1.4 * x * x + .16 * x) - .004, .531 + 1.4 * x * x + .16 * x) for x in np.linspace(-.07, .07, 9)], .010, "#C2183A", "shiny", taper=(.3, 1, .3)), root)
        del y
        for s in (-1, 1):
            put(tube([(s * .150 + .100 * math.cos(a), -.268, .705 + .078 * math.sin(a) + .02 * math.cos(a) * s) for a in np.linspace(0, 6.28, 40, endpoint=False)], .008, "#D43A5E", "shiny", closed=True), root)
        put(tube([(-.05, -.272, .715), (0, -.278, .724), (.05, -.272, .715)], .007, "#D43A5E", "shiny"), root)


# ------------------------------------------------------------------ Miso, the cat

def miso(look, gaze=(0, 0), upper=17):
    L = LOOKS["miso"][look]
    root = empty("miso")
    E = L["ear"]
    ex, ez, R = .128, .862, .088
    tail = spline([(.10, .24, .10), (.26, .22, .07), (.37, .06, .06), (.35, -.14, .058), (.24, -.275, .055), (.13, -.325, .055), (.07, -.335, .062)], 26)

    def ear(q):
        d = sdf.cone(q * np.array((1, 1.9, 1), np.float32), (.165, -.01, 1.00), (.165 + .075 * E, .02, 1.05 + .165 * E), .105, .018) * .62
        return sdf.cut(d, sdf.cone(q * np.array((1, 1.9, 1), np.float32), (.170, -.20, 1.00), (.165 + .068 * E, -.155, 1.03 + .145 * E), .082, .006) * .62, .015)

    def head(p):
        q = np.c_[np.abs(p[:, 0]), p[:, 1:]]
        d = sdf.ellipsoid(q, (0, -.05, .865), (.292, .245, .228))
        d = sdf.union(d, sdf.ellipsoid(q, (.145, -.115, .775), (.145, .125, .105)), .07)
        d = sdf.union(d, ear(q), .035)
        m = sdf.ellipsoid(q, (.046, -.285, .762), (.062, .052, .046))
        m = sdf.union(m, sdf.ellipsoid(q, (0, -.262, .725), (.045, .045, .032)), .012)
        return sdf.union(d, m, .025)

    def body(p):
        q = np.c_[np.abs(p[:, 0]), p[:, 1:]]
        d = sdf.union(sdf.ellipsoid(q, (0, .085, .29), (.215, .235, .29)), sdf.ellipsoid(q, (0, -.045, .47), (.165, .155, .20)), .10)
        d = sdf.union(d, sdf.ellipsoid(q, (.180, .03, .165), (.115, .195, .165)), .05)
        d = sdf.union(d, sdf.cone(q, (.090, -.115, .42), (.082, -.190, .07), .070, .056), .035)
        d = sdf.union(d, sdf.ellipsoid(q, (.082, -.222, .045), (.064, .084, .048)), .02)
        d = sdf.union(d, sdf.ellipsoid(q, (.205, -.165, .040), (.060, .095, .042)), .02)
        for x in (.060, .104):                                             # toes
            d = sdf.cut(d, sdf.cone(q, (x, -.330, .030), (x, -.285, .060), .006, .004), .008)
        g = np.full(len(p), 9., np.float32)
        for i in range(len(tail) - 1):
            g = np.minimum(g, sdf.cone(p, tail[i], tail[i + 1], .052, .052))
        d = np.minimum(d, sdf.union(d, g, .012))
        return np.maximum(sdf.union(d, head(p), .035), -p[:, 2] + .002)

    fur, dark, pale = lin(L["fur"]), lin(L["dark"]), lin(L["pale"])
    tl = np.linspace(0, 1, len(tail))

    def paintwork(p):
        x, y, z = p.T
        ax = np.abs(x)
        c = np.tile(fur, (len(p), 1))
        i = np.argmin(((p[:, None] - tail[None]) ** 2).sum(-1), 1)
        on_tail = (np.linalg.norm(p - tail[i], axis=1) < .066) & (z < .13) & (np.hypot(x, y) > .24) | (np.linalg.norm(p - tail[i], axis=1) < .062) & (tl[i] > .62)
        muzzle = 1 - smoothstep(-.02, .02, np.hypot(ax / 1.25, (z - .755) / 1.0) - .085)
        front = y < -.05
        inner = (ax > .10) & (z > 1.035) & (sdf.normals(ear, np.c_[ax, y, z].astype(np.float32), .006)[:, 1] < -.55) & (y < -.01)
        if L["mark"] == "points":
            m = 1 - smoothstep(-.035, .05, np.hypot(ax / 1.05, (z - .80) / 1.12) - .115)
            c = mix(c, dark, np.clip(m * front, 0, 1) * .80)
            c = mix(c, mix(fur, dark, np.full(len(p), .32)), np.clip(muzzle, 0, 1) * front * (z < .80))
            c = mix(c, dark, smoothstep(1.02, 1.09, z) * smoothstep(.022, .004, ear(np.c_[ax, y, z].astype(np.float32))))
            c = mix(c, dark, smoothstep(.19, .06, z) * (y < -.06) * .92)
            c = mix(c, dark, on_tail * smoothstep(.15, .5, tl[i]))
            c = mix(c, pale, (1 - smoothstep(-.02, .03, np.hypot(x / .9, (z - .47) / 1.4) - .11)) * front * .8)
        if L["mark"] == "bib":
            c = mix(c, dark, .55 * smoothstep(.35, .9, np.sin(z * 46 + ax * 9)) * (y > -.02) * (z < .72))
            c = mix(c, pale, np.clip(muzzle, 0, 1) * front)
            c = mix(c, pale, (1 - smoothstep(-.02, .02, np.hypot(x / .85, (z - .47) / 1.35) - .125)) * front)
            c = mix(c, pale, smoothstep(.10, .075, z) * (y < -.12))
            c = mix(c, pale, on_tail * smoothstep(.80, .84, tl[i]))
        if L["mark"] == "patches":
            e1 = np.hypot((x - .15) / 1.05, (z - .93) / 1.3) - .135 + .02 * np.sin(z * 30)
            c = mix(c, dark, (1 - smoothstep(-.008, .008, e1)) * (z > .74))
            e2 = np.hypot((x + .20) / 1.0, (z - 1.05) / 1.1) - .125 + .015 * np.sin(x * 40)
            c = mix(c, lin("#E48A3C"), 1 - smoothstep(-.008, .008, e2))
            e3 = np.sqrt((x + .20) ** 2 + (y - .06) ** 2 + ((z - .25) / 1.2) ** 2) - .16 + .02 * np.sin(z * 34)
            c = mix(c, dark, 1 - smoothstep(-.008, .008, e3))
            e4 = np.sqrt((x - .21) ** 2 + (y - .03) ** 2 + ((z - .22) / 1.1) ** 2) - .14
            c = mix(c, lin("#E48A3C"), 1 - smoothstep(-.008, .008, e4))
            c = mix(c, dark, on_tail * (np.sin(tl[i] * 21) > 0))
        return mix(c, lin("#F0A59B") * (.45 if L["mark"] == "points" else .9), inner * .75)

    _, v, f = sculpt("miso_body", body, (-.44, -.42, -.01), (.46, .40, 1.32), .0088, paintwork, root, rough=.75, sheen=.2, soft=.08)
    ey = -.05 - .245 * math.sqrt(max(0, 1 - (ex / .292) ** 2)) + R * .66
    nose = np.array((0, on_front(head, 0, .800) - .004, .800))

    def keep(p):
        q = np.c_[np.abs(p[:, 0]), p[:, 1:]]
        return (np.linalg.norm(q - (ex, ey, ez), axis=1) > R * 1.09) & (np.linalg.norm((p - nose) / (1.3, 1, 1), axis=1) > .024)

    def length(p):
        ax = np.abs(p[:, 0])
        muzzle = (p[:, 1] < -.24) & (p[:, 2] > .69) & (p[:, 2] < .82) & (ax < .11)
        s = .030 + .026 * smoothstep(.19, .27, ax) * smoothstep(.90, .78, p[:, 2]) * (p[:, 2] > .64)
        s = s + .030 * smoothstep(.66, .52, p[:, 2]) * smoothstep(.36, .46, p[:, 2]) * (p[:, 1] < -.08) * (ax < .16)
        s = np.where(p[:, 2] < .11, .015, s)
        return np.where(muzzle, .011, np.where((p[:, 2] > 1.05), .016, s))

    def comb(p):
        c = np.tile((0, .25, -1.), (len(p), 1))
        h = p - nose
        h = h / np.linalg.norm(h, axis=1, keepdims=True)
        return np.where((p[:, 2] > .66)[:, None], h + (0, .3, -.15), c)

    fuzz("miso_fur", body, v, f, paintwork, 330000, length, root, comb, keep, .42, .0012)
    base = dark if L["mark"] == "points" else fur
    for s in (-1, 1):
        tone = base
        if L["mark"] == "patches" and s > 0:
            tone = dark
        eye((s * ex, ey, ez), R, L["iris"], root, gaze, "slit", .92, upper, 50, -3, material("miso_lid", tone * .85, .75, sheen=.2, soft=.08), 1.0, 14)
    put(ball(nose + (0, -.004, 0), (.024, .014, .016), L["nose"], "shiny"), root)
    line = "#3A2420"
    put(tube([(0, on_front(head, 0, z) - .002, z) for z in np.linspace(.788, .757, 4)], .0032, line), root)
    for s in (-1, 1):
        q = [(s * x, z) for x, z in ((0, .757), (.022, .745), (.048, .744), (.072, .755))]
        put(tube([(x, on_front(head, x, z) - .002, z) for x, z in q], .0036, line, taper=(1, 1, .4)), root)
        for z, dz in ((.775, .020), (.760, -.010), (.745, -.042)):
            y = on_front(head, s * .085, z)
            put(tube([(s * .085, y, z), (s * .20, y - .035, z + dz * .7), (s * .34, y + .01, z + dz * 1.5)], .0021, "#FFFFFF" if L["mark"] != "patches" else "#CFC8C2", taper=(1, .7, .1)), root)
    ring = ring_path(body, (0, .22), .640, off=.022)
    put(tube(ring, .017, L["collar"], "leather", closed=True), root)
    q = ring[int(np.argmin(ring[:, 1]))]
    w = empty("watch", q + (0, -.026, -.088), root)
    w.rotation_euler = (math.radians(-8), 0, 0)
    for o in (cyl((0, 0, 0), .060, .026, "#E2A93B", "brass", (90, 0, 0)), cyl((0, -.012, 0), .049, .008, "#FFFBEF", "shiny", (90, 0, 0)), cyl((0, 0, .066), .011, .020, "#E2A93B", "brass"),
              box((0, -.0175, .014), (.005, .003, .032), "#1D1D22", r=0), box((.010, -.0175, .0), (.024, .003, .005), "#1D1D22", r=0),
              *(cyl((.039 * math.sin(a), -.0168, .039 * math.cos(a)), .0026, .002, "#1D1D22", rot=(90, 0, 0), bevel=0) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False))):
        put(o, w)
    return root, 1.24


# ------------------------------------------------------------------ the photo studio

def studio(colour, size, samples, top, aim=None, back=4.2, turn=0, side=0.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*lin(colour) * .5 + .3, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .35
    s = np.linspace(0, 1, 60)
    prof = np.array([(-4, 0), (1.2, 0), *[(1.2 + 1.2 * math.sin(a), 1.2 - 1.2 * math.cos(a)) for a in np.linspace(.05, math.pi / 2, 20)], (2.4, 7)])
    del s
    v = [(x, y, z) for x in (-9, 9) for y, z in prof]
    n = len(prof)
    me = bpy.data.meshes.new("sweep"); me.from_pydata(v, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    me.polygons.foreach_set("use_smooth", np.ones(n - 1, bool)); me.materials.append(paint(colour, "matt"))
    sc.collection.objects.link(bpy.data.objects.new("sweep", me))
    at = Vector((0, 0, top * .55)) if aim is None else Vector(aim)
    light((-1.7, -2.6, 2.6), 88, "#FFF0DC", 1.3, aim=at)                   # key, warm and soft
    light((2.4, -2.2, 1.3), 26, "#CFE0FF", 1.8, aim=at)                    # fill
    light((1.5, 1.5, 2.3), 120, "#FFE3C0", .8, aim=at)                     # rims
    light((-1.7, 1.4, 1.9), 75, "#BFD4FF", .8, aim=at)
    for o in sc.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
            o.data.shape, o.data.spread = "DISK", math.radians(95 if o.location.y > 0 else 170)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    sc.collection.objects.link(cam); sc.camera = cam
    p = Vector((back * math.sin(math.radians(turn)) + side, -back * math.cos(math.radians(turn)), at.z + .22))
    cam.location, cam.rotation_euler = p, (at - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit, cam.data.sensor_height, cam.data.lens = "VERTICAL", 36, 36 * back / (top * 1.36)
    r, c = sc.render, sc.cycles
    r.engine = "CYCLES"
    c.device, c.samples, c.use_denoising, c.max_bounces, c.sample_clamp_indirect = "CPU", samples, True, 5, 4
    c.use_adaptive_sampling, c.adaptive_threshold = True, .04
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "AgX", "AgX - Punchy", .38
    r.resolution_x, r.resolution_y = size
    r.image_settings.file_format = "PNG"


BUILD = {"pip": pip, "otto": otto, "miso": miso}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--who", default="pip", choices=[*BUILD, "team"])
    a.add_argument("--look", default="A")
    a.add_argument("--wear")
    a.add_argument("--out", type=Path, default=Path("out"))
    a.add_argument("--size", type=int, nargs=2, default=(720, 900))
    a.add_argument("--samples", type=int, default=48)
    a.add_argument("--turn", type=float, default=12)
    a.add_argument("--blend", action="store_true", help="also save the .blend file")
    a = a.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    a.out.mkdir(parents=True, exist_ok=True)
    if a.who == "team":
        looks = (a.look * 3)[:3] if len(a.look) == 1 else a.look           # e.g. "ABA" for Pip A, Otto B, Miso A
        o, _ = otto(looks[1], (-14, -4)); o.location, o.scale = (0, .55, 0), (1.34,) * 3
        p, _ = pip(looks[0], (12, 8), 10); p.location, p.rotation_euler, p.scale = (-.78, -.50, 0), (0, 0, math.radians(14)), (.86,) * 3
        m, _ = miso(looks[2], (-6, 0), 2); m.location, m.rotation_euler, m.scale = (.80, -.50, 0), (0, 0, math.radians(-12)), (.90,) * 3
        studio(BACKDROP["team"], a.size, a.samples, 1.72, (0, 0, .78), 5.4)
    else:
        kw = dict(wear=a.wear) if a.who == "otto" else {}
        _, top = BUILD[a.who](a.look, **kw)
        studio(BACKDROP[a.who], a.size, a.samples, top + .04, turn=a.turn)
    name = f"{a.who}_{a.look}" + (f"_{a.wear}" if a.wear else "")
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str((a.out / f"{name}.blend").resolve()))
    bpy.context.scene.render.filepath = str((a.out / f"{name}.png").resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
