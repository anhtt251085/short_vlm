"""The Fox mentor, modelled and rigged in Blender from the official concept sheets.

Units: 1 = 100 px of fox_turnaround_final.webp, so the Fox is about 7.7 units tall.
Front is -Y, up is +Z, the character's left side is +X.
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import sdf
from looks import LOOKS

RNG = np.random.default_rng(7)
V = lambda *a: np.array(a, np.float32)


# ------------------------------------------------------------------ colours and materials

def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


INK = lin("#120B0A")


def use(name):
    """Choose which character the functions below build and move."""
    global NAME, LOOK, FUR, PALE, DARK
    NAME, LOOK = name, LOOKS[name]
    FUR, PALE, DARK = lin(LOOK.fur), lin(LOOK.pale), lin(LOOK.dark)
    if "EXPRESSIONS" in globals():
        EXPRESSIONS.update(expressions(LOOK.lid))


use("fox")
LEG = 0.40                       # extra leg length: the floor is this far below z = 0 while modelling
HEAD = Matrix.Translation((0, 0.05, 5.47)) @ Matrix.Scale(0.91, 4) @ Matrix.Translation((0, -0.05, -5.35))   # head size and neck


def material(name, color=None, rough=0.6, metal=0.0, sheen=0.0, attr=None, fabric=0.0, coat=0.0, emit=0.0, soft=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Coat Weight"].default_value = coat
    if soft:                                 # light glows slightly through the surface
        b.inputs["Subsurface Weight"].default_value = soft
        b.inputs["Subsurface Radius"].default_value = (0.30, 0.14, 0.07)
        b.inputs["Subsurface Scale"].default_value = 0.35
    if color is not None:
        b.inputs["Base Color"].default_value = (*map(float, color), 1)
        m.diffuse_color = (*map(float, color), 1)
        if emit:
            b.inputs["Emission Color"].default_value = (*map(float, color), 1)
            b.inputs["Emission Strength"].default_value = emit
    if attr:
        a = n.new("ShaderNodeAttribute")
        a.attribute_name = attr
        l.new(a.outputs["Color"], b.inputs["Base Color"])
    if fabric:
        t = n.new("ShaderNodeTexCoord")
        z = n.new("ShaderNodeTexNoise")
        z.inputs["Scale"].default_value = 45
        z.inputs["Detail"].default_value = 4
        bump = n.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = fabric
        bump.inputs["Distance"].default_value = 0.02
        l.new(t.outputs["Object"], z.inputs["Vector"])
        l.new(z.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ object helpers

class Fox:
    def __init__(self):
        self.col = bpy.data.collections.new("Fox")
        bpy.context.scene.collection.children.link(self.col)
        self.mat = {
            "fur": material("fur", rough=0.62, attr="Col", sheen=0.25, soft=0.22),
            "strand": material("fur_strands", rough=0.70, attr="Col", sheen=0.15),
            "hair_strand": material("hair_strands", rough=0.48, attr="Col"),
            "hair": material("hair", lin(LOOK.hair or LOOK.dark), 0.46, coat=0.10),
            "navy": material("suit", lin(LOOK.jacket), 0.80, sheen=0.15, fabric=0.06),
            "knit": material("knit", lin(LOOK.knit), 0.88, sheen=0.35, fabric=0.10),
            "chino": material("chino", lin(LOOK.trousers), 0.82, sheen=0.1, fabric=0.05),
            "sneaker": material("sneaker", lin(LOOK.shoes), 0.6, coat=0.05),
            "rubber": material("rubber", lin("#E9E8E4"), 0.6),
            "dark": material("dark", lin("#15171E"), 0.35, coat=0.3),
            "screen": material("watch_screen", lin("#0A0C12"), 0.12, coat=0.9),
            "p_case": material("watch_case", lin("#8E939C"), 0.3, metal=0.8),
            "pin": material("pin", lin(LOOK.pin), 0.3, metal=0.2, coat=0.6),
            "neck": material("neck", PALE * 0.9, 0.85, sheen=0.3),
            "paw": material("paw", lin(LOOK.paw), 0.85, sheen=0.4, soft=0.1),
            "frame": material("glasses", lin(LOOK.frame), 0.35, coat=0.3),
            "nose": material("nose", lin(LOOK.nose), 0.32, coat=0.4),
            "brow": material("brow", lin(LOOK.brow), 0.8),
            "ink": material("ink", INK, 0.6),
            "eye": material("eye_white", lin("#F2EDEA"), 0.15, coat=0.6),
            "iris": material("iris", rough=0.2, attr="Col", coat=0.6),
            "pupil": material("pupil", lin("#080403"), 0.35),
            "glint": material("glint", lin("#FFFFFF"), 0.3, emit=1.2),
            "mouth": material("mouth", lin("#5A1412"), 0.6),
            "tongue": material("tongue", lin("#E4685C"), 0.45),
            "teeth": material("teeth", lin("#FBFAF6"), 0.25, coat=0.4),
        }
        self.mat |= {
            "accent": material("accent", lin(LOOK.accent), 0.75, sheen=0.3, fabric=0.08),
            "gloss": material("gloss", lin(LOOK.accent), 0.3, coat=0.5),
            "scarf": material("scarf", rough=0.85, attr="Col", sheen=0.3),
            "horn": material("horn", rough=0.45, attr="Col", coat=0.2),
            "liner": material("liner", lin(LOOK.liner) if LOOK.liner else INK, 0.5, emit=0.25 if LOOK.outfit == "hoodie" else 0.0),
            "lash": material("lash", INK, 0.6),
            "hoop": material("hoop", lin("#EDB64C"), 0.18, metal=0.9, coat=0.4),
            "lipline": material("lipline", lin(LOOK.lipstick) * 0.45 if LOOK.lipstick else INK, 0.5),
            "paw_nails": material("paw_nails", rough=0.75, attr="Col", sheen=0.3, soft=0.1),
            "whisker": material("whisker", lin(LOOK.whiskers), 0.5),
        }
        self.groups = {}

    def mesh(self, name, v, f, mat, smooth=True, color=None, normals=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.asarray(v, float).tolist(), [], [list(map(int, q)) for q in f])
        me.validate()
        if smooth:
            me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        if color is not None:
            a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            a.data.foreach_set("color", np.c_[color, np.ones(len(color))].astype(np.float32).ravel())
        if normals is not None:                  # from the sculpted volume itself: no faceting
            me.normals_split_custom_set_from_vertices(np.asarray(normals, float).tolist())
        o = bpy.data.objects.new(name, me)
        o.data.materials.append(self.mat[mat])
        self.col.objects.link(o)
        return o

    def tube(self, name, pts, radius, mat, closed=False, res=6, taper=None):
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = 1.0, res, True
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        r = np.full(len(pts), radius) if taper is None else radius * np.asarray(taper)
        for q, p, a in zip(s.points, pts, r):
            q.co, q.radius = (*map(float, p), 1), float(a)
        s.use_cyclic_u, s.use_smooth = closed, True
        o = bpy.data.objects.new(name, cu)
        cu.materials.append(self.mat[mat])
        self.col.objects.link(o)
        return o

    def strands(self, name, pts, radius, color, mat, tip=0.15):
        """pts: (n, k, 3) strand points. One colour per strand."""
        n, k = pts.shape[:2]
        h = bpy.data.hair_curves.new(name)
        h.add_curves([k] * n)
        h.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel())
        r = np.broadcast_to(np.asarray(radius, np.float32).reshape(-1, 1) * np.linspace(1, tip, k), (n, k))
        a = h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")
        a.data.foreach_set("value", r.astype(np.float32).ravel())
        c = h.attributes.new("Col", "FLOAT_COLOR", "CURVE")
        c.data.foreach_set("color", np.c_[color, np.ones(n)].astype(np.float32).ravel())
        h.materials.append(self.mat[mat])
        o = bpy.data.objects.new(name, h)
        self.col.objects.link(o)
        return o

    def tag(self, bone, *objs):
        self.groups.setdefault(bone, []).extend(objs)
        return objs[0]


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spline(pts, n):
    """Catmull-Rom through pts, n samples evenly spaced in parameter."""
    p = np.asarray(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    u = np.linspace(0, len(p) - 3 - 1e-6, n)
    i = u.astype(int)
    t = (u - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def frames(path):
    """Tangent and two side vectors along a path, without twisting."""
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = V(0, 0, 1) if abs(t[0][2]) < 0.9 else V(0, 1, 0)
    a = np.cross(t[0], ref)
    out = []
    for q in t:
        a = a - q * (a @ q)
        a /= np.linalg.norm(a)
        out.append(a)
    a = np.array(out)
    return t, a, np.cross(t, a)


def sample_surface(v, f, n):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    w = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    i = RNG.choice(len(f), n, p=w / w.sum())
    r1, r2 = np.sqrt(RNG.random((n, 1))), RNG.random((n, 1))
    return (1 - r1) * a[i] + r1 * (1 - r2) * b[i] + r1 * r2 * c[i]


def grow(p, nrm, comb, length, lift, k=5, droop=0.0):
    """Strands that leave the skin along the normal and lie down in the comb direction."""
    comb = comb - nrm * np.sum(comb * nrm, 1, keepdims=True)
    comb /= np.maximum(np.linalg.norm(comb, axis=1, keepdims=True), 1e-6)
    comb = comb + RNG.normal(0, 0.06, comb.shape)
    t = np.linspace(0, 1, k)[None, :, None]
    L = np.asarray(length).reshape(-1, 1, 1)
    lift = np.asarray(lift).reshape(-1, 1, 1)
    out = p[:, None] + L * (nrm[:, None] * lift * (t - 0.45 * t ** 2) + comb[:, None] * (0.25 * t + 0.75 * t ** 1.4))
    out[..., 2] -= droop * L[..., 0] * t[0, :, 0] ** 2
    return out


def sculpt(fox, name, fn, lo, hi, step, mat):
    """Mesh a volume with exact smooth normals."""
    v, f = sdf.mesh(fn, lo, hi, step)
    return fox.mesh(name, v, f, mat, normals=sdf.normals(fn, v))


# ------------------------------------------------------------------ head

EYE, EYE_R = V(0.355, -0.555, 6.29), 0.268
LID, LID_CURVE = 0.40, -0.52          # relaxed upper lid: rests on the iris, for a calm and knowing look
LOW = -0.46                           # lower lid, just touching the iris


# A mouth is six numbers: open, w (half width), lift (how far the corners rise), purse (lips pushed
# forward), tongue, bite. These are the mouths of the still poses; talking uses modellab.lipsync.
MOUTHS = {"closed": (0.0, 0.335, 0.115, 0.0, 0.0, 0.0), "open": (0.80, 0.35, 0.12, 0.0, 0.1, 0.0), "worried": (0.62, 0.25, -0.05, 0.3, 0.0, 0.0)}
LIP, GAP = 5.725, 0.235


def lips(x, m):
    """Heights of the upper and lower lip edge at x."""
    op, w, lift = m[:3]
    t = np.minimum(np.abs(x) / w, 1.0)
    up = LIP + lift * t ** 2
    return up, up - op * GAP * np.sqrt(1 - t ** 2)


def muzzle_sdf(q, m):
    """The whole head without the mouth opening. q has x mirrored to be positive."""
    op, purse = m[0], m[3]
    drop = 0.15 * op
    d = sdf.ellipsoid(q, (0, 0.12, 6.50), (0.93, 0.88, 0.86))
    d = sdf.union(d, sdf.ellipsoid(q, (0, -0.02, 5.96), (0.97, 0.78, 0.53)), 0.30)
    d = sdf.union(d, sdf.cone(q, (0.58, 0.0, 5.94), (0.94, 0.10, 6.05), 0.40, 0.14), 0.20)
    for a, b, ra in () if not LOOK.cheeks else (((0.74, 0.04, 6.04), (1.16, 0.30, 6.16), 0.27), ((0.72, 0.04, 5.86), (1.05, 0.34, 5.87), 0.25), ((0.62, 0.02, 5.72), (0.88, 0.32, 5.62), 0.22)):
        d = sdf.union(d, sdf.cone(q, a, b, ra, 0.030), 0.075)                                 # sculpted cheek points
    d = sdf.union(d, sdf.ellipsoid(q, (0, -0.80 - 0.02 * purse, 5.92), (0.355 - 0.03 * purse, 0.58, 0.21)), 0.18)      # muzzle
    d = sdf.union(d, sdf.ellipsoid(q, (0.145 - 0.02 * purse, -1.19 - 0.02 * purse, 5.86), (0.205, 0.17, 0.14)), 0.09)  # lip pads
    d = sdf.union(d, sdf.ellipsoid(q, (0, -0.78 - 0.05 * purse, 5.60 - drop), (0.30 - 0.05 * purse, 0.38, 0.17)), 0.24)  # jaw
    return sdf.cut(d, sdf.ellipsoid(q, EYE + V(0, -0.20, 0), (0.33, 0.20, 0.30)), 0.12)       # eye sockets


def head_sdf(p, m=MOUTHS["closed"]):
    q = p.copy()
    q[..., 0] = np.abs(q[..., 0])
    d = muzzle_sdf(q, m)
    if m[0] > 0.02:
        up, lo = lips(q[..., 0], m)
        slot = np.maximum(np.maximum(q[..., 2] - up, lo - q[..., 2]), (q[..., 0] - m[1]) * 0.8)
        slot = np.maximum(slot, q[..., 1] + 0.72)                                            # how deep the mouth goes
        d = sdf.cut(d, slot, 0.030)
    return d


def fur_pattern(x, y, z):
    """Fur colour before the inside of the mouth is added. x is mirrored to be positive."""
    edge = 6.02 + 0.05 * smoothstep(0.3, 0.9, x) - 0.60 * smoothstep(0.10, 0.62, y) - 0.10 * smoothstep(0.98, 1.20, x)
    soft = lambda a, b=0.022: smoothstep(-b, b, a)[:, None]
    mix = lambda c, d, w: c + (d - c) * w
    bridge = smoothstep(0.20, 0.14, x) * smoothstep(-0.55, -0.70, y) * smoothstep(5.94, 6.00, z)
    base = np.tile(FUR, (len(x), 1))
    face = LOOK.face
    if face == "fox":
        return mix(base, PALE, soft(edge - z) * (1 - bridge[:, None]))
    muzzle = lambda rx, rz, z0: 1 - np.sqrt((x / rx) ** 2 + ((z - z0) / rz) ** 2 + (np.maximum(y + 0.45, 0) / 0.45) ** 2)
    if face == "mask":                                                  # raccoon: dark band over the eyes, pale above and below
        c = mix(base, PALE, soft(edge - 0.02 - z))
        up = 6.50 + 0.10 * smoothstep(0.1, 0.5, x) - 0.34 * smoothstep(0.55, 1.05, x)
        lo = 6.13 - 0.02 * x - 0.32 * smoothstep(0.45, 1.05, x)
        front = 1 - smoothstep(0.05, 0.35, y)
        c = mix(c, PALE, soft(0.115 - np.abs(z - up - 0.09)) * (front * smoothstep(0.07, 0.17, x))[:, None])
        c = mix(c, DARK, soft(np.minimum(up - z, z - lo)) * (front * smoothstep(0.05, 0.13, x))[:, None])
        return mix(c, DARK, soft(0.055 - x) * (front * smoothstep(6.02, 6.10, z) * smoothstep(7.1, 6.8, z))[:, None])
    if face == "tuxedo":                                                # black cat: white muzzle and a thin blaze
        c = mix(base, PALE, soft(muzzle(0.56, 0.44, 5.76), 0.05))
        return mix(c, PALE, soft(0.075 - 0.10 * (z - 6.05) - x, 0.014) * (smoothstep(-0.45, -0.60, y) * smoothstep(6.72, 6.55, z) * smoothstep(5.9, 6.0, z))[:, None])
    if face == "clouded":                                               # clouded leopard: dark-edged clouds, forehead spots, cheek lines
        c = mix(base, PALE, soft(edge - 0.03 - z, 0.05))
        c = mix(c, PALE, 0.8 * (smoothstep(0.13, 0.05, np.abs(z - 6.66)) * smoothstep(0.62, 0.35, np.abs(x - 0.36)) * smoothstep(-0.1, -0.35, y))[:, None])
        ink = np.zeros(len(x))
        for px, pz, rx, rz in ((0.09, 6.86, .030, .060), (0.25, 6.90, .036, .070), (0.43, 6.86, .036, .062), (0.15, 7.08, .036, .060), (0.36, 7.08, .042, .062)):
            ink = np.maximum(ink, smoothstep(1.25, 0.85, np.hypot((x - px) / rx, (z - pz) / rz)) * (y < 0.1))
        for z0, tip, slope in ((6.20, 0.66, -0.30), (5.98, 0.62, -0.22), (5.80, 0.70, -0.10)):          # lines from the eye and cheek
            w = 0.034 * np.clip((x - tip) / 0.18, 0, 1) ** 0.7
            ink = np.maximum(ink, smoothstep(0.012, -0.012, np.abs(z - z0 - slope * (x - tip)) - w) * (w > 0.004))
        q = np.stack([x * 1.0, y, z], -1) + 0.05 * np.stack([np.sin(9 * z), np.sin(8 * x + 5 * z), np.sin(8 * y)], -1)
        cloud = np.full(len(x), 9.0)
        for a in ((0.95, 0.42, 6.10), (0.86, 0.50, 6.62), (0.45, 0.80, 6.98), (0.40, 0.98, 6.40), (0.75, 0.80, 6.05), (0.0, 0.62, 7.30), (0.62, 0.20, 7.12), (0.0, 1.0, 6.75)):
            cloud = np.minimum(cloud, np.linalg.norm(q - np.array(a), axis=1))
        c = mix(c, FUR * 0.72, smoothstep(0.20, 0.17, cloud)[:, None])
        ink = np.maximum(ink, smoothstep(0.030, 0.018, np.abs(cloud - 0.20)))
        return mix(c, DARK, ink[:, None])
    if face == "buffalo":                                               # paler muzzle and brow patches
        c = mix(base, PALE, soft(muzzle(0.60, 0.42, 5.74), 0.12))
        return mix(c, DARK, 0.45 * smoothstep(6.9, 7.35, z)[:, None])
    c = mix(base, PALE, soft(edge - z, 0.10 if face == "plain" else 0.03))
    if face == "stripes":                                               # tiger: tapered bars on brow, cheeks, and crown
        bar = np.zeros(len(x))
        for z0, half, slope, end in ((6.86, 0.034, 0.10, 0.36), (7.00, 0.040, 0.16, 0.46), (7.15, 0.042, 0.22, 0.58)):
            w = half * np.sqrt(np.clip(1 - x / end, 0, 1))
            bar = np.maximum(bar, smoothstep(0.010, -0.010, np.abs(z - z0 - slope * x) - w) * (w > 0.004))
        for z0, tip in ((6.50, 0.70), (6.24, 0.74), (5.98, 0.80), (5.74, 0.76)):
            w = 0.050 * np.clip((x - tip) / 0.22, 0, 1) ** 0.7
            bar = np.maximum(bar, smoothstep(0.010, -0.010, np.abs(z - z0 - 0.16 * (x - tip) - 0.10 * np.maximum(y, 0)) - w) * (w > 0.004))
        for y0 in (0.35, 0.62, 0.89):
            w = 0.055 * np.clip((z - 6.2) / 0.4, 0, 1)
            bar = np.maximum(bar, smoothstep(0.012, -0.012, np.abs(y - y0 - 0.10 * x) - w) * (w > 0.004))
        c = mix(c, DARK, bar[:, None])
    return c


def makeup(c, x, y, z, m):
    """Blush on the cheekbones, eyeshadow round the eyes, and lipstick. Soft edges, as if blended by hand."""
    if LOOK.blush:
        k = 0.50 * np.exp(-((x - 0.66) / 0.17) ** 2 - ((z - 5.97 - 0.25 * (x - 0.66)) / 0.12) ** 2) * (y < 0.1)
        c = c + (lin(LOOK.blush) - c) * k[:, None]
    if LOOK.shadow:
        d = np.linalg.norm(np.stack([x, y, z], -1) - EYE - V(0.05, 0, 0.03), axis=1)
        k = 0.75 * smoothstep(EYE_R + 0.17, EYE_R + 0.05, d) * smoothstep(6.24, 6.36, z)
        c = c + (lin(LOOK.shadow) - c) * k[:, None]
    if LOOK.lipstick:
        up, lo = lips(x, m)
        t = np.clip(x / m[1], 0, 1)
        full = np.sqrt(np.clip(1 - t ** 2, 0, 1))
        band = np.maximum(smoothstep(0.012, -0.012, z - up - 0.045 * full) * (z >= up - 0.02), smoothstep(-0.014, 0.014, z - lo + 0.072 * full) * (z <= lo + 0.02))
        k = 0.92 * band * smoothstep(0.92, 0.66, t) * (y < -0.85)
        c = c + (lin(LOOK.lipstick) - c) * k[:, None]
    return c


def head_colour(p, m=MOUTHS["closed"]):
    """Fur colours, and dark red inside the mouth. Borders are soft."""
    x = np.abs(p[:, 0])
    c = makeup(fur_pattern(x, p[:, 1], p[:, 2]), x, p[:, 1], p[:, 2], m)
    if m[0] > 0.02:
        q = p.copy(); q[:, 0] = x
        k = smoothstep(0.024, 0.060, -muzzle_sdf(q, m))
        up, lo = lips(x, m)                       # the walls in the corners are shallow, but they are inside as well
        k = np.maximum(k, smoothstep(0.002, 0.016, np.minimum(up - p[:, 2], p[:, 2] - lo)) * (x < m[1]) * (p[:, 1] < -0.7))[:, None]
        c = c + (lin("#5E1414") - c) * k
    return c


def set_mouth(m):
    """Re-sculpt the head for one mouth. Any values between the listed shapes are valid."""
    m = tuple(float(a) for a in m)
    op, w, lift, purse, tongue, bite = m
    D = bpy.data.objects
    fn = lambda p: head_sdf(p, m)
    v, f = sdf.mesh(fn, (-1.36, -1.52, 5.08), (1.36, 1.12, 7.44), 0.026)
    swap(D["head"], v, f, sdf.normals(fn, v), head_colour(v, m))
    # Crease between closed lips
    n = 41
    x = np.linspace(-w, w, n)
    z = lips(x, m)[0]
    y = sdf.front_many(lambda p: muzzle_sdf(np.concatenate([np.abs(p[..., :1]), p[..., 1:]], -1), m), x, z)
    fade = float(np.clip(1 - op / 0.07, 0, 1))
    end = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 6, 0.2, 1)
    for q, a, b, c, e in zip(D["mouth_line"].data.splines[0].points, x, y, z, end):
        q.co, q.radius = (a, b - 0.001, c, 1), 0.0115 * float(e) * (0.80 + 0.20 * fade)      # stays as the edge of the upper lip
    for q, a in zip(D["lip_split"].data.splines[0].points, np.linspace(LIP + 0.015, 5.93, 8)):
        q.co = (0, float(sdf.front_many(lambda p: muzzle_sdf(np.concatenate([np.abs(p[..., :1]), p[..., 1:]], -1), m), np.zeros(1), np.full(1, a))[0]) - 0.001, a, 1)
    # Upper teeth: a smooth band just behind the upper lip
    tw = min(0.25, w * 0.74)
    tx = np.linspace(-tw, tw, 33)
    ty = sdf.front_many(lambda p: muzzle_sdf(np.concatenate([np.abs(p[..., :1]), p[..., 1:]], -1), m), tx, lips(tx, m)[0] + 0.02) + 0.155
    up = lips(tx, m)[0]
    rows = []
    for k, d in ((0.05, 0.0), (0.0, 0.0), (-0.034, 0.004), (-0.052, 0.014)):
        rows.append(np.c_[tx, ty + d, up + k + 0.02 * (np.abs(tx) / tw) ** 4 * (k < 0) - 0.012 * bite])
    g = [(i * 33 + j, i * 33 + j + 1, i * 33 + j + 34, i * 33 + j + 33) for i in range(3) for j in range(32)]
    swap(D["teeth"], np.concatenate(rows), g)
    show("teeth", (op > 0.30 or bite > 0.5) and w > 0.225)
    lo = LIP - op * GAP
    c, rr = np.array((0, -0.93, lo + 0.035 + 0.05 * tongue)), np.array((min(0.19, w * 0.62), 0.24, 0.062))
    u, a = np.meshgrid(np.linspace(0, 2 * math.pi, 28, endpoint=False), np.linspace(-1.5, 1.5, 14))
    t = np.stack([np.cos(a) * np.cos(u), np.cos(a) * np.sin(u), np.sin(a)], -1).reshape(-1, 3) * rr + c
    swap(D["tongue"], t, [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(13) for j in range(28)])
    show("tongue", op > 0.50 and w > 0.20)


def swap(o, v, f, normals=None, color=None):
    """Replace an object's mesh, keeping its material and place in the rig."""
    old = o.data
    me = bpy.data.meshes.new(old.name)
    f = np.asarray(f, np.int32)
    n, k = f.shape
    me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    me.loops.add(n * k); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n, dtype=np.int32) * k)
    me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    me.update(calc_edges=True)
    if color is not None:
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[color, np.ones(len(color))].astype(np.float32).ravel())
    if normals is not None:
        me.normals_split_custom_set_from_vertices(np.asarray(normals, float).tolist())
    for m in old.materials:
        me.materials.append(m)
    o.data = me
    bpy.data.meshes.remove(old)


def build_head(fox):
    tri = [(0, 0, 0), (1, 0, 0), (0, 0, 1)]
    for name, mat in (("head", "fur"), ("teeth", "teeth"), ("tongue", "tongue")):
        fox.tag("head", fox.mesh(name, tri, [(0, 1, 2)], mat))
    fox.tag("head", fox.tube("mouth_line", [(a, 0, 0) for a in np.linspace(0, 1, 41)], 0.01, "lipline"),
            fox.tube("lip_split", [(0, 0, a) for a in np.linspace(0, 1, 8)], 0.0085, "ink"))
    set_mouth(MOUTHS["closed"])

    nw = LOOK.nose_width

    def nose(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0])
        d = sdf.ellipsoid(q, (0, -1.34, 6.035), (0.150 * nw, 0.11, 0.066))
        d = sdf.union(d, sdf.ellipsoid(q, (0, -1.34, 5.97), (0.088 * nw, 0.10, 0.068)), 0.07)
        return sdf.cut(d, sdf.ellipsoid(q, (0.074 * nw, -1.44, 5.982), (0.031, 0.05, 0.026)), 0.02)
    fox.tag("head", sculpt(fox, "nose", nose, (-0.34, -1.54, 5.82), (0.34, -1.14, 6.18), 0.010, "nose"))
    build_fur(fox)
    build_eyes(fox, head_sdf)
    build_ears(fox)
    if LOOK.glasses:
        build_glasses(fox)
    if LOOK.hair:
        build_hair(fox)
    build_extras(fox)


def build_fur(fox, n=330000):
    """Fine, short, soft fur. It stops where the mouth moves the skin, leaving muzzle and jaw velvety."""
    v, f = sdf.mesh(head_sdf, (-1.36, -1.52, 5.08), (1.36, 1.12, 7.44), 0.03)
    p = sample_surface(v, f, n)
    move = np.max([np.abs(head_sdf(p, m) - head_sdf(p)) for m in (MOUTHS["open"], (1.0, 0.345, 0.115, 0, 0, 0), (1.0, 0.18, -0.01, 0.95, 0, 0))], 0)
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    muzzle = smoothstep(0.62, 0.40, x) * smoothstep(-0.62, -0.85, y) * smoothstep(6.12, 6.02, z)
    calm = (1 - smoothstep(0.0015, 0.010, move)) * (1 - muzzle)          # 0 where the skin moves
    q = np.c_[x, p[:, 1:]]
    keep = (RNG.random(n) < calm) & (calm > 0.03) & (np.linalg.norm(q - EYE, axis=1) > EYE_R + 0.045)
    if "beanie" in LOOK.extras:
        keep &= z < hat_line(y) - 0.10
    if "headband" in LOOK.extras:
        keep &= np.abs(z - band_line(y)) > 0.10
    p, x, y, z, calm = p[keep], x[keep], y[keep], z[keep], calm[keep]
    n = len(p)
    nr = sdf.normals(head_sdf, p)
    cheek = smoothstep(0.60, 1.0, x) * smoothstep(6.45, 6.15, z)
    back = smoothstep(0.1, 0.7, y)
    # Short fur on the three cheek points, where the surface curves too sharply for long strands
    near = np.min([np.linalg.norm(np.c_[x, y, z] - np.array(t), axis=1) for t in ((1.16, 0.30, 6.16), (1.05, 0.34, 5.87), (0.88, 0.32, 5.62))], 0)
    tips = 0.22 + 0.78 * smoothstep(0.06, 0.26, near) if LOOK.cheeks else 0.55
    L = (0.062 + 0.19 * cheek + 0.08 * back) * tips * (0.25 + 0.75 * calm) * RNG.uniform(0.75, 1.15, n)
    comb = p - V(0, -1.18, 6.02)
    comb /= np.linalg.norm(comb, axis=1, keepdims=True)
    comb = comb + cheek[:, None] * np.c_[np.sign(p[:, 0]) * 0.5, np.full(n, 0.7), np.full(n, 0.06)]
    c = head_colour(p + np.c_[np.zeros(n), np.zeros(n), RNG.normal(0, 0.012, n)].astype(np.float32)) * RNG.uniform(0.89, 1.09, (n, 1))
    fox.tag("head", fox.strands("fur_head", grow(p, nr, comb, L, 0.22 + 0.08 * cheek), 0.0036, c, "strand"))


def cap(c, r, axis, angle, n=28, rings=10):
    """Spherical cap around `axis` with the given half angle."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    a = np.cross(axis, (0, 0, 1)); a /= np.linalg.norm(a)
    b = np.cross(axis, a)
    v = [c + r * axis]
    for i in range(1, rings + 1):
        t = angle * i / rings
        for j in range(n):
            u = 2 * math.pi * j / n
            v.append(c + r * (math.cos(t) * axis + math.sin(t) * (math.cos(u) * a + math.sin(u) * b)))
    f = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for i in range(rings - 1):
        o = 1 + i * n
        f += [(o + j, o + n + j, o + n + (j + 1) % n, o + (j + 1) % n) for j in range(n)]
    return np.array(v), f


def lid_edge(level, curve=LID_CURVE, s=1):
    """Free edge of the upper lid: an almond that is highest just inside the middle and tilts up at the outer corner."""
    u = np.linspace(-1.75, 1.75, 40)
    return u, np.minimum(level + curve * ((u * s + 0.12) / 1.75) ** 2 + LOOK.tilt * u * s, 1.55)


def lid_shell(s, level, curve=LID_CURVE, low=LOW):
    """Upper lid down to `level` (radians above the eye's centre), or the lower lid if level is None."""
    c = EYE * V(s, 1, 1)
    u, edge = lid_edge(level, curve, s) if level is not None else (np.linspace(-1.75, 1.75, 40), low + 0.30 * (np.linspace(-1, 1, 40)) ** 2 + LOOK.tilt * np.linspace(-1.75, 1.75, 40) * s)
    end = 1.6 if level is not None else -1.5
    out = []
    for k in np.linspace(0, 1, 16):
        el = edge + (end - edge) * k
        out.append(c + (EYE_R + 0.014) * np.c_[np.sin(u) * np.cos(el), -np.cos(u) * np.cos(el), np.sin(el)])
    return np.concatenate(out)


def lash_line(s, level, curve=LID_CURVE):
    u, edge = lid_edge(level, curve, s)
    j, el = u[4:36], np.maximum(edge[4:36], LOW + 0.10 + 0.10 * u[4:36] ** 2)
    return EYE * V(s, 1, 1) + (EYE_R + 0.026) * np.c_[np.sin(j) * np.cos(el), -np.cos(j) * np.cos(el), np.sin(el)]


def set_lids(level=LID, blink=0.0, low=LOW):
    """Move the lids. blink: 0 leaves the upper lid at `level`, 1 closes the eyes. low: lower lid height."""
    lv = level + (-1.0 - level) * blink
    cv = LID_CURVE + (0.20 - LID_CURVE) * blink
    for s, tag in ((1, "L"), (-1, "R")):
        o = bpy.data.objects[f"lid_lower.{tag}"]
        o.data.vertices.foreach_set("co", lid_shell(s, None, low=low).astype(np.float32).ravel())
        o.data.update()
        o = bpy.data.objects[f"lid_upper.{tag}"]
        o.data.vertices.foreach_set("co", lid_shell(s, lv, cv).astype(np.float32).ravel())
        o.data.update()
        show(f"eye_glint.{tag}", blink < 0.5)
        show(f"eye_glint2.{tag}", blink < 0.5)
        for q, a in zip(bpy.data.objects[f"lash.{tag}"].data.splines[0].points, liner_line(s, lv, cv)):
            q.co = (*map(float, a), 1)
        if LOOK.lashes:
            p, c = lash_line(s, lv, cv), EYE * V(s, 1, 1)
            for i in range(5):
                a = p[15 + s * (6 + 2 * i) + (s < 0)]
                out = (a - c) / np.linalg.norm(a - c) + V(s * (0.35 + 0.12 * i), 0, 0.55 * (1 - 1.5 * blink))
                b = a + out * (0.060 + 0.010 * i)
                for q, k in zip(bpy.data.objects[f"flick{i}.{tag}"].data.splines[0].points, np.linspace(0, 1, 6)):
                    q.co = (*map(float, a + (b - a) * k + V(0, 0, 0.018 * k * k)), 1)


def iris_colour(n, rings):
    """Depth in the iris: a dark outer ring, fine rays, and light gathering low and near the pupil."""
    base = lin(LOOK.iris)
    out = [base]
    ray = 1 + 0.16 * np.sin(np.arange(n) * 2.4) * np.sin(np.arange(n) * 0.77 + 1)
    low = 0.5 + 0.5 * np.cos(np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / 2)          # 1 at one side
    for i in range(1, rings + 1):
        t = i / rings
        glow = 1.0 + 1.1 * math.exp(-((t - 0.56) / 0.16) ** 2) * (0.45 + 0.55 * low)
        ring = 1 - 0.86 * float(smoothstep(0.76, 0.98, t))
        out.append(base * (glow * ray * ring)[:, None])
    return np.clip(np.vstack(out), 0, 1)


def lid_colour(which):
    """Per point of a lid, from its free edge outward."""
    c = np.tile(FUR * 0.90, (640, 1))
    if LOOK.shadow and which == "upper":
        k = np.repeat(np.linspace(0, 1, 16), 40)[:, None]
        c = lin(LOOK.shadow) * (0.75 + 0.6 * k)
    if LOOK.face == "clouded" and which == "lower":
        c = 0.72 * c + 0.22 * PALE                 # close to the fur around it; a pale lid looks like a bag under the eye
    return c


def liner_line(s, level, curve):
    """The lash line, flicked up into a wing at the outer corner if the character wears one."""
    p = lash_line(s, level, curve)
    k = np.clip((np.linspace(-1, 1, 32) * s - 0.62) / 0.38, 0, 1)[:, None] ** 1.6
    return p + k * V(s * 0.115, -0.012, 0.105) * LOOK.wing


def build_eyes(fox, skin):
    for s, tag in ((1, "L"), (-1, "R")):
        c = EYE * V(s, 1, 1)
        gaze = V(-0.07 * s, -1, 0.0)
        fox.tag("head", fox.mesh(f"eye_white.{tag}", *cap(c, EYE_R, (0, -1, 0), math.pi * 0.98, 40, 30), "eye"))
        for nm, r, ang, mat, d in (("iris", EYE_R + .002, 0.62, "iris", gaze), ("pupil", EYE_R + .004, 0.29, "pupil", gaze),
                                   ("glint", EYE_R + .007, 0.085, "glint", gaze + V(0.20, 0, 0.17)), ("glint2", EYE_R + .007, 0.040, "glint", gaze + V(-0.20, 0, -0.20))):
            if nm == "iris":
                fox.tag("head", fox.mesh(f"eye_iris.{tag}", *cap(c, r, d, ang, 120, 30), mat, color=iris_colour(120, 30)))
            else:
                fox.tag("head", fox.mesh(f"eye_{nm}.{tag}", *cap(c, r, d, ang), mat))
        # Eyelids: thin shells just outside the eyeball, shaped by set_lids()
        grid = [(i * 40 + j, i * 40 + j + 1, i * 40 + j + 41, i * 40 + j + 40) for i in range(15) for j in range(39)]
        for nm in ("upper", "lower"):
            v = lid_shell(s, LID if nm == "upper" else None)
            lid = fox.mesh(f"lid_{nm}.{tag}", v, grid if nm == "upper" else [q[::-1] for q in grid], "fur", color=lid_colour(nm))
            m = lid.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = 0.018, 1
            fox.tag("head", lid)
        w = 0.55 + 0.45 * np.sin(np.linspace(0, math.pi, 32))
        fox.tag("head", fox.tube(f"lash.{tag}", lash_line(s, LID), 0.026 if LOOK.liner else 0.018, "liner" if LOOK.liner else "ink",
                                  taper=w if not LOOK.wing else (np.interp(np.linspace(-1, 1, 32) * s, [-1, -0.4, 0.5, 0.8, 1], [0.25, 0.7, 1.15, 0.9, 0.12]))))
        for i in range(5) if LOOK.lashes else ():
            fox.tag("head", fox.tube(f"flick{i}.{tag}", [(0, 0, k) for k in range(6)], 0.0095, "lash", taper=np.linspace(1, 0.15, 6)))
        taper = np.interp(np.linspace(0, 1, 24), [0, 0.04, 0.35, 0.8, 1], [0.80, 1.0, 1.0, 0.62, 0.12])
        fox.tag("head", fox.tube(f"brow.{tag}", [(s * a, 0, 6.6) for a in np.linspace(0.15, 0.72, 24)], 0.047, "brow", taper=taper))
    set_expression("neutral")


# Expressions: brow shapes (inner to outer end) for the character's left and right, how far the upper
# lid is open, the height of the lower lid, and gaze. Any mix between neutral and an expression is valid.
_calm = ((0.15, 6.632), (0.32, 6.690), (0.54, 6.700), (0.73, 6.595))
_up = ((0.16, 6.735), (0.34, 6.825), (0.55, 6.820), (0.72, 6.680))
_worry = ((0.15, 6.765), (0.30, 6.735), (0.50, 6.655), (0.70, 6.535))


def expressions(lid):
    """lid: how far the relaxed upper lid is open."""
    return {
        "neutral": (_calm, _calm, lid, LOW, (0, 0)),
        "curious": (_up, _calm, lid + 0.03, LOW, (0, 0)),
        "raised": (_up, _up, lid + 0.06, LOW, (0, 0)),
        "worry": (_worry, _worry, lid + 0.09, LOW, (0, 0)),
        "think": (_up, _calm, lid - 0.03, LOW + 0.05, (0.10, 0.16)),
        "joy": (_up, _up, lid - 0.11, LOW + 0.16, (0, 0)),
    }


EXPRESSIONS = expressions(LOOK.lid)


def set_expression(name, k=1.0, blink=0.0):
    """Move brows, lids, and gaze from neutral (k=0) to an expression (k=1)."""
    a, b = EXPRESSIONS["neutral"], EXPRESSIONS[name]
    mix = lambda p, q: np.asarray(p, float) * (1 - k) + np.asarray(q, float) * k
    for tag, s, pts in (("L", 1, mix(a[0], b[0])), ("R", -1, mix(a[1], b[1]))):
        q = spline([(s * u, 0, z) for u, z in pts], 24)
        y = sdf.front_many(head_sdf, q[:, 0], q[:, 2]) - 0.035
        for o, u, v, z in zip(bpy.data.objects[f"brow.{tag}"].data.splines[0].points, q[:, 0], y, q[:, 2]):
            o.co = (u, v, z, 1)
        gx, gz = mix(a[4], b[4])
        c = Vector(EYE * V(s, 1, 1))
        turn = Matrix.Rotation(gx * 1.6, 4, "Z") @ Matrix.Rotation(-gz * 1.6, 4, "X")
        for part in ("iris", "pupil", "glint", "glint2"):
            bpy.data.objects[f"eye_{part}.{tag}"].matrix_basis = Matrix.Translation(c) @ turn @ Matrix.Translation(-c)
    set_lids(float(mix(a[2], b[2])), blink, float(mix(a[3], b[3])))


EARS = {  # outline from base to tip: outer edge, inner edge, how far the ear reaches up, dark from this height
    "fox": ([(-1.00, 6.32), (-1.34, 6.62), (-1.54, 7.05), (-1.565, 7.42), (-1.47, 7.72)],
            [(-0.56, 6.32), (-0.50, 6.75), (-0.64, 7.10), (-0.99, 7.42), (-1.30, 7.63), (-1.47, 7.72)], 1.40, 7.20),
    "cat": ([(-1.00, 6.50), (-1.17, 6.80), (-1.25, 7.15), (-1.24, 7.45), (-1.17, 7.64)],
            [(-0.34, 6.50), (-0.36, 6.90), (-0.55, 7.20), (-0.85, 7.46), (-1.17, 7.64)], 1.14, 9.0),
    "tall_round": ([(-1.02, 6.60), (-1.30, 6.84), (-1.46, 7.14), (-1.40, 7.46), (-1.22, 7.64), (-1.04, 7.69)],
                   [(-0.52, 6.60), (-0.54, 7.02), (-0.60, 7.36), (-0.74, 7.58), (-0.89, 7.675), (-1.04, 7.69)], 1.09, 9.0),
    "round": ([(-1.00, 6.42), (-1.24, 6.62), (-1.38, 6.90), (-1.33, 7.18), (-1.17, 7.34), (-1.00, 7.38)],
              [(-0.50, 6.42), (-0.52, 6.80), (-0.58, 7.10), (-0.72, 7.29), (-0.86, 7.365), (-1.00, 7.38)], 0.96, 9.0),
}


def leaf(fox, name, path, wide, colours, s, thick=0.05, inner=0.62, fur=0.07, count=30000):
    """A flat, floppy ear along a path: broad side to the front, with a paler inside."""
    k, n = 60, 40
    p = spline(np.array(path) * V(s, 1, 1), k)
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    side = np.cross(t, V(0, 1, 0)); side /= np.linalg.norm(side, axis=1, keepdims=True)
    out = np.cross(side, t)
    out *= -np.sign(out[:, 1:2])                                       # faces the camera
    u = np.linspace(0, 1, k)
    w = np.maximum(np.interp(u, *zip(*wide)), 0.004)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    cup = 0.45 * thick * (1 - np.abs(np.cos(a))) * (np.sin(a) > 0)      # slightly hollow in front
    ring = lambda c, sn, g: p[:, None] + (w[:, None] * c)[..., None] * side[:, None] + ((thick * np.minimum(w / 0.12, 1))[:, None] * sn - g)[..., None] * out[:, None]
    v = ring(np.cos(a)[None], np.sin(a)[None], cup[None])
    back, front = colours
    inside = (smoothstep(inner + 0.08, inner - 0.08, np.abs(np.cos(a))) * (np.sin(a) > 0))[None, :, None] * (smoothstep(0.04, 0.16, u) * smoothstep(1.0, 0.90, u))[:, None, None]
    col = back + (front - back) * inside
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    fox.tag("head", fox.mesh(name, v.reshape(-1, 3), f, "fur", color=col.reshape(-1, 3)))
    i, j = RNG.integers(0, k - 1, count), RNG.integers(0, n, count)
    x, y = RNG.random((count, 1)), RNG.random((count, 1))
    at = lambda q: (1 - x) * ((1 - y) * q[i, j] + y * q[i, (j + 1) % n]) + x * ((1 - y) * q[i + 1, j] + y * q[i + 1, (j + 1) % n])
    nr = np.cos(a)[j][:, None] * side[i] + np.sin(a)[j][:, None] * out[i]
    fox.tag("head", fox.strands("fur_" + name, grow(at(v), nr, t[i], fur * RNG.uniform(0.75, 1.15, count), 0.18), 0.0034,
                                at(col) * RNG.uniform(0.94, 1.06, (count, 1)), "strand"))


def build_ears(fox):
    if LOOK.ears == "lop":
        for s, tag in ((-1, "R"), (1, "L")):
            leaf(fox, f"ear.{tag}", [(0.42, 0.22, 7.05), (0.72, 0.14, 7.40), (1.12, 0.06, 7.36), (1.36, 0.00, 6.88), (1.42, -0.06, 6.28), (1.36, -0.12, 5.66), (1.28, -0.14, 5.34)],
                 ((0, .16), (.15, .20), (.40, .25), (.70, .31), (.88, .24), (.96, .13), (1, 0)), (FUR, DARK), s, thick=0.075, fur=0.085)
        return
    if LOOK.ears == "buffalo":
        for s, tag in ((-1, "R"), (1, "L")):
            leaf(fox, f"ear.{tag}", [(0.74, 0.20, 6.62), (1.05, 0.14, 6.66), (1.42, 0.06, 6.56), (1.72, 0.0, 6.34)],
                 ((0, .10), (.25, .19), (.55, .22), (.82, .14), (1, 0)), (FUR, PALE * 0.8), s, thick=0.06, fur=0.10)
            # Horns: out, then up and back in a crescent, with soft growth rings
            k, n = 80, 28
            p = spline(np.array([(0.46, 0.16, 7.02), (0.80, 0.18, 7.16), (1.18, 0.20, 7.22), (1.50, 0.22, 7.42), (1.58, 0.24, 7.72), (1.44, 0.24, 7.98)]) * V(s, 1, 1), k)
            _, a, b = frames(p)
            u, w = np.linspace(0, 1, k), np.linspace(0, 2 * math.pi, n, endpoint=False)
            rr = np.interp(u, [0, .2, .6, .9, 1], [.165, .160, .115, .048, .008]) * (1 + 0.045 * np.sin(u * 60) * (u < 0.7))
            v = p[:, None] + rr[:, None, None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])
            c = lin("#8D7A66") + (lin("#2B2422") - lin("#8D7A66")) * smoothstep(0.35, 0.95, u)[:, None]
            f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
            fox.tag("head", fox.mesh(f"horn.{tag}", v.reshape(-1, 3), f, "horn", color=np.repeat(c, n, 0)))
        return
    build_upright_ears(fox, *EARS[LOOK.ears])


def build_upright_ears(fox, outline_out, outline_in, height, tip):
    """Cupped ears, built in rows from base to tip so the surface has no seam."""
    base, top = outline_out[0][1], outline_out[-1][1]
    z = np.linspace(0, 1, 70) ** 0.85 * height + base
    if "round" in LOOK.ears:
        z = top - (top - base) * (1 - np.linspace(0, 1, 70)) ** 2      # more rows where the top curves over
    outer, inner = spline(outline_out, 200), spline(outline_in, 200)
    xo, xi = (np.interp(z, q[:, 1], q[:, 0]) * 0.90 + 0.02 * (z - 6.4) for q in (outer, inner))
    n = 44
    t = np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))                  # -1 outer edge, 1 inner edge
    X = (xo + xi)[:, None] / 2 + (xi - xo)[:, None] / 2 * t
    Z = np.repeat(z[:, None], n, 1)
    deep = np.minimum((xi - xo) / 0.55, 1)[:, None] * (1 - t ** 2)
    rim = FUR + (DARK - FUR) * smoothstep(tip, tip + 0.24, Z)[..., None]
    inside = (smoothstep(0.90, 0.76, np.abs(t))[None] * smoothstep(top - 0.04, top - 0.22, Z) * smoothstep(base + 0.23, base + 0.48, Z))[..., None]
    for s, tag in ((-1, "R"), (1, "L")):
        for side, k in (("back", 0.46), ("front", 0.30)):
            Y = 0.24 + 0.05 * (Z - 6.4) + 0.55 * (np.abs(X) - 0.95) + deep * k * (0.35 + 0.65 * smoothstep(top - 0.02, base + 0.38, Z))
            col = rim if side == "back" else rim + (PALE * (0.97 - 0.20 * deep[..., None]) - rim) * inside
            v = np.stack([-s * X, Y, Z], -1).reshape(-1, 3)
            f = [(a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b) for a in range(69) for b in range(n - 1)]
            if (side == "front") == (s < 0):
                f = [q[::-1] for q in f]
            fox.tag("head", fox.mesh(f"ear_{side}.{tag}", v, f, "fur", color=col.reshape(-1, 3)))
            m = 26000
            a, b = RNG.uniform(0, 68.99, m), RNG.uniform(0, n - 1.01, m)
            i, j = a.astype(int), b.astype(int)
            u, w = (a - i)[:, None], (b - j)[:, None]
            g, h = v.reshape(70, n, 3), col.reshape(70, n, 3)
            at = lambda q: (1 - u) * ((1 - w) * q[i, j] + w * q[i, j + 1]) + u * ((1 - w) * q[i + 1, j] + w * q[i + 1, j + 1])
            nrm = np.cross(g[i + 1, j] - g[i, j], g[i, j + 1] - g[i, j])
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            nrm *= np.sign(nrm[:, 1:2]) * (1 if side == "back" else -1)
            tuft = (side == "front") * smoothstep(0.2, 1.0, t[j]) * smoothstep(top - 0.27, base + 0.58, at(g)[:, 2])      # longer from the inner edge
            comb = np.tile(V(s * 0.25, 0, 1.0), (m, 1)) + tuft[:, None] * V(s * 0.9, 0, -0.3)
            L = (0.075 + 0.17 * tuft) * RNG.uniform(0.75, 1.15, m)
            fox.tag("head", fox.strands(f"fur_ear_{side}.{tag}", grow(at(g), nrm, comb, L, 0.18), 0.0034, at(h) * RNG.uniform(0.94, 1.06, (m, 1)), "strand"))


def build_glasses(fox):
    y = -1.00
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    for s, tag in ((1, "L"), (-1, "R")):
        e = 2 / 2.45 if LOOK.glasses == "square" else 1.0
        wide, tall = (0.300, 0.232) if LOOK.glasses == "square" else (0.292, 0.282)
        x = 0.425 + wide * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * (1 + 0.05 * np.sin(t))
        z = 6.285 + tall * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e
        yy = y + 0.16 * np.clip((x - 0.3) / 0.45, 0, 1) ** 2
        thick = 1 + 0.35 * np.clip(np.sin(t), 0, 1)
        fox.tag("head", fox.tube(f"rim.{tag}", np.c_[s * x, yy, z], 0.0175, "frame", closed=True, taper=thick))
        arm = spline([(s * 0.72, y + 0.14, 6.37), (s * 0.84, y + 0.22, 6.385), (s * 0.965, -0.35, 6.39), (s * 0.97, 0.12, 6.35)], 24)
        fox.tag("head", fox.tube(f"temple.{tag}", arm, 0.019, "frame"))
    b = spline([(-0.135, y, 6.33), (-0.07, y - 0.03, 6.375), (0.07, y - 0.03, 6.375), (0.135, y, 6.33)], 16)
    fox.tag("head", fox.tube("bridge", b, 0.020, "frame"))


def build_hair(fox):
    if LOOK.hair_style == "tuft":                # a short forelock that falls over the forehead
        locks = [([(0.22 * x, 0.30, 7.22), (0.26 * x, 0.00, 7.38 - 0.03 * abs(x)), (0.32 * x + 0.03, -0.34, 7.30 - 0.05 * abs(x)), (0.40 * x + 0.08, -0.62, 7.08 - 0.02 * abs(x)),
                   (0.46 * x + 0.10, -0.74, 6.88 + 0.08 * abs(x))], 0.15, 0.55) for x in (-1.0, -0.55, 0.55, 1.0, 0.0)]
    elif LOOK.hair_style == "bob":
        locks = bob()
    else:
        locks = quiff()
    make_hair(fox, locks, LOOK.hair_style != "tuft")


def bob():
    """Sleek long bob: side parting, a swoop over the forehead, ends turned in at the jaw."""
    locks = []
    for s, reach in ((1, 0.62), (-1, 1.0)):
        for i, y in enumerate(np.linspace(-0.36, 0.92, 9)):
            a = 1 - 0.30 * smoothstep(0.35, 1.0, y)
            top = 7.40 - 0.25 * max(y - 0.35, 0)
            locks.append(([(0.26, y * 0.75 - 0.05, top - 0.06), (0.26 + s * 0.34 * reach, y * 0.85 - 0.10, top - 0.01), (s * 0.90 * a, y - 0.03, 6.98), (s * 1.13 * a, y + 0.02, 6.50),
                           (s * 1.18 * a, y + 0.02, 6.05), (s * 1.17 * a, y - 0.03, 5.66), (s * 1.00 * a, y - 0.08, 5.40)], 0.205 - 0.02 * (i % 2), 0.55))
    for d in (0.0, 0.09, 0.18):                      # the swoop
        locks.append(([(0.36, -0.40 + d, 7.18), (0.16, -0.62 + d, 7.29), (-0.18, -0.68 + d, 7.22 + d * 0.3), (-0.55, -0.62 + d, 7.02 + d * 0.4), (-0.88, -0.46 + d, 6.70 + d * 0.5),
                       (-1.08, -0.36 + d, 6.30), (-1.13, -0.34 + d, 5.92)], 0.14, 0.6))
    for x in np.linspace(-0.9, 0.9, 6):              # back
        locks.append(([(0.3 * x + 0.1, 0.20, 7.42), (0.6 * x, 0.80, 7.12), (0.85 * x, 1.08 - 0.12 * abs(x), 6.55), (0.88 * x, 1.12 - 0.14 * abs(x), 5.95), (0.80 * x, 0.98, 5.48)], 0.27, 0.5))
    return locks


def quiff():
    locks = []
    # Quiff: roots along the parting on the character's left, sweeping up and over to the right.
    for i, u in enumerate(np.linspace(0, 1, 6)):
        x0, y0 = 0.62 - 0.34 * u, -0.62 + 1.05 * u
        z0 = 7.02 + 0.14 * math.sin(math.pi * u)
        rise = 0.23 - 0.05 * u
        locks.append(([(x0 - 0.02, y0 + 0.30, z0 - 0.22), (x0 - 0.06, y0 + 0.02 - 0.14 * (1 - u), z0 + 0.6 * rise), (x0 - 0.22, y0 - 0.16 * (1 - u), z0 + rise + 0.03),
                       (x0 - 0.55, y0 - 0.22 * (1 - u), z0 + rise + 0.09), (-0.45 - 0.10 * u, y0 - 0.10 * (1 - u), z0 + 0.13),
                       (-0.86 - 0.05 * u, y0 + 0.02, z0 - 0.16 + 0.10 * u), (-1.12 + 0.05 * u, y0 + 0.10, z0 - 0.14 + 0.10 * u)],
                      0.235 - 0.03 * (i % 2), 0.62))
    # Lower swoop that frames the forehead and flicks out at the end
    for d in (0.0, 0.10, 0.20):
        locks.append(([(0.50, -0.36 + d, 6.96), (0.34, -0.66 + d, 7.16), (0.04, -0.84 + d, 7.26 + d * 0.4), (-0.32, -0.86 + d, 7.12 + d * 0.4),
                       (-0.66, -0.78 + d, 6.88 + d * 0.5), (-0.95, -0.62 + d, 6.80 + d * 0.5), (-1.16, -0.52 + d, 6.98 + d * 0.4)],
                      0.155, 0.7))
    # Short side on the character's left, tucked behind the glasses
    for i in range(5):
        y0 = -0.50 + 0.17 * i
        locks.append(([(0.50, y0 - 0.05, 7.08), (0.80, y0 + 0.03, 6.98), (0.97, y0 + 0.20, 6.82), (1.02, y0 + 0.46, 6.70)], 0.13, 0.5))
        locks.append(([(-0.55, y0 + 0.05, 7.04), (-0.82, y0 + 0.13, 6.94), (-0.98, y0 + 0.30, 6.80), (-1.02, y0 + 0.52, 6.68)], 0.13, 0.5))
    # Back: from the crown down to a point at the nape
    for x in np.linspace(-1, 1, 8):
        a = abs(x)
        locks.append(([(0.30 * x, 0.02, 7.28 - 0.05 * a), (0.72 * x, 0.66, 7.20 - 0.12 * a), (0.92 * x, 1.02 - 0.22 * a, 6.72),
                       (0.84 * x, 1.12 - 0.26 * a, 6.25), (0.55 * x, 1.02 - 0.16 * a, 5.92 + 0.18 * a), (0.34 * x, 0.94, 5.70 + 0.30 * a)],
                      0.29, 0.55))
    for x in np.linspace(-0.8, 0.8, 4):
        locks.append(([(0.25 * x - 0.1, -0.25, 7.30), (0.50 * x, 0.30, 7.44), (0.80 * x, 0.82, 7.14), (0.90 * x, 1.10 - 0.14 * abs(x), 6.70), (0.80 * x, 1.14 - 0.18 * abs(x), 6.25), (0.42 * x, 1.00, 5.86 + 0.2 * abs(x))], 0.28, 0.5))
    # Fit the slimmer, higher skull
    return [([(x * 0.92, y, z + 0.09) for x, y, z in g], r, f) for g, r, f in locks]


def make_hair(fox, locks, scalp_too):
    v, f = [], []
    n, k = 20, 30
    for g, rad, flat in locks:
        path = spline(g, k); _, aa, bb = frames(path)
        prof = np.interp(np.linspace(0, 1, k), [0, 0.18, 0.5, 0.8, 1], [0.25, 0.85, 1.0, 0.66, 0.10]) * rad
        w = np.linspace(0, 2 * math.pi, n, endpoint=False)
        ring = path[:, None] + prof[:, None, None] * (np.cos(w)[None, :, None] * aa[:, None] + flat * np.sin(w)[None, :, None] * bb[:, None])
        o = sum(len(q) for q in v)
        v.append(ring.reshape(-1, 3))
        f += [(o + i * n + j, o + i * n + (j + 1) % n, o + (i + 1) * n + (j + 1) % n, o + (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
        f += [tuple(o + j for j in range(n))[::-1], tuple(o + (k - 1) * n + j for j in range(n))]

    def scalp(p):
        d = sdf.ellipsoid(p, (0, 0.20, 6.66), (0.90, 0.85, 0.74))
        return np.maximum(d, -(p[..., 2] - (6.98 - 1.35 * smoothstep(-0.55, 0.55, p[..., 1]))))
    sv, sf = sdf.mesh(scalp, (-1.1, -0.8, 5.5), (1.1, 1.2, 7.6), 0.04) if scalp_too else (np.zeros((0, 3)), np.zeros((0, 3), int))
    o = sum(len(q) for q in v)
    pts, col = [], []
    for g, rad, flat in locks:
        m, k2 = int(26000 * rad), 18
        path = spline(g, k2); _, aa, bb = frames(path)
        st = np.linspace(0, 1, k2)
        prof = np.interp(st, [0, 0.18, 0.5, 0.8, 1], [0.25, 0.85, 1.0, 0.66, 0.10]) * rad * 1.015
        w = RNG.uniform(0, 2 * math.pi, m)[:, None] + RNG.normal(0, 0.10, (m, 1)) * st       # a slight drift keeps it natural
        q = path[None] + prof[None, :, None] * (np.cos(w)[..., None] * aa[None] + flat * np.sin(w)[..., None] * bb[None])
        pts.append(q + RNG.normal(0, 0.004, (m, 1, 3)))
        col.append(lin(LOOK.hair) * RNG.uniform(0.95, 1.06) * RNG.uniform(0.76, 1.24, (m, 1)))
    fox.tag("head", fox.strands("hair_strands", np.concatenate(pts), 0.0036, np.concatenate(col), "hair_strand", tip=0.4))
    hair = fox.mesh("hair", np.concatenate(v + [sv]), f + [tuple(q) for q in sf + o], "hair")
    # Fuse the locks into one sculpted piece with soft grooves between them
    m = hair.modifiers.new("fuse", "REMESH"); m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", 0.018, True
    m = hair.modifiers.new("soft", "SMOOTH"); m.factor, m.iterations = 0.5, 28
    bake(hair)
    fox.tag("head", hair)


hat_line = lambda y: 6.99 - 0.62 * smoothstep(-0.45, 0.75, y)
band_line = lambda y: 6.93 - 0.30 * smoothstep(-0.45, 0.75, y)


def build_extras(fox):
    """Accessories, shaped from the head itself so they always fit."""
    lo, hi = (-1.3, -1.1, 5.9), (1.3, 1.3, 7.8)
    near = lambda p, d: head_sdf(p) - d
    if "beanie" in LOOK.extras:
        rib = lambda p, a: a * np.cos(np.arctan2(p[..., 0], -p[..., 1] + 0.12) * 46)
        cap_ = lambda p: np.maximum(near(p, 0.085 + 0.05 * smoothstep(7.1, 7.4, p[..., 2])) + rib(p, 0.006), hat_line(p[..., 1]) - p[..., 2])
        cuff = lambda p: np.maximum(near(p, 0.135) + rib(p, 0.009), np.abs(p[..., 2] - hat_line(p[..., 1]) - 0.06) - 0.115)
        fox.tag("head", sculpt(fox, "beanie", lambda p: sdf.union(cap_(p), cuff(p), 0.03), lo, hi, 0.022, "accent"))
    if "headband" in LOOK.extras:
        fox.tag("head", sculpt(fox, "headband", lambda p: np.maximum(near(p, 0.055), np.abs(p[..., 2] - band_line(p[..., 1])) - 0.085), lo, hi, 0.022, "accent"))
    if "headphones" in LOOK.extras:
        arc = [(1.13 * math.cos(q), 0.30, 6.50 + 1.10 * math.sin(q)) for q in np.linspace(0.04, math.pi - 0.04, 50)]
        fox.tag("head", fox.tube("phones_band", arc, 0.062, "dark"))
        for s, tag in ((1, "L"), (-1, "R")):
            for nm, x, w, rr, mat in (("pad", 1.01, 0.10, 0.27, "dark"), ("cup", 1.13, 0.085, 0.25, "gloss"), ("cap", 1.21, 0.035, 0.15, "dark")):
                fn = lambda p: sdf.ellipsoid(p, (s * x, 0.16, 6.38), (w, rr, rr * 1.12))
                fox.tag("head", sculpt(fox, f"phones_{nm}.{tag}", fn, (s * x - 0.2, -0.3, 5.9), (s * x + 0.2, 0.6, 6.9), 0.018, mat))
    if "flower" in LOOK.extras:
        c = V(-0.50, -0.42, 7.18)
        for k in range(5):
            a = 2 * math.pi * k / 5
            q = c + 0.12 * V(math.cos(a), -0.25, math.sin(a))
            fox.tag("head", sculpt(fox, f"petal{k}", lambda p, q=q: sdf.ellipsoid(p, q, (0.088, 0.045, 0.088)), q - 0.15, q + 0.15, 0.012, "teeth"))
        q = c + V(0, -0.07, 0)
        fox.tag("head", sculpt(fox, "flower_heart", lambda p: sdf.ellipsoid(p, q, (0.055, 0.045, 0.055)), q - 0.1, q + 0.1, 0.01, "pin"))
    if "whiskers" in LOOK.extras:
        for s, tag in ((1, "L"), (-1, "R")):
            for k, (z, dz) in enumerate(((5.93, 0.13), (5.86, 0.02), (5.80, -0.09))):
                y = sdf.front(head_sdf, 0.27, z)
                w = spline([(s * 0.26, y + 0.01, z), (s * 0.55, y - 0.02, z + 0.5 * dz + 0.03), (s * 0.92, y + 0.16, z + dz)], 16)
                fox.tag("head", fox.tube(f"whisker{k}.{tag}", w, 0.0075, "whisker", taper=np.linspace(1, 0.25, 16)))
    if "hoops" in LOOK.extras:
        for s, tag in ((1, "L"), (-1, "R")):
            c = V(s * 1.20, -0.42, 5.72)
            ring = [c + 0.185 * V(math.cos(a) * 0.95, -0.25 * math.cos(a) * s, math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
            fox.tag("head", fox.tube(f"hoop.{tag}", ring, 0.024, "hoop", closed=True))


def build_scarf(fox):
    """The checked khăn rằn: two wraps round the neck and two ends hanging down in front."""
    def cloth(name, u, v, pts, thick=0.03):
        """u, v: position along and across the cloth, for the check pattern."""
        k, n = pts.shape[:2]
        line = lambda q, w: (np.abs((q % 1) - 0.5) < w).astype(float)
        a, b = line(u, 0.24), line(v, 0.24)
        c = lin("#F3EBDD") + (lin(LOOK.accent) - lin("#F3EBDD")) * np.clip(0.5 * a + 0.5 * b, 0, 1)[..., None]
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(k - 1) for j in range(n - 1)]
        o = fox.mesh(name, pts.reshape(-1, 3), f, "scarf", color=c.reshape(-1, 3))
        m = o.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = thick, 0
        fox.tag("chest", o)
    a = np.linspace(math.pi, 3 * math.pi, 400)          # the ends meet at the back
    for q, (z0, rr, h, tilt) in enumerate(((5.42, 0.560, 0.165, 0.05), (5.24, 0.700, 0.175, 0.10))):
        w = np.linspace(-1, 1, 40)
        bulge = 0.075 * np.sqrt(1 - 0.9 * w ** 2) + 0.012 * np.sin(5 * w)
        r = rr + 0.10 * np.abs(np.sin(a))[:, None] * (1 + q) * 0.8 + bulge[None] + 0.012 * np.sin(a * 7 + q)[:, None] * w[None]
        z = z0 + h * w[None] - tilt * np.cos(a)[:, None] - 0.02 * np.sin(3 * a + q)[:, None]
        pts = np.stack([r * np.sin(a)[:, None], 0.02 - r * 0.93 * np.cos(a)[:, None], z], -1)
        cloth(f"scarf_wrap{q}", np.repeat((a * 5)[:, None], 40, 1), np.repeat(w[None] * 1.5, 400, 0), pts)
    for q, (x0, x1, low) in enumerate(((0.10, 0.22, 3.85), (-0.12, -0.24, 4.15))):
        z, w = np.linspace(5.02, low, 180), np.linspace(-1, 1, 60)
        t = np.linspace(0, 1, 180)
        x = (x0 + (x1 - x0) * t)[:, None] + (0.10 + 0.085 * smoothstep(0, 0.5, t))[:, None] * w[None]
        y = torso(np.clip(x, -0.8, 0.8), np.repeat(z[:, None], 60, 1), 0.02)[..., 1]
        y = y - 0.05 - 0.16 * np.exp(-t * 9)[:, None] - 0.018 * np.cos(w * 7 + 2 * t[:, None]) - 0.03 * q
        cloth(f"scarf_end{q}", np.repeat((t * (5.02 - low) * 5.2)[:, None], 60, 1), np.repeat(w[None] * 1.5, 180, 0), np.stack([x, y, np.repeat(z[:, None], 60, 1)], -1))


def bake(o):
    """Apply all modifiers of an object."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    old = o.data
    o.modifiers.clear()
    o.data = me
    bpy.data.meshes.remove(old)


# ------------------------------------------------------------------ clothes

Z = np.array([2.62, 2.9, 3.4, 4.0, 4.5, 4.9, 5.1, 5.25, 5.36, 5.44])
A = np.array([0.90, 0.86, 0.77, 0.83, 0.96, 1.04, 0.92, 0.64, 0.46, 0.38])
B = np.array([0.66, 0.62, 0.56, 0.59, 0.61, 0.55, 0.48, 0.43, 0.39, 0.36])
EXP = 2.35


def torso(x_or_t, z, off=0.0, by_x=True):
    """Point on the torso surface. by_x: front point at a given x; otherwise at angle t (0 = front)."""
    a, b = np.interp(z, Z, A) + off, np.interp(z, Z, B) + off
    if by_x:
        t = np.arcsin(np.clip(np.sign(x_or_t) * np.abs(x_or_t / a) ** (EXP / 2), -1, 1))
    else:
        t = x_or_t
    s, c = np.sin(t), np.cos(t)
    return np.stack([a * np.sign(s) * np.abs(s) ** (2 / EXP), 0.0 - b * np.sign(c) * np.abs(c) ** (2 / EXP), z + 0 * s], -1)


def edge_angle(x, z, off):
    a = np.interp(z, Z, A) + off
    return math.asin(min(1, (abs(x) / a) ** (EXP / 2)))


def shell(fox, name, zs, open_x, off, mat, thick=0.05, nt=90, hem=None):
    """Cloth wrapped around the torso with a front opening of half width open_x(z)."""
    v = []
    for z in zs:
        t0 = edge_angle(open_x(z), z, off) if open_x else 0.0
        t = np.linspace(t0, 2 * math.pi - t0, nt)
        zz = z + (hem(t) if hem is not None and z == zs[0] else 0)
        v.append(torso(t, zz * np.ones(nt), off, by_x=False))
    v = np.concatenate(v)
    f = [(i * nt + j, i * nt + j + 1, (i + 1) * nt + j + 1, (i + 1) * nt + j) for i in range(len(zs) - 1) for j in range(nt - 1)]
    if open_x is None:                       # a closed garment: join the two ends so no seam shows
        k = np.arange(len(v)); k[nt - 1::nt] = np.arange(0, len(v), nt)
        f = [tuple(k[list(q)]) for q in f]
    o = fox.mesh(name, v, f, mat)
    m = o.modifiers.new("thickness", "SOLIDIFY"); m.thickness, m.offset = thick, 1
    b = o.modifiers.new("soft", "BEVEL"); b.width, b.segments, b.limit_method = 0.015, 2, "ANGLE"
    return o


def patch(fox, name, outline, off, mat, thick=0.035, n=14):
    """Flat cloth piece lying on the front of the torso. outline: left and right x per z row."""
    v = []
    for z, xl, xr, lift in outline:
        for x in np.linspace(xl, xr, n):
            v.append(torso(np.float64(x), np.float64(z), off + lift))
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(outline) - 1) for j in range(n - 1)]
    o = fox.mesh(name, v, f, mat)
    m = o.modifiers.new("thickness", "SOLIDIFY"); m.thickness, m.offset = thick, 0
    b = o.modifiers.new("soft", "BEVEL"); b.width, b.segments, b.limit_method = 0.012, 2, "ANGLE"
    return o


def disc(fox, name, c, nrm, r, mat, h=0.035):
    nrm = np.asarray(nrm, float) / np.linalg.norm(nrm)
    a = np.cross(nrm, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(nrm, a)
    prof = [(0.0, 0.75), (0.55, 0.75), (0.68, 1.0), (0.88, 1.0), (1.0, 0.6), (1.0, 0.0)]
    n, v = 24, []
    for rr, hh in prof:
        for j in range(n):
            u = 2 * math.pi * j / n
            v.append(c + r * rr * (math.cos(u) * a + math.sin(u) * b) + nrm * h * hh)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)]
    return fox.mesh(name, v, f, mat)


def build_torso(fox):
    """Tech founder: open blazer over a light turtleneck. No tie, waistcoat, or belt. Other outfits are in outfits.py."""
    fox.tag("head", fox.mesh("neck", *sdf.mesh(lambda p: sdf.cone(p, (0, 0.05, 4.9), (0, 0.08, 5.9), 0.29, 0.36),
                                              (-0.5, -0.5, 4.5), (0.5, 0.5, 6.3), 0.05), "neck"))
    if LOOK.outfit != "blazer":
        import outfits
        fox.sleeve = outfits.dress(fox)
        return
    fox.sleeve = None
    opening = lambda z: float(np.interp(z, [2.62, 2.74, 2.95, 3.4, 4.0, 4.6, 5.0, 5.3], [0.66, 0.54, 0.47, 0.42, 0.40, 0.41, 0.36, 0.30]))
    zs = np.concatenate([np.linspace(2.62, 3.0, 9), np.linspace(3.08, 5.34, 40)])
    t = "chest"
    fox.tag(t, shell(fox, "blazer", zs, opening, 0.0, "navy", 0.055))
    # Turtleneck: body, then a folded collar
    fox.tag(t, shell(fox, "turtleneck", np.linspace(2.66, 5.36, 44), None, -0.075, "knit", 0.03))
    # inner neck, up and over the top, then the turned-down outer layer with a thick lower edge
    prof = [(5.44, .325), (5.56, .335), (5.60, .362), (5.595, .392), (5.55, .415), (5.44, .430), (5.33, .442), (5.265, .448), (5.245, .432), (5.26, .405)]
    n, v = 240, []
    for z, rr in prof:
        for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
            rib = 0.0075 * math.cos(a * 40) * (rr > .40)
            v.append(((rr + rib) * math.sin(a), 0.03 - (rr + rib) * 0.97 * math.cos(a), z + 0.035 * (1 - math.cos(a)) / 2))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    fox.tag(t, fox.mesh("turtleneck_collar", v, f, "knit"))
    # Blazer collar: runs round the back of the neck and meets the lapels
    n, v = 80, []
    for z, off in ((5.235, .058), (5.31, .066), (5.385, .055), (5.42, .030), (5.39, .0)):
        t0 = edge_angle(opening(min(z, 5.2)) + 0.02, z, off)
        an = np.linspace(t0, 2 * math.pi - t0, n)
        v += torso(an, z * np.ones(n), off, by_x=False).tolist()
    col = fox.mesh("blazer_collar", v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(4) for j in range(n - 1)], "navy")
    m = col.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = 0.035, 0
    fox.tag(t, col)
    # Slim lapels
    for s in (1, -1):
        zz = np.linspace(3.72, 5.20, 32)
        ow = np.interp(zz, [3.72, 4.1, 4.68, 4.74, 4.76, 4.84, 5.20], [0.02, 0.13, 0.27, 0.285, 0.19, 0.235, 0.17])
        rows = [(z, s * (opening(z) - 0.02), s * (opening(z) - 0.02 + w), 0.0) for z, w in zip(zz, ow)]
        fox.tag(t, patch(fox, "lapel", rows, 0.075, "navy", 0.032))
    # Amber lapel pin (the brand mark), slim pocket edges, one dark button
    fox.tag(t, disc(fox, "lapel_pin", torso(np.float64(0.53), np.float64(4.56), 0.105), (0.35, -1, 0.05), 0.050, "pin", 0.035))
    for s in (1, -1):
        fox.tag(t, patch(fox, "pocket_edge", [(3.22, s * .58, s * .82, 0), (3.265, s * .58, s * .82, 0)], 0.062, "navy", 0.03))
    fox.tag(t, disc(fox, "blazer_button", torso(np.float64(-opening(3.62) - 0.08), np.float64(3.62), 0.055), (-0.5, -1, 0), 0.050, "dark", 0.035))


SHOULDER, ELBOW, WRIST = V(0.86, 0.0, 4.76), V(1.13, 0.05, 3.84), V(1.17, -0.12, 2.92)
HIP, KNEE, ANKLE = V(0.40, 0.0, 2.75), V(0.43, -0.05, 1.42), V(0.44, 0.02, 0.08)


def build_arms(fox):
    for s, tag in ((1, "L"), (-1, "R")):
        m = V(s, 1, 1)
        kn, n = (300, 160) if fox.sleeve else (46, 32)      # finer when the cloth is painted
        path = spline([SHOULDER * m, (SHOULDER + ELBOW) / 2 * m + V(s * .04, 0, 0), ELBOW * m, (ELBOW + WRIST) / 2 * m, WRIST * m], kn)
        t, a, b = frames(path)
        u = np.linspace(0, 1, kn)
        rad = np.interp(u, [0, .25, .5, .8, 1], [.295, .30, .265, .235, .228])
        # Soft folds at the elbow
        rad = rad + 0.012 * np.sin(u * 55) * np.exp(-((u - .52) / .13) ** 2)
        v = []
        for k in range(1, 7):      # rounded shoulder cap
            q = k / 7 * math.pi / 2
            for j in range(n):
                w = 2 * math.pi * j / n
                v.append(path[0] - t[0] * rad[0] * math.cos(q) * 0.95 + rad[0] * math.sin(q) * (math.cos(w) * a[0] + math.sin(w) * b[0]))
        for i in range(kn):
            for j in range(n):
                w = 2 * math.pi * j / n
                v.append(path[i] + rad[i] * (math.cos(w) * a[i] + math.sin(w) * b[i]))
        rows = len(v) // n
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rows - 1) for j in range(n)]
        f.append(tuple(range(n))[::-1])
        if fox.sleeve:
            side = V(s, 0, 0) - t * (t @ V(s, 0, 0))[:, None]                 # which way is outward, along the arm
            ang = np.arctan2((side * b).sum(1), (side * a).sum(1))
            w = np.linspace(0, 2 * math.pi, n, endpoint=False)
            turn = (w[None] - np.r_[np.full(6, ang[0]), ang][:, None] + math.pi) % (2 * math.pi) - math.pi
            along = np.repeat(np.r_[np.linspace(-0.05, 0, 6), u][:, None], n, 1)
            sl = fox.mesh(f"sleeve.{tag}", v, f, fox.sleeve["mat"], color=fox.sleeve["paint"](along.ravel(), turn.ravel()))
        else:
            sl = fox.mesh(f"sleeve.{tag}", v, f, "navy")
        md = sl.modifiers.new("thickness", "SOLIDIFY"); md.thickness, md.offset = 0.05, -1
        fox.groups.setdefault("skin_arm." + tag, []).append(sl)
        cuff = []
        for k, r in ((-0.10, .195), (0.09, .20)):
            for j in range(n):
                w = 2 * math.pi * j / n
                cuff.append(path[-1] + t[-1] * k + r * (math.cos(w) * a[-1] + math.sin(w) * b[-1]))
        cf = fox.mesh(f"cuff.{tag}", cuff, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], fox.sleeve["mat"] if fox.sleeve else "knit",
                      color=np.tile(fox.sleeve["cuff"], (len(cuff), 1)) if fox.sleeve else None)
        md = cf.modifiers.new("t", "SOLIDIFY"); md.thickness, md.offset = 0.035, 0
        fox.tag("forearm." + tag, cf)
        wrist = fox.sleeve["wrist"] if fox.sleeve else "watch"
        if wrist == "bangles" and s > 0 or wrist == "band" and s < 0:
            for k, (d, rr) in enumerate(((0.125, 0.018), (0.170, 0.014), (0.212, 0.020)) if wrist == "bangles" else ((0.15, 0.05),)):
                c = path[-1] + t[-1] * d
                lean = 0.10 * (k - 1) if wrist == "bangles" else 0
                ring = [c + 0.168 * (math.cos(w) * a[-1] + math.sin(w) * b[-1]) + t[-1] * lean * 0.16 * math.cos(w) for w in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
                fox.tag("forearm." + tag, fox.tube(f"bangle{k}", ring, rr, "hoop" if wrist == "bangles" else "accent", closed=True))
        if s > 0 and wrist in ("watch", "band"):   # smartwatch, worn on the outside of the wrist
            c = path[-1] + t[-1] * 0.165
            ring = [c + 0.158 * (math.cos(w) * a[-1] + math.sin(w) * b[-1]) for w in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
            fox.tag("forearm." + tag, fox.tube("watch_band", ring, 0.034, "dark", closed=True))
            out = V(1, -0.15, 0); out = out - t[-1] * (out @ t[-1]); out /= np.linalg.norm(out)
            side = np.cross(t[-1], out)
            for nm, h, mat, d in (("watch", 0.082, "p_case", 0.180), ("watch_face", 0.066, "screen", 0.206)):
                e = [c + out * dd + side * h * x + t[-1] * h * 1.1 * y for dd in (d - 0.03, d) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                w = fox.mesh(nm, e, [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, smooth=False)
                bv = w.modifiers.new("soft", "BEVEL"); bv.width, bv.segments = 0.022, 3
                fox.tag("forearm." + tag, w)


PAWS = ("relaxed", "open", "fist", "point", "thumb")


def build_hands(fox):
    """Swappable paws. Local frame: fingers -Z, palm -X, thumb side -Y."""
    ys, lens = (-0.150, -0.050, 0.050, 0.145), (0.0, 0.05, 0.03, -0.04)

    def finger(i, kind):
        y, k = ys[i], lens[i]
        if kind == "straight":
            return [((0, y, -.40), .066), ((.01, y * 1.12, -.62 - k), .060), ((.0, y * 1.22, -.84 - k), .050)]
        if kind == "soft":
            return [((0, y, -.40), .066), ((-.03, y * 1.04, -.60 - k), .061), ((-.12, y * 1.02, -.76 - k), .051)]
        return [((.03, y, -.40), .073), ((-.03, y, -.54), .073), ((-.16, y, -.49), .067), ((-.165, y, -.35), .060)]
    curl = {"relaxed": ["soft"] * 4, "open": ["straight"] * 4, "fist": ["bent"] * 4, "point": ["straight"] + ["bent"] * 3, "thumb": ["bent"] * 4}
    thumbs = {"relaxed": ((0, -.13, -.16), (-.06, -.24, -.33), (-.09, -.23, -.49)),
              "open": ((0, -.13, -.18), (-.03, -.29, -.32), (-.03, -.39, -.46)),
              "fist": ((-.02, -.14, -.18), (-.15, -.19, -.33), (-.24, -.06, -.40)),
              "point": ((-.02, -.14, -.18), (-.15, -.17, -.33), (-.24, -.02, -.42)),
              "thumb": ((0, -.12, -.24), (-.02, -.30, -.30), (-.02, -.49, -.28))}

    def paw(q, name):
        d = sdf.ellipsoid(q, (0.0, 0.0, -0.27), (0.125, 0.205, 0.24))
        d = sdf.union(d, sdf.cone(q, (0, 0, 0.08), (0, 0, -0.18), 0.135, 0.14), 0.08)
        for i in range(4):
            chain, e = finger(i, curl[name][i]), None
            for (a, ra), (b, rb) in zip(chain, chain[1:]):
                c = sdf.cone(q, a, b, ra, rb)
                e = c if e is None else np.minimum(e, c)
            d = sdf.union(d, e, 0.028)
        t = thumbs[name]
        e = np.minimum(sdf.cone(q, t[0], t[1], 0.070, 0.070), sdf.cone(q, t[1], t[2], 0.070, 0.055))
        return sdf.union(d, e, 0.05)
    for name in PAWS:
        v, f = sdf.mesh(lambda q: paw(q, name), (-.35, -.62, -1.05), (.25, .35, .3), 0.017)
        for s, tag in ((1, "L"), (-1, "R")):
            paint = None
            if LOOK.nails:                         # polish on the fingertips
                ends = [finger(i, curl[name][i])[-1] for i in range(4)] + [(thumbs[name][2], 0.055)]
                d = np.min([np.linalg.norm(v - np.array(e), axis=1) - q for e, q in ends], 0)
                away = np.min([np.linalg.norm(v - np.array(e) - V(-0.01, 0, 0.055 if curl[name][0] != "bent" else -0.03), axis=1) for e, _ in ends], 0)
                paint = lin(LOOK.paw) + (lin(LOOK.nails) - lin(LOOK.paw)) * (smoothstep(0.012, 0.0, d) * smoothstep(0.066, 0.084, away))[:, None]
            fox.tag("hand." + tag, fox.mesh(f"paw_{name}.{tag}", v * V(s, 1, 1) + WRIST * V(s, 1, 1) + V(0, 0, -0.08), f[:, ::s], "paw_nails" if LOOK.nails else "paw", color=paint))


def build_legs(fox):
    def trousers(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0])
        d = sdf.ellipsoid(p, (0, 0.0, 2.85), (0.78, 0.54, 0.62))
        leg = np.minimum(sdf.cone(q, HIP, KNEE, 0.40, 0.315), sdf.cone(q, KNEE, ANKLE - V(0, 0, .35), 0.315, 0.265))
        d = sdf.union(d, leg, 0.10)
        fold = 0.009 * np.sin(p[..., 2] * 21 + 3 * q[..., 0] + 2 * p[..., 1]) * np.exp(-((p[..., 2] - 0.32) / 0.28) ** 2)
        fold = fold + 0.010 * np.sin(p[..., 2] * 17 + 4 * p[..., 0]) * np.exp(-((p[..., 2] - 1.42) / 0.25) ** 2)
        crease = -0.018 * np.exp(-((q[..., 0] - 0.43) / 0.035) ** 2) * (p[..., 1] < 0)
        d = np.maximum(d + fold + crease, 0.04 - p[..., 2])
        return np.maximum(d, p[..., 2] - 3.1)
    v, f = sdf.mesh(trousers, (-1.0, -0.8, -0.46), (1.0, 0.8, 3.2), 0.034)
    fox.groups.setdefault("skin_legs", []).append(fox.mesh("trousers", v, f, "chino", normals=sdf.normals(trousers, v)))

    def shoe(q):
        d = sdf.ellipsoid(q, (0.55, -0.47, 0.22), (0.35, 0.50, 0.26))
        d = sdf.union(d, sdf.ellipsoid(q, (0.52, 0.12, 0.28), (0.30, 0.36, 0.30)), 0.14)
        d = sdf.union(d, sdf.cone(q, (0.52, 0.05, 0.3), (0.52, 0.05, 0.62), 0.25, 0.23), 0.12)
        return np.maximum(d, 0.09 - q[..., 2])

    def sole(q):
        d = np.minimum(sdf.ellipsoid(q * V(1, 1, 0) + V(0, 0, .1), (0.55, -0.47, .1), (0.385, 0.54, .3)),
                       sdf.ellipsoid(q * V(1, 1, 0) + V(0, 0, .1), (0.52, 0.12, .1), (0.325, 0.385, .3)))
        return np.maximum(d, np.abs(q[..., 2] - 0.055) - 0.055)
    sv, sf = sdf.mesh(shoe, (0.1, -1.1, 0.0), (1.0, 0.6, 0.8), 0.024)
    fit = lambda q: q * V(0.90, 0.92, 0.90) + V(-0.055, 0.0, -LEG)
    ov, of = sdf.mesh(sole, (0.1, -1.1, -0.03), (1.0, 0.6, 0.16), 0.022)
    for s, tag in ((1, "L"), (-1, "R")):
        m = V(s, 1, 1)
        fox.tag("foot." + tag, fox.mesh(f"shoe.{tag}", fit(sv) * m, sf[:, ::s], "sneaker"), fox.mesh(f"sole.{tag}", fit(ov) * m, of[:, ::s], "rubber"))
        for y in (-0.36, -0.28, -0.20):
            z = [0.10 + max(0, 0) for _ in range(9)]
            x = np.linspace(0.42, 0.66, 9)
            pts = []
            for a in x:
                h = 0.9
                for _ in range(50):
                    h -= float(shoe(np.array([[a, y, h]], np.float32))[0]) * 0.8
                pts.append(tuple(fit(V(a, y, h + 0.008)) * m))
            fox.tag("foot." + tag, fox.tube("lace", pts, 0.016, "p_case"))


# ------------------------------------------------------------------ tail

TAILS = {  # path (distance out, height), radius along it, strand length, strands
    "bushy": ([(0.35, 2.75), (0.90, 2.98), (1.50, 2.95), (2.05, 2.60), (2.45, 2.00), (2.50, 1.25), (2.34, 0.80)],
              [(0, .24), (.1, .46), (.28, .80), (.48, .92), (.70, .66), (.88, .27), (1, .012)], 1.0, 150000),
    "ringed": ([(0.35, 2.75), (0.90, 2.90), (1.45, 2.95), (1.95, 3.15), (2.25, 3.60), (2.35, 4.10), (2.22, 4.55)],
               [(0, .20), (.1, .32), (.30, .46), (.60, .50), (.85, .38), (.95, .22), (1, .02)], 0.75, 130000),
    "slim": ([(0.35, 2.75), (0.95, 2.55), (1.55, 2.45), (2.10, 2.70), (2.38, 3.25), (2.30, 3.85), (1.98, 4.18)],
             [(0, .15), (.1, .165), (.5, .155), (.85, .14), (.95, .12), (1, .04)], 0.36, 60000),
    "tuft": ([(0.35, 2.75), (0.95, 2.70), (1.50, 2.55), (1.95, 2.20), (2.15, 1.70), (2.12, 1.20), (2.05, 0.80)],
             [(0, .13), (.1, .11), (.55, .075), (.72, .085), (.80, .16), (.90, .15), (1, .012)], 0.55, 60000),
}


def tail_colour(u, an):
    """u: 0 at the body, 1 at the tip. an: angle around the tail."""
    if LOOK.tail == "bushy":
        saw = np.abs(((an * 6 / (2 * math.pi) + 0.8 * u) % 1) * 2 - 1)          # pale tip with clean pointed flames
        return FUR + (PALE - FUR) * smoothstep(-0.012, 0.012, u - (0.50 + 0.13 * saw ** 1.3))[..., None]
    if LOOK.tail == "tuft":
        return FUR + (DARK - FUR) * smoothstep(0.70, 0.78, u)[..., None]
    if LOOK.tail == "ringed" or LOOK.face == "stripes":
        n = 5.5 if LOOK.tail == "ringed" else 7.5
        if LOOK.face == "clouded":
            n = 6.5
        ring = np.maximum(smoothstep(-0.12, 0.12, np.sin(u * 2 * math.pi * n + 0.25 * np.sin(3 * an)) - 0.15), smoothstep(0.90, 0.92, u))
        return FUR + (DARK - FUR) * ring[..., None]
    return FUR + (PALE - FUR) * (smoothstep(0.86, 0.90, u) * (LOOK.face == "tuxedo"))[..., None]


def build_tail(fox):
    """Leaves the back of the jacket and sweeps out to the character's right."""
    if LOOK.tail == "none":
        return
    prof, radius, strand, m = TAILS[LOOK.tail]
    d = V(-0.84, 0.54, 0)
    n, k = 96, 130
    path = spline([d * q + V(0, 0, z) for q, z in prof], k)
    u = np.linspace(0, 1, k)
    rad = np.maximum(np.interp(u, np.linspace(0, 1, 40), spline(radius, 40)[:, 1]), 0.01)
    if LOOK.tail != "bushy":
        kn = np.array(radius); rad = np.maximum(np.interp(u, kn[:, 0], kn[:, 1]), 0.01)
        rad = np.convolve(np.pad(rad, 6, "edge"), np.ones(13) / 13, "valid")
    t, a, b = frames(path)
    w = np.linspace(0, 2 * math.pi, n, endpoint=False)
    # A few broad, soft folds that twist gently toward the tip
    folds = 0.030 if LOOK.tail in ("bushy", "ringed") else 0.0
    fold = 1 + folds * np.sin(w[None] * 6 + 5 * u[:, None]) * np.sin(math.pi * u[:, None])
    v = path[:, None] + (rad[:, None] * fold)[..., None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple((k - 1) * n + j for j in range(n))]
    uu, ww = np.repeat(u[:, None], n, 1), np.repeat(w[None], k, 0)
    fox.tag("tail", fox.mesh("tail", v.reshape(-1, 3), f, "fur", color=tail_colour(uu, ww).reshape(-1, 3)))
    size = rad * np.linalg.norm(np.gradient(path, axis=0), axis=1)
    i = np.clip(np.interp(RNG.random(m), np.cumsum(size) / size.sum(), np.arange(k)), 0, k - 1.001)
    j, fr, an = i.astype(int), (i % 1)[:, None], RNG.uniform(0, 2 * math.pi, m)
    mix = lambda q: q[j] * (1 - fr) + q[j + 1] * fr
    nr = np.cos(an)[:, None] * mix(a) + np.sin(an)[:, None] * mix(b)
    uu = i / (k - 1)
    root = mix(path) + nr * (mix(rad[:, None]) * (1 + folds * np.sin(an * 6 + 5 * uu) * np.sin(math.pi * uu))[:, None])
    c = tail_colour(uu + RNG.normal(0, 0.010, m), an)
    L = strand * np.interp(uu, [0, .15, .5, .9, 1], [.18, .30, .40, .30, .18]) * RNG.uniform(.75, 1.15, m)
    if LOOK.tail == "tuft":
        L = L * (0.35 + 2.2 * smoothstep(0.70, 0.80, uu))
    fox.tag("tail", fox.strands("fur_tail", grow(root, nr, mix(t), L, 0.20, k=6), 0.0045, c * RNG.uniform(0.93, 1.07, (m, 1)), "strand"))


# ------------------------------------------------------------------ rig

BONES = {  # name: (head, tail, parent)
    "root": ((0, 0, 0), (0, 0.6, 0), None),
    "chest": ((0, 0, 2.95), (0, 0, 5.2), "root"),
    "head": ((0, 0.05, 5.35), (0, 0.05, 7.4), "chest"),
    "tail": ((-0.15, 0.45, 2.95), (-1.0, 1.2, 2.95), "chest"),
}
for _s, _t in ((1, "L"), (-1, "R")):
    _m = V(_s, 1, 1)
    BONES |= {
        f"upper_arm.{_t}": (SHOULDER * _m, ELBOW * _m, "chest"),
        f"forearm.{_t}": (ELBOW * _m, WRIST * _m, f"upper_arm.{_t}"),
        f"hand.{_t}": (WRIST * _m, WRIST * _m - V(0, 0, .8), f"forearm.{_t}"),
        f"thigh.{_t}": (HIP * _m, KNEE * _m, "root"),
        f"shin.{_t}": (KNEE * _m, ANKLE * _m, f"thigh.{_t}"),
        f"foot.{_t}": (ANKLE * _m, ANKLE * _m + V(0, -.8, -.3), f"shin.{_t}"),
    }


def build_rig(fox):
    arm = bpy.data.objects.new("Fox_rig", bpy.data.armatures.new("Fox_rig"))
    fox.col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, parent) in BONES.items():
        b = arm.data.edit_bones.new(name)
        b.head, b.tail = [float(x) for x in h], [float(x) for x in t]
        if parent:
            b.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    def weights(o, table):
        for bone, w in table.items():
            g = o.vertex_groups.new(name=bone)
            for i in np.where(w > 1e-3)[0]:
                g.add([int(i)], float(w[i]), "REPLACE")
        o.parent = arm
        m = o.modifiers.new("rig", "ARMATURE"); m.object = arm
        with bpy.context.temp_override(object=o):
            bpy.ops.object.modifier_move_to_index(modifier="rig", index=0)

    for bone, objs in fox.groups.items():
        for o in objs:
            if bone.startswith("skin_arm"):
                tag = bone[-1]
                co = np.array([q.co for q in o.data.vertices])
                m = V(1 if tag == "L" else -1, 1, 1)
                ax = (ELBOW - SHOULDER) * m; ax2 = (WRIST - ELBOW) * m
                ax = ax / np.linalg.norm(ax) + ax2 / np.linalg.norm(ax2)
                w = smoothstep(-0.20, 0.20, (co - ELBOW * m) @ (ax / np.linalg.norm(ax)))
                weights(o, {f"upper_arm.{tag}": 1 - w, f"forearm.{tag}": w})
            elif bone == "skin_legs":
                co = np.array([q.co for q in o.data.vertices])
                tab, hip = {}, smoothstep(2.35, 2.85, co[:, 2])
                left = smoothstep(-0.10, 0.10, co[:, 0])
                kn = smoothstep(1.62, 1.22, co[:, 2])
                for tag, sd in (("L", left), ("R", 1 - left)):
                    tab[f"thigh.{tag}"] = (1 - hip) * sd * (1 - kn)
                    tab[f"shin.{tag}"] = (1 - hip) * sd * kn
                tab["root"] = hip
                weights(o, tab)
            else:
                b = arm.data.bones[bone]
                o.parent, o.parent_type, o.parent_bone = arm, "BONE", bone
                o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted() @ (HEAD if bone == "head" else Matrix())
    return arm


# ------------------------------------------------------------------ poses

def _rot(a, b):
    return Vector(a).rotation_difference(Vector(b)).to_matrix()


def _basis(d, n):
    d = Vector(d).normalized(); n = Vector(n); n = (n - d * n.dot(d)).normalized()
    return Matrix((d, n, d.cross(n))).transposed()


# Body language: calm, deliberate, upright. wrist: target; pole: where the elbow points;
# fingers, palm: directions. "L" is the character's left (+X).
_steeple = dict(L=dict(wrist=(0.40, -0.98, 3.42), pole=(1.9, 0.5, 3.0), fingers=(-0.42, -0.10, 0.90), palm=(-0.90, 0.1, -0.42), paw="open"),
                R=dict(wrist=(-0.40, -0.98, 3.42), pole=(-1.9, 0.5, 3.0), fingers=(0.42, -0.10, 0.90), palm=(0.90, 0.1, -0.42), paw="open"))
_down = lambda s: dict(wrist=(s * 1.17, -0.12, 2.92), pole=(s * 2, 0.6, 3.9), fingers=(-s * 0.05, -0.12, -1), palm=(-s * 0.85, 0.5, 0), paw="relaxed")
_waist = lambda s: dict(wrist=(s * 0.34, -0.96, 3.40), pole=(s * 1.9, 0.4, 3.0), fingers=(-s * 1, -0.10, 0.10), palm=(-s * 0.1, 0.9, -0.3), paw="relaxed")
# Resting place between gestures: both arms bent, hands low. Every gesture starts and ends here.
HUB = dict(L=dict(wrist=(0.92, -0.98, 3.50), pole=(1.9, 0.3, 3.0), fingers=(-0.35, -0.75, 0.35), palm=(-0.8, 0.1, -0.5), paw="relaxed"), R=_waist(-1))
POSES = {
    "idle": dict(_steeple, head=(1, 0, -3)),
    "thinking": dict(
        head=(3, -6, 7), expr="think",
        L=dict(wrist=(0.46, -1.10, 4.60), pole=(1.0, -0.8, 3.0), fingers=(-0.12, 0.10, 1), palm=(-0.75, 0.65, 0), paw="point"),
        R=dict(wrist=(0.42, -0.92, 3.62), pole=(-1.7, -0.3, 3.2), fingers=(1, -0.05, 0.10), palm=(0, 1, 0), paw="relaxed")),
    "pointing": dict(
        head=(0, 0, 6), mouth="open", expr="curious",
        L=dict(wrist=(1.92, -0.92, 4.45), pole=(1.6, 0.4, 3.0), fingers=(1, -0.30, 0.22), palm=(0.0, -0.45, 1), paw="open"), R=_waist(-1)),
    "explain": dict(
        head=(0, 2, 3), mouth="open", expr="curious",
        L=dict(wrist=(1.22, -1.02, 4.28), pole=(1.9, 0.2, 3.0), fingers=(0.10, -0.12, 1), palm=(-0.55, -0.85, 0), paw="point"), R=_waist(-1)),
    "happy": dict(
        head=(-1, 4, 3), mouth="open", expr="joy",
        L=dict(wrist=(1.02, -1.10, 4.10), pole=(1.9, 0.1, 3.0), fingers=(-0.45, -0.85, 0.12), palm=(-0.9, 0.45, 0), paw="thumb"), R=_waist(-1)),
    "worried": dict(
        head=(4, -5, -3), mouth="worried", expr="worry",
        L=dict(wrist=(0.36, -1.12, 4.60), pole=(1.1, -0.7, 3.0), fingers=(-0.12, 0.12, 1), palm=(-0.5, 0.9, 0), paw="fist"),
        R=dict(wrist=(0.42, -0.92, 3.62), pole=(-1.7, -0.3, 3.2), fingers=(1, -0.05, 0.10), palm=(0, 1, 0), paw="relaxed")),
    "celebrate": dict(
        head=(-4, 5, 2), mouth="open", expr="joy",
        L=dict(wrist=(1.62, -0.55, 5.55), pole=(2.3, 0.2, 4.2), fingers=(0.05, 0, 1), palm=(-0.6, -0.8, 0), paw="fist"),
        R=dict(wrist=(-1.02, -0.92, 3.75), pole=(-1.8, 0.4, 3.4), fingers=(0.35, -0.7, 0.55), palm=(0.8, 0.5, 0), paw="fist")),
}


def apply_pose(arm, name):
    """Set the skeleton, paws, mouth, lids, brows, and gaze for one story pose."""
    spec = POSES[name]
    pb, upd = arm.pose.bones, bpy.context.view_layer.update
    for b in pb:
        b.matrix_basis = Matrix()
    arm.location = (0, 0, LEG + spec.get("lift", 0.0))
    lx, ly = spec.get("lean", (0, 0))
    arm.rotation_euler = (math.radians(lx), math.radians(ly), 0)
    upd()
    rest = {b.name: b.bone.matrix_local.copy() for b in pb}

    def place(bone, head, rot):
        pb[bone].matrix = Matrix.Translation(Vector(head)) @ (rot @ rest[bone].to_3x3()).to_4x4()
        upd()

    rx, ry, rz = (math.radians(a) for a in spec.get("head", (0, 0, 0)))
    place("head", rest["head"].translation, (Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X")))
    for s, tag in ((1, "L"), (-1, "R")):
        h, paw = spec.get(tag), "relaxed"
        if h:
            paw = h["paw"]
            S, E0, W0 = (Vector(np.asarray(q, float) * (s, 1, 1)) for q in (SHOULDER, ELBOW, WRIST))
            l1, l2 = (E0 - S).length, (W0 - E0).length
            d = Vector(h["wrist"]) - S
            dist = min(d.length, (l1 + l2) * 0.999)
            d.normalize()
            pole = Vector(h["pole"]) - S
            pole = (pole - d * pole.dot(d)).normalized()
            ca = max(-1, min(1, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
            E = S + d * l1 * ca + pole * l1 * math.sqrt(1 - ca * ca)
            W = S + d * dist
            place(f"upper_arm.{tag}", S, _rot(E0 - S, E - S))
            place(f"forearm.{tag}", E, _rot(W0 - E0, W - E))
            place(f"hand.{tag}", W, _basis(h["fingers"], h["palm"]) @ _basis((0, 0, -1), (-s, 0, 0)).transposed())
        for kind in PAWS:
            show(f"paw_{kind}.{tag}", kind == paw)
    for bone, (bx, by) in spec.get("legs", {}).items():
        m = pb[bone].matrix.copy()
        r = Matrix.Rotation(math.radians(by), 3, "Y") @ Matrix.Rotation(math.radians(bx), 3, "X")
        pb[bone].matrix = Matrix.Translation(m.translation) @ (r @ m.to_3x3()).to_4x4()
        upd()
    set_mouth(MOUTHS[spec.get("mouth", "closed")])
    set_expression(spec.get("expr", "neutral"))
    upd()


def opened():
    """Call after opening a saved .blend: picks the look it was built with."""
    use(bpy.context.scene.get("character", "fox"))


def show(name, on):
    o = bpy.data.objects[name]
    o.hide_render = o.hide_viewport = not on


def build(name="fox"):
    use(name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene["character"] = name          # read back by opened(), so a saved file knows who it holds
    fox = Fox()
    build_head(fox)
    build_torso(fox)
    build_arms(fox)
    build_hands(fox)
    build_legs(fox)
    build_tail(fox)
    arm = build_rig(fox)
    apply_pose(arm, "idle")
    return fox, arm
