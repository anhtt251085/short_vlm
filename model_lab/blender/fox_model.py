"""The Fox mentor, modelled and rigged in Blender from the official concept sheets.

Units: 1 = 100 px of fox_turnaround_final.webp, so the Fox is about 7.7 units tall.
Front is -Y, up is +Z, the character's left side is +X.
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import sdf

RNG = np.random.default_rng(7)
V = lambda *a: np.array(a, np.float32)


# ------------------------------------------------------------------ colours and materials

def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


ORANGE, CREAM, EARTIP = lin("#F27A1A"), lin("#F1D6BC"), lin("#6A3420")
HAIR, NAVY, GREY = lin("#7E4022"), lin("#1C2045"), lin("#6E655B")
RED, WHITE, SHOE = lin("#C90F12"), lin("#F4F0F0"), lin("#5E2F1C")
BROW, FRAME, GOLD, INK = lin("#43241C"), lin("#2A201E"), lin("#D9982F"), lin("#120B0A")
PAW = lin("#5B3323")            # dark "socks", as on a real fox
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
            "hair": material("hair", HAIR, 0.46, coat=0.10),
            "navy": material("suit", NAVY, 0.80, sheen=0.15, fabric=0.06),
            "knit": material("knit", lin("#8F949F"), 0.88, sheen=0.35, fabric=0.10),
            "chino": material("chino", lin("#23262F"), 0.82, sheen=0.1, fabric=0.05),
            "sneaker": material("sneaker", lin("#D3D2CE"), 0.6, coat=0.05),
            "rubber": material("rubber", lin("#E9E8E4"), 0.6),
            "dark": material("dark", lin("#15171E"), 0.35, coat=0.3),
            "screen": material("watch_screen", lin("#0A0C12"), 0.12, coat=0.9),
            "p_case": material("watch_case", lin("#8E939C"), 0.3, metal=0.8),
            "pin": material("pin", lin("#FFB703"), 0.3, metal=0.2, coat=0.6),
            "neck": material("neck", CREAM * 0.9, 0.85, sheen=0.3),
            "paw": material("paw", PAW, 0.85, sheen=0.4, soft=0.1),
            "frame": material("glasses", FRAME, 0.35, coat=0.3),
            "nose": material("nose", lin("#2C1512"), 0.32, coat=0.4),
            "brow": material("brow", BROW, 0.8),
            "ink": material("ink", INK, 0.6),
            "eye": material("eye_white", lin("#FBF8F6"), 0.15, coat=0.6),
            "iris": material("iris", lin("#7A3A12"), 0.2, coat=0.6),
            "pupil": material("pupil", lin("#080403"), 0.35),
            "glint": material("glint", lin("#FFFFFF"), 0.3, emit=1.2),
            "mouth": material("mouth", lin("#5A1412"), 0.6),
            "tongue": material("tongue", lin("#E4685C"), 0.45),
            "teeth": material("teeth", lin("#FBFAF6"), 0.25, coat=0.4),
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
LID, LID_CURVE = 0.53, -0.62          # relaxed upper lid that covers the top of the iris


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
    for a, b, ra in (((0.74, 0.04, 6.04), (1.16, 0.30, 6.16), 0.27), ((0.72, 0.04, 5.86), (1.05, 0.34, 5.87), 0.25), ((0.62, 0.02, 5.72), (0.88, 0.32, 5.62), 0.22)):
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


def head_colour(p, m=MOUTHS["closed"]):
    """Orange above, cream on the lower face, dark red inside the mouth. Borders are soft."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    edge = 6.02 + 0.05 * smoothstep(0.3, 0.9, x) - 0.60 * smoothstep(0.10, 0.62, y) - 0.10 * smoothstep(0.98, 1.20, x)
    w = smoothstep(-0.022, 0.022, edge - z)
    w *= 1 - smoothstep(0.20, 0.14, x) * smoothstep(-0.55, -0.70, y) * smoothstep(5.94, 6.00, z)   # orange bridge of the nose
    c = ORANGE + (CREAM - ORANGE) * w[:, None]
    if m[0] > 0.02:
        q = p.copy(); q[:, 0] = x
        k = smoothstep(0.024, 0.060, -muzzle_sdf(q, m))[:, None]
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
    fox.tag("head", fox.tube("mouth_line", [(a, 0, 0) for a in np.linspace(0, 1, 41)], 0.01, "ink"),
            fox.tube("lip_split", [(0, 0, a) for a in np.linspace(0, 1, 8)], 0.0085, "ink"))
    set_mouth(MOUTHS["closed"])

    def nose(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0])
        d = sdf.ellipsoid(q, (0, -1.34, 6.035), (0.150, 0.11, 0.066))
        d = sdf.union(d, sdf.ellipsoid(q, (0, -1.34, 5.97), (0.088, 0.10, 0.068)), 0.07)
        return sdf.cut(d, sdf.ellipsoid(q, (0.074, -1.44, 5.982), (0.031, 0.05, 0.026)), 0.02)
    fox.tag("head", sculpt(fox, "nose", nose, (-0.26, -1.54, 5.82), (0.26, -1.14, 6.18), 0.010, "nose"))
    build_fur(fox)
    build_eyes(fox, head_sdf)
    build_ears(fox)
    build_glasses(fox)
    build_hair(fox)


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
    p, x, y, z, calm = p[keep], x[keep], y[keep], z[keep], calm[keep]
    n = len(p)
    nr = sdf.normals(head_sdf, p)
    cheek = smoothstep(0.60, 1.0, x) * smoothstep(6.45, 6.15, z)
    back = smoothstep(0.1, 0.7, y)
    # Short fur on the three cheek points, where the surface curves too sharply for long strands
    near = np.min([np.linalg.norm(np.c_[x, y, z] - np.array(t), axis=1) for t in ((1.16, 0.30, 6.16), (1.05, 0.34, 5.87), (0.88, 0.32, 5.62))], 0)
    tips = 0.22 + 0.78 * smoothstep(0.06, 0.26, near)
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


def lid_edge(level, curve=LID_CURVE):
    u = np.linspace(-1.75, 1.75, 40)
    return u, np.minimum(level + curve * (u / 1.75) ** 2, 1.55)


def lid_shell(s, level, curve=LID_CURVE, low=-0.60):
    """Upper lid down to `level` (radians above the eye's centre), or the lower lid if level is None."""
    c = EYE * V(s, 1, 1)
    u, edge = lid_edge(level, curve) if level is not None else (np.linspace(-1.75, 1.75, 40), low + 0.30 * (np.linspace(-1, 1, 40)) ** 2)
    end = 1.6 if level is not None else -1.5
    out = []
    for k in np.linspace(0, 1, 16):
        el = edge + (end - edge) * k
        out.append(c + (EYE_R + 0.014) * np.c_[np.sin(u) * np.cos(el), -np.cos(u) * np.cos(el), np.sin(el)])
    return np.concatenate(out)


def lash_line(s, level, curve=LID_CURVE):
    u, edge = lid_edge(level, curve)
    j, el = u[4:36], np.maximum(edge[4:36], -0.50 + 0.10 * u[4:36] ** 2)
    return EYE * V(s, 1, 1) + (EYE_R + 0.026) * np.c_[np.sin(j) * np.cos(el), -np.cos(j) * np.cos(el), np.sin(el)]


def set_lids(level=LID, blink=0.0, low=-0.60):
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
        for q, a in zip(bpy.data.objects[f"lash.{tag}"].data.splines[0].points, lash_line(s, lv, cv)):
            q.co = (*map(float, a), 1)


def build_eyes(fox, skin):
    for s, tag in ((1, "L"), (-1, "R")):
        c = EYE * V(s, 1, 1)
        gaze = V(-0.07 * s, -1, 0.0)
        fox.tag("head", fox.mesh(f"eye_white.{tag}", *cap(c, EYE_R, (0, -1, 0), math.pi * 0.98, 40, 30), "eye"))
        for nm, r, ang, mat, d in (("iris", EYE_R + .002, 0.66, "iris", gaze), ("pupil", EYE_R + .004, 0.40, "pupil", gaze),
                                   ("glint", EYE_R + .007, 0.09, "glint", gaze + V(0.20, 0, 0.17))):
            fox.tag("head", fox.mesh(f"eye_{nm}.{tag}", *cap(c, r, d, ang), mat))
        # Eyelids: thin shells just outside the eyeball, shaped by set_lids()
        grid = [(i * 40 + j, i * 40 + j + 1, i * 40 + j + 41, i * 40 + j + 40) for i in range(15) for j in range(39)]
        for nm in ("upper", "lower"):
            v = lid_shell(s, LID if nm == "upper" else None)
            lid = fox.mesh(f"lid_{nm}.{tag}", v, grid if nm == "upper" else [q[::-1] for q in grid], "fur", color=np.tile(ORANGE * 0.90, (len(v), 1)))
            m = lid.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = 0.018, 1
            fox.tag("head", lid)
        w = 0.55 + 0.45 * np.sin(np.linspace(0, math.pi, 32))
        fox.tag("head", fox.tube(f"lash.{tag}", lash_line(s, LID), 0.018, "ink", taper=w))
        taper = np.interp(np.linspace(0, 1, 24), [0, 0.04, 0.35, 0.8, 1], [0.80, 1.0, 1.0, 0.62, 0.12])
        fox.tag("head", fox.tube(f"brow.{tag}", [(s * a, 0, 6.6) for a in np.linspace(0.15, 0.72, 24)], 0.047, "brow", taper=taper))
    set_expression("neutral")


# Expressions: brow shapes (inner to outer end) for the character's left and right, how far the upper
# lid is open, the height of the lower lid, and gaze. Any mix between neutral and an expression is valid.
_calm = ((0.15, 6.640), (0.32, 6.705), (0.54, 6.700), (0.72, 6.580))
_up = ((0.16, 6.735), (0.34, 6.825), (0.55, 6.820), (0.72, 6.680))
_worry = ((0.15, 6.765), (0.30, 6.735), (0.50, 6.655), (0.70, 6.535))
EXPRESSIONS = {
    "neutral": (_calm, _calm, LID, -0.60, (0, 0)),
    "curious": (_up, _calm, LID + 0.03, -0.60, (0, 0)),
    "raised": (_up, _up, LID + 0.06, -0.60, (0, 0)),
    "worry": (_worry, _worry, 0.62, -0.60, (0, 0)),
    "think": (_up, _calm, 0.50, -0.56, (0.10, 0.16)),
    "joy": (_up, _up, 0.42, -0.36, (0, 0)),
}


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
        for part in ("iris", "pupil", "glint"):
            bpy.data.objects[f"eye_{part}.{tag}"].matrix_basis = Matrix.Translation(c) @ turn @ Matrix.Translation(-c)
    set_lids(float(mix(a[2], b[2])), blink, float(mix(a[3], b[3])))


def build_ears(fox):
    """Cupped ears, built in rows from base to tip so the surface has no seam."""
    z = np.linspace(0, 1, 70) ** 0.85 * 1.40 + 6.32
    outer = spline([(-1.00, 6.32), (-1.34, 6.62), (-1.54, 7.05), (-1.565, 7.42), (-1.47, 7.72)], 200)
    inner = spline([(-0.56, 6.32), (-0.50, 6.75), (-0.64, 7.10), (-0.99, 7.42), (-1.30, 7.63), (-1.47, 7.72)], 200)
    xo, xi = (np.interp(z, q[:, 1], q[:, 0]) * 0.90 + 0.02 * (z - 6.4) for q in (outer, inner))
    n = 44
    t = np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))                  # -1 outer edge, 1 inner edge
    X = (xo + xi)[:, None] / 2 + (xi - xo)[:, None] / 2 * t
    Z = np.repeat(z[:, None], n, 1)
    deep = np.minimum((xi - xo) / 0.55, 1)[:, None] * (1 - t ** 2)
    rim = ORANGE + (EARTIP - ORANGE) * smoothstep(7.20, 7.44, Z)[..., None]
    inside = (smoothstep(0.90, 0.76, np.abs(t))[None] * smoothstep(7.68, 7.50, Z) * smoothstep(6.55, 6.80, Z))[..., None]
    for s, tag in ((-1, "R"), (1, "L")):
        for side, k in (("back", 0.46), ("front", 0.30)):
            Y = 0.24 + 0.05 * (Z - 6.4) + 0.55 * (np.abs(X) - 0.95) + deep * k * (0.35 + 0.65 * smoothstep(7.70, 6.7, Z))
            col = rim if side == "back" else rim + (CREAM * (0.97 - 0.20 * deep[..., None]) - rim) * inside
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
            tuft = (side == "front") * smoothstep(0.2, 1.0, t[j]) * smoothstep(7.45, 6.9, at(g)[:, 2])      # longer from the inner edge
            comb = np.tile(V(s * 0.25, 0, 1.0), (m, 1)) + tuft[:, None] * V(s * 0.9, 0, -0.3)
            L = (0.075 + 0.17 * tuft) * RNG.uniform(0.75, 1.15, m)
            fox.tag("head", fox.strands(f"fur_ear_{side}.{tag}", grow(at(g), nrm, comb, L, 0.18), 0.0034, at(h) * RNG.uniform(0.94, 1.06, (m, 1)), "strand"))


def build_glasses(fox):
    y = -1.00
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    for s, tag in ((1, "L"), (-1, "R")):
        e = 2 / 2.45
        x = 0.425 + 0.300 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * (1 + 0.05 * np.sin(t))
        z = 6.285 + 0.232 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e
        yy = y + 0.16 * np.clip((x - 0.3) / 0.45, 0, 1) ** 2
        thick = 1 + 0.35 * np.clip(np.sin(t), 0, 1)
        fox.tag("head", fox.tube(f"rim.{tag}", np.c_[s * x, yy, z], 0.0175, "frame", closed=True, taper=thick))
        arm = spline([(s * 0.72, y + 0.14, 6.37), (s * 0.84, y + 0.22, 6.385), (s * 0.965, -0.35, 6.39), (s * 0.97, 0.12, 6.35)], 24)
        fox.tag("head", fox.tube(f"temple.{tag}", arm, 0.019, "frame"))
    b = spline([(-0.135, y, 6.33), (-0.07, y - 0.03, 6.375), (0.07, y - 0.03, 6.375), (0.135, y, 6.33)], 16)
    fox.tag("head", fox.tube("bridge", b, 0.020, "frame"))


def build_hair(fox):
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
    locks = [([(x * 0.92, y, z + 0.09) for x, y, z in g], r, f) for g, r, f in locks]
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
    sv, sf = sdf.mesh(scalp, (-1.1, -0.8, 5.5), (1.1, 1.2, 7.6), 0.04)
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
        col.append(HAIR * RNG.uniform(0.95, 1.06) * RNG.uniform(0.76, 1.24, (m, 1)))
    fox.tag("head", fox.strands("hair_strands", np.concatenate(pts), 0.0036, np.concatenate(col), "hair_strand", tip=0.4))
    hair = fox.mesh("hair", np.concatenate(v + [sv]), f + [tuple(q) for q in sf + o], "hair")
    # Fuse the locks into one sculpted piece with soft grooves between them
    m = hair.modifiers.new("fuse", "REMESH"); m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", 0.018, True
    m = hair.modifiers.new("soft", "SMOOTH"); m.factor, m.iterations = 0.5, 28
    bake(hair)
    fox.tag("head", hair)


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
    """Tech founder: open blazer over a light turtleneck. No tie, waistcoat, or belt."""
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
    fox.tag("head", fox.mesh("neck", *sdf.mesh(lambda p: sdf.cone(p, (0, 0.05, 4.9), (0, 0.08, 5.9), 0.29, 0.36),
                                              (-0.5, -0.5, 4.5), (0.5, 0.5, 6.3), 0.05), "neck"))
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
        path = spline([SHOULDER * m, (SHOULDER + ELBOW) / 2 * m + V(s * .04, 0, 0), ELBOW * m, (ELBOW + WRIST) / 2 * m, WRIST * m], 46)
        t, a, b = frames(path)
        u = np.linspace(0, 1, 46)
        rad = np.interp(u, [0, .25, .5, .8, 1], [.295, .30, .265, .235, .228])
        # Soft folds at the elbow
        rad = rad + 0.012 * np.sin(u * 55) * np.exp(-((u - .52) / .13) ** 2)
        n, v = 32, []
        for k in range(1, 7):      # rounded shoulder cap
            q = k / 7 * math.pi / 2
            for j in range(n):
                w = 2 * math.pi * j / n
                v.append(path[0] - t[0] * rad[0] * math.cos(q) * 0.95 + rad[0] * math.sin(q) * (math.cos(w) * a[0] + math.sin(w) * b[0]))
        for i in range(46):
            for j in range(n):
                w = 2 * math.pi * j / n
                v.append(path[i] + rad[i] * (math.cos(w) * a[i] + math.sin(w) * b[i]))
        rows = len(v) // n
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rows - 1) for j in range(n)]
        f.append(tuple(range(n))[::-1])
        sl = fox.mesh(f"sleeve.{tag}", v, f, "navy")
        md = sl.modifiers.new("thickness", "SOLIDIFY"); md.thickness, md.offset = 0.05, -1
        fox.groups.setdefault("skin_arm." + tag, []).append(sl)
        cuff = []
        for k, r in ((-0.10, .195), (0.09, .20)):
            for j in range(n):
                w = 2 * math.pi * j / n
                cuff.append(path[-1] + t[-1] * k + r * (math.cos(w) * a[-1] + math.sin(w) * b[-1]))
        cf = fox.mesh(f"cuff.{tag}", cuff, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], "knit")
        md = cf.modifiers.new("t", "SOLIDIFY"); md.thickness, md.offset = 0.035, 0
        fox.tag("forearm." + tag, cf)
        if s > 0:                                  # smartwatch, worn on the outside of the wrist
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
            fox.tag("hand." + tag, fox.mesh(f"paw_{name}.{tag}", v * V(s, 1, 1) + WRIST * V(s, 1, 1) + V(0, 0, -0.08), f[:, ::s], "paw"))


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

def build_tail(fox):
    """Leaves the back of the jacket, sweeps out to the character's right, and hangs to a point."""
    d = V(-0.84, 0.54, 0)
    prof = [(0.35, 2.75), (0.90, 2.98), (1.50, 2.95), (2.05, 2.60), (2.45, 2.00), (2.50, 1.25), (2.34, 0.80)]
    n, k, v = 96, 130, []
    path = spline([d * q + V(0, 0, z) for q, z in prof], k)
    u = np.linspace(0, 1, k)
    rad = np.interp(u, np.linspace(0, 1, 40), spline(np.c_[[0, .1, .28, .48, .70, .88, 1], [.24, .46, .80, .92, .66, .27, .012]], 40)[:, 1])
    t, a, b = frames(path)
    w = np.linspace(0, 2 * math.pi, n, endpoint=False)
    # A few broad, soft folds that twist gently toward the tip
    fold = 1 + 0.030 * np.sin(w[None] * 6 + 5 * u[:, None]) * np.sin(math.pi * u[:, None])
    v = path[:, None] + (np.maximum(rad, 0.01)[:, None] * fold)[..., None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple((k - 1) * n + j for j in range(n))]
    # Cream tip with clean pointed flames
    saw = np.abs(((w[None] * 6 / (2 * math.pi) + 0.8 * u[:, None]) % 1) * 2 - 1)
    c = smoothstep(-0.012, 0.012, u[:, None] - (0.50 + 0.13 * saw ** 1.3))[..., None]
    fox.tag("tail", fox.mesh("tail", v.reshape(-1, 3), f, "fur", color=(ORANGE + (CREAM - ORANGE) * c).reshape(-1, 3)))
    m = 150000
    size = rad * np.linalg.norm(np.gradient(path, axis=0), axis=1)
    i = np.clip(np.interp(RNG.random(m), np.cumsum(size) / size.sum(), np.arange(k)), 0, k - 1.001)
    j, fr, an = i.astype(int), (i % 1)[:, None], RNG.uniform(0, 2 * math.pi, m)
    mix = lambda q: q[j] * (1 - fr) + q[j + 1] * fr
    nr = np.cos(an)[:, None] * mix(a) + np.sin(an)[:, None] * mix(b)
    uu = i / (k - 1)
    root = mix(path) + nr * (mix(rad[:, None]) * (1 + 0.030 * np.sin(an * 6 + 5 * uu) * np.sin(math.pi * uu))[:, None])
    us = uu + RNG.normal(0, 0.010, m)
    sw = np.abs(((an * 6 / (2 * math.pi) + 0.8 * us) % 1) * 2 - 1)
    cc = smoothstep(-0.012, 0.012, us - (0.50 + 0.13 * sw ** 1.3))[:, None]
    L = np.interp(uu, [0, .15, .5, .9, 1], [.18, .30, .40, .30, .18]) * RNG.uniform(.75, 1.15, m)
    fox.tag("tail", fox.strands("fur_tail", grow(root, nr, mix(t), L, 0.20, k=6), 0.0045, (ORANGE + (CREAM - ORANGE) * cc) * RNG.uniform(0.93, 1.07, (m, 1)), "strand"))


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


def show(name, on):
    o = bpy.data.objects[name]
    o.hide_render = o.hide_viewport = not on


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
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
