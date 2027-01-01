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
from mathutils import Euler, Matrix, Vector
from skimage import measure

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import sdf  # noqa: E402
from fox_model import frames, grow, lin, material, smoothstep, spline  # noqa: E402
from kit import ball, box, cyl, lathe, light, paint, plate, tube  # noqa: E402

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
INFO = {}                                       # what the rig needs to know about the last character of each kind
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


def axis(lo, hi, step, fine=None, small=None, ease=.06):
    """Grid lines along one axis, packed closer together inside `fine`."""
    out = [lo]
    while out[-1] < hi:
        d = max(fine[0] - out[-1], out[-1] - fine[1], 0) if fine else 9
        out.append(out[-1] + (small + (step - small) * min(1, d / ease) if fine else step))
    return np.array(out, np.float32)


def volume(fn, lo, hi, step, fine=None, small=None):
    """Mesh a shape. `fine` is an optional (lo, hi) box that gets the `small` step."""
    ax = [axis(lo[i], hi[i], step, (fine[0][i], fine[1][i]) if fine else None, small) for i in range(3)]
    yz = np.stack(np.meshgrid(ax[1], ax[2], indexing="ij"), -1).reshape(-1, 2)
    d = np.stack([fn(np.c_[np.full(len(yz), x, np.float32), yz]).reshape(len(ax[1]), -1) for x in ax[0]])
    v, f, _, _ = measure.marching_cubes(d.astype(np.float32), 0.0)
    return np.stack([np.interp(v[:, i], np.arange(len(ax[i])), ax[i]) for i in range(3)], -1).astype(np.float32), f.copy()


def sculpt(name, fn, lo, hi, step, colour, parent=None, fine=None, small=None, bone="", **mat):
    v, f = volume(fn, lo, hi, step, fine, small)
    o = coloured(name, v, f, colour(v), sdf.normals(fn, v, .004), parent, **mat)
    n = math.ceil(math.sqrt(len(f)))                                       # every triangle has its own spot, so strands can find it
    c = np.stack([np.arange(len(f)) % n, np.arange(len(f)) // n], -1)[:, None]
    o.data.uv_layers.new(name="skin").data.foreach_set("uv", ((c + CORNERS) / n).astype(np.float32).ravel())
    o["bone"] = bone
    return o, v, f


CORNERS = np.array([[(.1, .1), (.9, .1), (.1, .9)]])


def follow():
    """The node that makes strands move with the skin they grow on."""
    g = bpy.data.node_groups.get("follow skin")
    if not g:
        g = bpy.data.node_groups.new("follow skin", "GeometryNodeTree")
        for k in ("INPUT", "OUTPUT"):
            g.interface.new_socket("Geometry", in_out=k, socket_type="NodeSocketGeometry")
        a, d, b = (g.nodes.new(k) for k in ("NodeGroupInput", "GeometryNodeDeformCurvesOnSurface", "NodeGroupOutput"))
        g.links.new(a.outputs[0], d.inputs[0]); g.links.new(d.outputs[0], b.inputs[0])
    return g


def fuzz(name, skin, fn, v, f, colour, n, length, parent, comb=(0, .15, -1), keep=None, lift=.5, radius=.0011, shift=None):
    """Short soft strands on the sculpted object `skin`. `length` is a number or a function of position.
    `shift` moves the roots when the skin is stored in another shape than it was sculpted in."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    w = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    tri = RNG.choice(len(f), n, p=w / w.sum())
    r1, r2 = np.sqrt(RNG.random((n, 1))), RNG.random((n, 1))
    bary = np.c_[1 - r1, r1 * (1 - r2), r1 * r2]
    p = (bary[:, :1] * a[tri] + bary[:, 1:2] * b[tri] + bary[:, 2:] * c[tri]).astype(np.float32)
    if keep is not None:
        k = keep(p)
        p, tri, bary = p[k], tri[k], bary[k]
    nr = sdf.normals(fn, p, .004)
    L = (length(p) if callable(length) else np.full(len(p), length)) * RNG.uniform(.7, 1.15, len(p))
    cb = np.array(comb(p) if callable(comb) else np.broadcast_to(comb, p.shape), float)
    pts = grow(p, nr, cb, L, lift, k=4)
    if shift is not None:
        pts = pts + (shift(p) - p)[:, None]
    n, k = pts.shape[:2]
    h = bpy.data.hair_curves.new(name)
    h.add_curves([k] * n)
    h.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel())
    a = h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")
    a.data.foreach_set("value", np.broadcast_to(radius * np.linspace(1, .15, k), (n, k)).astype(np.float32).ravel())
    col = np.clip(colour(p + RNG.normal(0, .003, p.shape).astype(np.float32)) * RNG.uniform(.90, 1.10, (n, 1)), 0, 1)
    h.attributes.new("Col", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.c_[col, np.ones(n)].astype(np.float32).ravel())
    m = math.ceil(math.sqrt(len(f)))
    cell = np.stack([tri % m, tri // m], -1)
    h.attributes.new("surface_uv_coordinate", "FLOAT2", "CURVE").data.foreach_set("vector", ((cell + np.einsum("nk,kd->nd", bary, CORNERS[0])) / m).astype(np.float32).ravel())
    h.surface, h.surface_uv_map = skin, "skin"
    skin.add_rest_position_attribute = True
    h.materials.append(material(name, attr="Col", rough=.7, sheen=.15))
    o = bpy.data.objects.new(name, h)
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new("follow skin", "NODES").node_group = follow()
    o.parent = parent
    return o


class Mouth:
    """A mouth carved into a face: a lens of half width `w` and half height `h` round the curve `line(x)`.
    `move` bends the skin round it into another mouth, keeping it on the face."""

    def __init__(self, face, w, h, line, depth):
        self.face, self.w, self.h, self.line, self.depth = face, w, h, line, depth

    def lens(self, p):
        x = p[:, 0]
        return np.maximum(np.abs(p[:, 2] - self.line(x)) - self.h * np.sqrt(np.clip(1 - (x / self.w) ** 2, 0, 1)), np.abs(x) - self.w) * .7

    def move(self, p, w, up, low, curl=0.0, skew=0.0, lift=0.0, fall=.06):
        p = np.asarray(p, np.float64)
        x, y, z = p.T
        ax, edge = np.abs(x), np.sqrt(np.clip(1 - (x / self.w) ** 2, 0, 1))
        r, u = z - self.line(x), self.h * edge
        out = np.maximum(np.abs(r) - u, 0)
        reach = np.where(r > 0, fall * .6, fall * 1.5)
        k = (1 - smoothstep(0, 1, np.maximum(ax - self.w, 0) / fall)) * (1 - smoothstep(0, 1, out / reach)) * smoothstep(self.depth + .05, self.depth, y)
        t = np.clip((r + u) / np.maximum(2 * u, 1e-6), 0, 1)
        new = np.where(out > 0, np.where(r > 0, up * edge + r - u, -low * edge + r + u), -low * edge + t * (up + low) * edge)
        x1 = np.where(ax < self.w, x * w / self.w, np.sign(x) * (w + ax - self.w))
        x2 = x + (x1 - x) * k
        z2 = z + (new - r + curl * x ** 2 + skew * x + lift) * k
        n = k > 1e-4
        y2 = y.copy()
        y2[n] += (sdf.front_many(self.face, x2[n], z2[n], -.9) - sdf.front_many(self.face, x[n], z[n], -.9)) * k[n]
        return np.c_[x2, y2, z2].astype(np.float32)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[:, None]


def empty(name, at=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.parent = at, parent
    return o


def eye(at, r, iris, parent, gaze=(0, 0), pupil="round", size=.62, upper=30, lower=38, roll=0, lid="#000000", stretch=1.0, turn=0, lash="#241A1C"):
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
    b.rotation_euler = (math.radians(-gaze[1]), 0, math.radians(gaze[0] - turn * side))
    root["side"], root["turn"], root["upper"], root["lower"], root["roll"], root["bone"] = side, turn, upper, lower, roll, "head"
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
        o.name = "lid_up" if up > 0 else "lid_low"
        o.rotation_euler = (math.radians(-ang if up > 0 else ang + 180), math.radians(roll * side if up > 0 else 0), 0)
        if up > 0:
            q = np.linspace(-1.35, 1.35, 15) - math.pi / 2
            put(tube(np.c_[np.cos(q) * R * 1.004, np.sin(q) * R * 1.004, np.full(15, -r * .015)], r * .055, lash, taper=(.15, .8, 1, .8, .15)), o)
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


def put(o, parent, bone="head"):
    """Attach a part. `bone` is the bone that carries it once the character has a skeleton."""
    o.parent = parent
    o["bone"] = bone
    return o


# ------------------------------------------------------------------ Pip, the penguin

def pip(look, gaze=(0, 4), worry=8, rig=False, hair=1.0):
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

    skin_o, v, f = sculpt("pip_body", body, (-.42, -.38, -.02), (.42, .46, 1.32 + up), .0085, paintwork, root, rough=.7, sheen=.2, soft=.12)
    ey = on_front(body, ex, ez) + R * .60
    away = lambda p: (np.linalg.norm((np.c_[np.abs(p[:, 0]), p[:, 1:]] - (ex, ey, ez)), axis=1) > R * 1.09)  # noqa: E731
    fuzz("pip_down", skin_o, body, v, f, paintwork, int(230000 * hair), lambda p: .020 + .010 * smoothstep(.0, .3, p[:, 1]), root, keep=away, radius=.0011 * hair ** -.5)
    skin = material("pip_lid", face * .93, .7, sheen=.2, soft=.1)
    for s in (-1, 1):
        eye((s * ex, ey, ez), R, L["iris"], root, gaze, "round", .80, 52, 58, worry, skin, 1.10, 10)
        q = [(s * (ex + dx), 0, ez + R * 1.32 + dz) for dx, dz in ((-.045, .012 + worry * .0012), (0, .022), (.045, .006 - worry * .0008))]
        q = [(x, on_front(body, x, z) - .006, z) for x, _, z in q]
        put(tube(q, .0105, L["back"], taper=(.5, 1, 1, .5)), root)["brow"] = s
    bz = ez - .085
    by = on_front(body, 0, bz)
    beak = lin(L["beak"])

    at = np.array((0, by, bz), np.float32)
    seam = lambda q: -.014 + 1.8 * q[:, 0] ** 2 - .10 * np.clip(-q[:, 1] - .05, 0, 1)  # noqa: E731

    def bill(p):                                                           # the upper half, hollow underneath
        q = p - at
        d = sdf.ellipsoid(q, (0, -.012, .010), (.070, .098, .036))
        d = sdf.cut(d, sdf.ellipsoid(q, (0, .004, -.026), (.058, .088, .030)), .006)
        return np.maximum(d, seam(q) + .0015 - q[:, 2])

    def jaw(p):                                                            # the lower half, a spoon
        q = p - at
        d = sdf.ellipsoid(q, (0, -.002, -.022), (.058, .080, .028))
        d = sdf.cut(d, sdf.ellipsoid(q, (0, -.002, -.004), (.048, .070, .022)), .004)
        return np.maximum(d, q[:, 2] - seam(q) + .0015)

    def bill_colour(p):
        q = p - at
        inside = np.minimum(np.abs(bill(p)), 1) * 0 + (sdf.normals(bill, p, .004)[:, 2] < -.45) * (q[:, 2] < .012)
        return np.where(inside[:, None] > 0, lin("#A8402A"), beak * (1 + 3.0 * np.clip(q[:, 2:3], -.05, .05)))

    def jaw_colour(p):
        q = p - at
        inside = (sdf.normals(jaw, p, .004)[:, 2] > .35) & (np.hypot(q[:, 0] / .050, (q[:, 1] + .002) / .072) < 1)
        return np.where(inside[:, None], lin("#A8402A"), beak * (1 + 3.0 * np.clip(q[:, 2:3], -.05, .05)))

    box_ = (-.09, by - .13, bz - .08), (.09, by + .10, bz + .07)
    sculpt("pip_beak", bill, *box_, .0032, bill_colour, root, bone="head", rough=.38, coat=.35, soft=.15)
    sculpt("pip_jaw", jaw, *box_, .0032, jaw_colour, root, bone="jaw", rough=.38, coat=.35, soft=.15)
    put(ball(at + (0, .030, -.018), (.046, .034, .034), "#1E0506", "matt"), root)["throat"] = 1     # the throat
    put(ball(at + (0, -.012, -.030), (.030, .044, .011), "#F07E78", "shiny"), root, "jaw")
    wing_col = lambda p: mix(back * .95, mix(back, face, np.full(len(p), .18)), smoothstep(.0, .5, -p[:, 2]))  # noqa: E731

    def wing(p):
        q = p * np.array((2.6, 1, 1), np.float32)
        d = sdf.union(sdf.cone(q, (0, 0, 0), (.0, -.01, -.16), .075, .088), sdf.cone(q, (0, -.01, -.16), (.06, -.05, -.33 - up * .3), .088, .030), .05)
        return d * .5

    for s, rot in ((-1, (0, 34, -14)), (1, (0, -46, 14))) if not rig else ((-1, (0, 20, -8)), (1, (0, -20, 8))):
        R = np.array(Euler([math.radians(a) for a in rot]).to_matrix(), np.float32)
        sh = np.array((s * (.262 - .12 * max(up, 0)), -.015, .625 + up * .62), np.float32)
        mirror = np.array((1 if s > 0 or not rig else -1, 1, 1), np.float32)
        here = lambda p, R=R, sh=sh, m=mirror: ((p - sh) @ R) * m  # noqa: E731
        ends = np.array([sh + R @ (np.array(q) * mirror) for q in ((0, 0, 0), (0, -.01, -.16), (.023, -.05, -.33 - up * .3))])
        lo, hi = ends.min(0) - .13, ends.max(0) + .13
        side = "L" if s > 0 else "R"
        w, vv, ff = sculpt("pip_wing", lambda p, h=here: wing(h(p)), lo, hi, .0065, lambda p, h=here: wing_col(h(p)), root, bone=f"wing.{side}", rough=.7, sheen=.2)
        fuzz("pip_wing_down", w, lambda p, h=here: wing(h(p)), vv, ff, lambda p, h=here: wing_col(h(p)), int(26000 * hair), .013, root, radius=.0011 * hair ** -.5)
        INFO.setdefault("wings", {})[side] = ends

    def foot(p):
        d = sdf.ellipsoid(p, (0, .02, .030), (.062, .085, .034))
        for a in (-.42, 0, .42):
            d = sdf.union(d, sdf.cone(p, (a * .10, -.03, .026), (a * .24, -.145 + abs(a) * .05, .022), .027, .026), .022)
        return np.maximum(d, -p[:, 2] + .001)

    for s in (-1, 1):
        o, *_ = sculpt("pip_foot", foot, (-.15, -.19, -.01), (.15, .13, .08), .005, lambda p: beak * (.92 + 2.4 * p[:, 2:3]), root, bone="foot." + ("L" if s > 0 else "R"), rough=.5, coat=.15, soft=.15)
        o.location, o.rotation_euler = (s * .135, -.13, 0), (0, 0, math.radians(s * 16))

    strap = ring_path(body, (-.95, .05), .50 + up * .5, off=.020)
    put(tube(strap, .0125, L["bag"], "fabric", closed=True), root, "strap")
    i = int(np.argmin(np.abs(strap[:, 0] - .235) + (strap[:, 1] > 0) * 9))
    c = strap[i] + (.0, -.050, -.035)
    a = math.atan2(c[0], -c[1])
    bag = empty("bag", c, root)
    bag["bone"] = "bag"
    INFO["pip"] = dict(head=H, top=float(H[2] + rh[2]), beak=at, bag=c, body=body)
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


def rest_arm(i, n=60):
    """Tentacle i stretched out flat, the shape it is sculpted in when a rig will bend it."""
    a = math.radians(-90 + 22.5 + 45 * i)
    d = np.array((math.cos(a), math.sin(a), 0))
    return spline([d * r + (0, 0, z) for r, z in ((.10, .46), (.21, .27), (.33, .135), (.46, .095), (.60, .085), (.74, .080), (.88, .078), (1.0, .076))], n), d


def otto_head(B):
    """The shape of Otto's head; B is how tall the top is."""
    ex, ey0, ez, mz = .150, -.16, .700, .560

    def head(p):
        q = p.copy()
        q[:, 1] -= .32 * np.clip(q[:, 2] - .75, 0, 1) ** 1.2                # the bulb leans back
        d = sdf.union(sdf.ellipsoid(q, (0, .0, .90 + .06 * (B - 1)), (.285 * min(B, 1.05), .275, .30 * B)), sdf.ellipsoid(p, (0, -.03, .600), (.222, .195, .165)), .13)
        d = sdf.union(d, sdf.ellipsoid(p, (0, 0, .44), (.165, .160, .12)), .09)
        for s in (-1, 1):
            d = sdf.union(d, sdf.ellipsoid(p, (s * ex, ey0 + .035, ez), (.112, .100, .118)), .05)
            d = sdf.union(d, sdf.ellipsoid(p, (s * .125, -.170, mz + .012), (.050, .040, .040)), .05)     # cheeks
        return d
    return head


def otto(look, gaze=(10, 3), wear=None, smirk=1.0, rig=False):
    L = LOOKS["otto"][look]
    root = empty("otto")
    B = L["bulb"]
    ex, ey0, ez, R = .150, -.16, .700, .098
    arms = [rest_arm(i) if rig else arm_path(i, wave=WAVES.get(i)) for i in range(8)]
    rad = lambda k: (.100 if rig else .088) * (1 - k) ** .85 + .013  # noqa: E731
    mz = .560

    head = otto_head(B)
    mouth = Mouth(head, .092 if rig else .10, .030 if rig else .0165, lambda x: mz - .012 + smirk * (1.6 * x ** 2 + .16 * x), -.10)
    lips = mouth.lens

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
        inside = (1 - smoothstep(.0008, .0034, np.maximum(lips(p), p[:, 1] + .10))) * (z < .7)
        return mix(c, lin("#2A0710"), inside)

    on = {(a, k): on_front(head, a, k) for a, b, k, r in spots}
    far = 1.06 if rig else .78
    sculpt("otto_body", body, (-far, -far, -.02), (far, far, 1.40), .0105, paintwork, root, ((-.105, -.34, .51), (.105, -.14, .60)), .0028, rough=.42, coat=.28, soft=.18, fabric=.16)
    INFO["otto"] = dict(arms=[q for q, _ in arms], rad=rad, mouth=mouth, body=body, head=head, top=1.20 * B)
    cupm = material("otto_cup", lin(L["cup"]), .45, coat=.3, soft=.15)
    cup = lathe((0, 0, 0), [(.55, -.25), (.95, .05), (1.0, .28), (.86, .42), (.62, .36), (.40, .12), (.02, .05)], "#FFFFFF", n=20)
    cv = np.array([v.co for v in cup.data.vertices])
    cf = [list(q.vertices) for q in cup.data.polygons]
    bpy.data.objects.remove(cup)
    V, F, where = [], [], []
    for i, (path, d) in enumerate(arms):
        t, *_ = frames(path)
        mid = path[-28:].mean(0)
        for j in range(16, 58, 2):
            if rig:
                n = np.array((0, 0, -1.)) - d * smoothstep(24, 12, j) * .8
            elif d is not None:                                            # cups are under the arm, so outside the curl
                w = np.cross(t[j], d if abs(t[j] @ d) < .9 else (0, 0, 1.))
                n = np.cross(w, t[j]); n = n if n @ (path[j] - mid if j > 30 else (0, 0, -1.)) > 0 else -n
            else:                                                          # raised arms show them to us
                n = np.array((0, -1., 0))
            n = n - t[j] * (n @ t[j]); n /= np.linalg.norm(n) + 1e-9
            side = np.cross(t[j], n)
            r = rad(j / 59)
            q = n * math.cos(.42) + side * math.sin(.42) * (1 if j % 4 else -1)
            at = path[j] + q * r * .97
            if at[2] < .012 and not rig:
                continue
            M = np.array(Vector(q).to_track_quat("Z", "Y").to_matrix())
            F += [[len(V) * len(cv) + k for k in face] for face in cf]
            V.append((cv * r * .34) @ M.T + at); where.append((i, j / 59))
    me = bpy.data.meshes.new("otto_cups")
    me.from_pydata(np.concatenate(V).tolist(), [], F)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(cupm)
    o = bpy.data.objects.new("otto_cups", me); bpy.context.scene.collection.objects.link(o)
    o.parent = root
    INFO["otto"]["cups"] = np.repeat(np.array(where), len(cv), 0)
    lid = material("otto_lid", skin * .86, .42, coat=.28, soft=.15)
    for s in (-1, 1):
        eye((s * ex, ey0 - .012, ez + .004), R, L["iris"], root, gaze, "slot", .74, L["lid"] + (16 if s > 0 else 0), 40, -13 if s < 0 else -5, lid, 1.06, 16)
    if wear:
        disguise(root, wear, head, body)
    return root, 1.30 * (B if B > 1 else 1)


TIE = ("#E0382F", "#F5B52E")                                            # red and gold, to stand out on purple


def disguise(root, wear, head, body):
    """What Otto wears to pass for someone else."""
    if wear == "boss":
        lip = empty("moustache", (0, on_front(head, 0, .606), .606), root)
        lip["bone"] = "head"
        for s in (-1, 1):                                                  # a moustache stuck on slightly crooked
            q = [(0, .606), (s * .045, .614), (s * .095, .600), (s * .135, .622)]
            put(tube([(x, on_front(head, x, z) - .012 - lip.location.y, z + x * .10 - .606) for x, z in q], .021, "#2B1B16", "fabric", taper=(.8, 1.1, .8, .15)), lip)
        put(tube(ring_path(head, (0, .16), .515, off=.010), .026, "#FFFFFF", "fabric", closed=True), root)
        y = ring_path(head, (0, .16), .515)[67][1] - .022
        put(box((0, y, .478), (.066, .044, .050), TIE[0], "fabric", r=.016), root, "body")
        z = np.linspace(.455, .225, 9)                                     # the tie lies on the body
        t = np.array([on_front(body, 0, q) - .012 for q in z])
        for i, (a, b, c, e, w) in enumerate(zip(z, z[1:], t, t[1:], np.linspace(.052, .098, 8))):
            put(box((0, (c + e) / 2, (a + b) / 2), (w, .016, math.hypot(a - b, c - e) + .012), TIE[i % 2], "fabric", r=.006, rot=(-math.degrees(math.atan2(c - e, a - b)), 0, 0)), root, "body")
        for s in (-1, 1):
            put(tube([(s * .150 + .100 * math.cos(a), -.268, .705 + .104 * math.sin(a)) for a in np.linspace(0, 6.28, 40, endpoint=False)], .0085, "#1B1B22", "shiny", closed=True), root)
        put(tube([(-.05, -.272, .712), (0, -.278, .722), (.05, -.272, .712)], .008, "#1B1B22", "shiny"), root)
    if wear == "courier":
        cap = empty("cap", (0, .062, 1.005), root)
        cap["bone"] = "head"
        cap.rotation_euler = (math.radians(-13), math.radians(-7), 0)
        put(lathe((0, 0, 0), [(.262, -.02), (.268, .03), (.250, .10), (.19, .165), (.10, .195), (.01, .20)], "#8A5A2B", "fabric", n=60), cap)
        v = [(.02 + .245 * math.cos(a), -.05 + (.30 if math.sin(a) < 0 else .05) * math.sin(a)) for a in np.linspace(0, 6.28, 50, endpoint=False)]
        peak = box((0, -.265, -.012), (.36, .22, .022), "#6E4520", "fabric", r=.010, rot=(9, 0, 0))
        del v
        put(peak, cap); put(ball((0, 0, .20), .018, "#6E4520"), cap)
        put(box((0, -.262, .062), (.12, .014, .072), "#FFC533", "matt", r=.006, rot=(-9, 0, 0)), cap)
        b = empty("parcel", (.02, -.40, .235), root)
        b["bone"] = "body"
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
        for s in (-1, 1):
            put(tube([(s * .150 + .100 * math.cos(a), -.268, .705 + .078 * math.sin(a) + .02 * math.cos(a) * s) for a in np.linspace(0, 6.28, 40, endpoint=False)], .008, "#D43A5E", "shiny", closed=True), root)
        put(tube([(-.05, -.272, .715), (0, -.278, .724), (.05, -.272, .715)], .007, "#D43A5E", "shiny"), root)
    if wear == "cat":                                                      # a very bad Miso: toy ears, drawn whiskers, a paper watch
        top = empty("ears", (0, .05, .92), root)
        top["bone"] = "bulb"
        arc = lambda a, r: (r * .292 * math.sin(a), .32 * max(.15 + .31 * math.cos(a), 0) ** 1.2 - .07, r * .312 * math.cos(a) + .01)  # noqa: E731
        put(tube([arc(a, 1.0) for a in np.linspace(-1.5, 1.5, 24)], .014, "#2BB3A3", "shiny"), top)
        for s, c in ((-1, "#E58A3C"), (1, "#26222B")):
            x, y, z = arc(s * .62, 1.0)
            put(plate([(-.098, -.03), (-.070, .07), (-.008, .20), (.008, .20), (.070, .07), (.098, -.03)], .035, c, "fabric", (x, y - .015, z), (0, s * 24, 0)), top)
            put(plate([(-.056, -.004), (-.040, .06), (-.004, .145), (.004, .145), (.040, .06), (.056, -.004)], .012, "#FF9DB0", "fabric", (x, y - .040, z + .004), (0, s * 24, 0)), top)
            for k in (-1, 0, 1):
                y = on_front(head, s * .13, .592 + k * .016)
                put(tube([(s * .13, y - .004, .592 + k * .016), (s * .23, y - .05, .600 + k * .034), (s * .33, y - .04, .594 + k * .062)], .0042, "#15151C", "matt", taper=(1, 1, .4)), root)
        put(ball((0, on_front(head, 0, .622) - .010, .622), (.030, .020, .020), "#FF8FA6", "shiny"), root)
        put(tube(ring_path(head, (0, .16), .515, off=.010), .018, "#2BB3A3", "shiny", closed=True), root)
        y = ring_path(head, (0, .16), .515)[67][1] - .030
        put(cyl((0, y, .455), .058, .012, "#F4C542", "matt", rot=(90, 0, 0)), root, "body"); put(cyl((0, y - .006, .455), .046, .010, "#FFFDF4", "matt", rot=(90, 0, 0)), root, "body")
        put(tube([(0, y - .013, .480), (0, y - .013, .455), (.018, y - .013, .447)], .0042, "#1B1B22"), root, "body")


# ------------------------------------------------------------------ Miso, the cat

def miso(look, gaze=(0, 0), upper=17, rig=False, hair=1.0):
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

    def leg(q):
        d = sdf.cone(q, (.090, -.115, .42), (.082, -.190, .07), .070, .056)
        d = sdf.union(d, sdf.ellipsoid(q, (.082, -.222, .045), (.064, .084, .048)), .02)
        for x in (.060, .104):                                             # toes
            d = sdf.cut(d, sdf.cone(q, (x, -.330, .030), (x, -.285, .060), .006, .004), .008)
        return d

    def tail_(p):
        g = np.full(len(p), 9., np.float32)
        for a, b in zip(tail, tail[1:]):
            g = np.minimum(g, sdf.cone(p, a, b, .052, .052))
        return g

    def body(p):
        q = np.c_[np.abs(p[:, 0]), p[:, 1:]]
        d = sdf.union(sdf.ellipsoid(q, (0, .085, .29), (.215, .235, .29)), sdf.ellipsoid(q, (0, -.045, .47), (.165, .155, .20)), .10)
        d = sdf.union(d, sdf.ellipsoid(q, (.180, .03, .165), (.115, .195, .165)), .05)
        if not rig:
            d = sdf.union(d, leg(q), .035)
        d = sdf.union(d, sdf.ellipsoid(q, (.205, -.165, .040), (.060, .095, .042)), .02)
        if not rig:
            d = sdf.union(d, tail_(p), .012)
        return np.maximum(sdf.union(d, head(p), .035), -p[:, 2] + .002)

    def line(x):                                                           # the curved w of a cat's mouth
        return .757 - .0125 * np.sin(np.clip(np.abs(x) / .070, 0, 1.2) * math.pi * .85) - .006 * (np.abs(x) < .070) * (np.abs(x) / .070)

    mouth = Mouth(head, .052, .012, line, -.18)
    if rig:
        whole = body

        def body(p):
            return sdf.cut(whole(p), np.maximum(mouth.lens(p), p[:, 1] + .245), .004)

    closed = lambda p: mouth.move(p, .052, .0004, .0004)  # noqa: E731
    INFO["miso"] = dict(mouth=mouth, tail=tail, ear=ear, closed=closed)
    fur, dark, pale = lin(L["fur"]), lin(L["dark"]), lin(L["pale"])
    tl = np.linspace(0, 1, len(tail))

    def paintwork(p, part="all"):
        x, y, z = p.T
        ax = np.abs(x)
        c = np.tile(fur, (len(p), 1))
        i = np.argmin(((p[:, None] - tail[None]) ** 2).sum(-1), 1)
        on_tail = (np.linalg.norm(p - tail[i], axis=1) < .066) & (z < .13) & (np.hypot(x, y) > .24) | (np.linalg.norm(p - tail[i], axis=1) < .062) & (tl[i] > .62)
        on_tail = on_tail if part == "all" else np.full(len(p), part == "tail")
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
        c = mix(c, lin("#F0A59B") * (.45 if L["mark"] == "points" else .9), inner * .75)
        gap = (np.maximum(mouth.lens(p), y + .245) < .0016) if rig else np.zeros(len(p), bool)
        return np.where(gap[:, None], lin("#5A1A1C"), c)

    skin_o, v, f = sculpt("miso_body", body, (-.44, -.42, -.01), (.46, .40, 1.32), .0088, (lambda p: paintwork(p, "body")) if rig else paintwork, root, ((-.07, -.35, .70), (.07, -.24, .775)), .0030, rough=.75, sheen=.2, soft=.08)
    ey = -.05 - .245 * math.sqrt(max(0, 1 - (ex / .292) ** 2)) + R * .66
    nose = np.array((0, on_front(head, 0, .800) - .004, .800))

    def keep(p):
        q = np.c_[np.abs(p[:, 0]), p[:, 1:]]
        return (np.linalg.norm(q - (ex, ey, ez), axis=1) > R * 1.09) & (np.linalg.norm((p - nose) / (1.3, 1, 1), axis=1) > .024) & ((mouth.lens(p) > .004) | (p[:, 1] > -.2) | (not rig))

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

    fuzz("miso_fur", skin_o, body, v, f, (lambda p: paintwork(p, "body")) if rig else paintwork, int(330000 * hair), length, root, comb, keep, .42, .0012 * hair ** -.5, closed if rig else None)
    if rig:
        H = int(330000 * hair)
        plain, striped = lambda p: paintwork(p, "body"), lambda p: paintwork(p, "tail")  # noqa: E731
        for s, side in ((1, "L"), (-1, "R")):
            one = lambda p, s=s: leg(p * np.array((s, 1, 1), np.float32))  # noqa: E731
            o, v2, f2 = sculpt("miso_leg", one, (min(s * .005, s * .165), -.33, -.01), (max(s * .005, s * .165), -.02, .51), .0075, plain, root, bone=f"leg.{side}", rough=.75, sheen=.2, soft=.08)
            fuzz("miso_leg_fur", o, one, v2, f2, plain, H // 12, length, root, comb, None, .42, .0012 * hair ** -.5)
        o, v2, f2 = sculpt("miso_tail", tail_, (-.02, -.42, -.01), (.46, .32, .17), .0075, striped, root, rough=.75, sheen=.2, soft=.08)
        fuzz("miso_tail_fur", o, tail_, v2, f2, striped, H // 9, .026, root, (.2, -1, .1), None, .42, .0012 * hair ** -.5)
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
    put(tube(ring, .017, L["collar"], "leather", closed=True), root, "neck")
    q = ring[int(np.argmin(ring[:, 1]))]
    w = empty("watch", q + (0, -.026, -.088), root)
    w["bone"] = "watch"
    INFO["miso"]["watch"] = np.array(q)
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
