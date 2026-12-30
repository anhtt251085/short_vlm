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


ORANGE, CREAM, EARTIP = lin("#FF9226"), lin("#FFEBD8"), lin("#6A3420")
HAIR, NAVY, GREY = lin("#A05430"), lin("#212450"), lin("#6E655B")
RED, WHITE, SHOE = lin("#C90F12"), lin("#F4F0F0"), lin("#5E2F1C")
BROW, FRAME, GOLD, INK = lin("#43241C"), lin("#2A201E"), lin("#D9982F"), lin("#120B0A")
PAW = lin("#F48A1E")


def material(name, color=None, rough=0.6, metal=0.0, sheen=0.0, attr=None, fabric=0.0, coat=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Coat Weight"].default_value = coat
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
            "fur": material("fur_skin", rough=0.8, attr="Col"),
            "strand": material("fur_strands", rough=0.65, attr="Col", sheen=0.2),
            "hair": material("hair", rough=0.42, attr="Col"),
            "navy": material("suit", NAVY, 0.85, sheen=0.12, fabric=0.35),
            "grey": material("waistcoat", GREY, 0.85, sheen=0.2, fabric=0.35),
            "white": material("shirt", WHITE, 0.75, fabric=0.1),
            "red": material("tie", RED, 0.55, fabric=0.12),
            "paw": material("paw", PAW, 0.85, sheen=0.4, fabric=0.3),
            "shoe": material("shoe", SHOE, 0.32, coat=0.35),
            "sole": material("sole", lin("#2E1710"), 0.6),
            "gold": material("gold", GOLD, 0.28, metal=0.9),
            "belt": material("belt", lin("#5A2F18"), 0.45),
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
            "teeth": material("teeth", lin("#FFFDF8"), 0.25, coat=0.4),
            "button": material("button", lin("#4A423C"), 0.4),
        }
        self.groups = {}

    def mesh(self, name, v, f, mat, smooth=True, color=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.asarray(v, float).tolist(), [], [list(map(int, q)) for q in f])
        me.validate()
        if smooth:
            me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        if color is not None:
            a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            a.data.foreach_set("color", np.c_[color, np.ones(len(color))].astype(np.float32).ravel())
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


def wobble(p, s=3.0, seed=0.0):
    """Cheap smooth noise in about -1..1."""
    x, y, z = (p[:, i] * s + seed + i * 1.7 for i in range(3))
    return (np.sin(x * 1.3 + 1.1 * np.sin(y)) + np.sin(y * 1.7 + 1.3 * np.sin(z)) + np.sin(z * 1.5 + 1.2 * np.sin(x))) / 3


def grow(p, nrm, comb, length, lift, k=5, droop=0.0):
    """Strands that leave the skin along the normal and lie down in the comb direction."""
    comb = comb - nrm * np.sum(comb * nrm, 1, keepdims=True)
    comb /= np.maximum(np.linalg.norm(comb, axis=1, keepdims=True), 1e-6)
    comb = comb + RNG.normal(0, 0.09, comb.shape)
    t = np.linspace(0, 1, k)[None, :, None]
    L = np.asarray(length).reshape(-1, 1, 1)
    lift = np.asarray(lift).reshape(-1, 1, 1)
    out = p[:, None] + L * (nrm[:, None] * lift * (t - 0.45 * t ** 2) + comb[:, None] * (0.25 * t + 0.75 * t ** 1.4))
    out[..., 2] -= droop * L[..., 0] * t[0, :, 0] ** 2
    return out


# ------------------------------------------------------------------ head

EYE, EYE_R = V(0.375, -0.545, 6.285), 0.285


def head_sdf(p, mouth=0.0):
    q = p.copy()
    q[..., 0] = np.abs(q[..., 0])
    d = sdf.ellipsoid(q, (0, 0.12, 6.44), (1.00, 0.88, 0.80))
    d = sdf.union(d, sdf.ellipsoid(q, (0, -0.02, 5.93), (1.17, 0.80, 0.55)), 0.30)
    d = sdf.union(d, sdf.cone(q, (0.72, 0.0, 5.90), (1.16, 0.08, 6.00), 0.46, 0.13), 0.20)
    d = sdf.union(d, sdf.ellipsoid(q, (0, -0.72, 5.92), (0.38, 0.50, 0.22)), 0.20)       # muzzle
    d = sdf.union(d, sdf.ellipsoid(q, (0.16, -1.04, 5.86), (0.22, 0.17, 0.15)), 0.09)     # lip pads
    d = sdf.union(d, sdf.ellipsoid(q, (0, -0.68, 5.62 - 0.10 * min(mouth, 1)), (0.40, 0.33, 0.17)), 0.16)  # chin
    d = sdf.cut(d, sdf.ellipsoid(q, EYE + V(0, -0.20, 0), (0.33, 0.20, 0.30)), 0.12)      # eye sockets
    if mouth:
        d = sdf.cut(d, mouth_cavity(q, mouth), 0.025)
    return d


def mouth_cavity(q, mouth):
    """mouth 1: open smile, corners up. mouth 2: worried, corners down."""
    x2 = q[..., 0] ** 2
    if mouth == 1:
        m = sdf.ellipsoid(q, (0, -1.02, 5.80), (0.39, 0.46, 0.33))
        return np.maximum(m, q[..., 2] - (5.725 + 0.95 * x2))
    m = sdf.ellipsoid(q, (0, -1.02, 5.58), (0.27, 0.46, 0.16))
    return np.maximum(m, 5.50 - 1.1 * x2 - q[..., 2])


def mouth_line(n=41):
    x = np.linspace(-0.47, 0.47, n)
    a = np.abs(x)
    z = 5.715 + 0.20 * (a / 0.47) ** 1.9 + 0.028 * np.exp(-(a / 0.05) ** 2)
    return x, z


def head_colour(p):
    """Orange on top, cream on the lower face, with a jagged border."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    edge = 6.02 + 0.05 * smoothstep(0.3, 1.0, x) - 0.62 * smoothstep(0.02, 0.62, y)
    edge = edge - 0.22 * smoothstep(1.08, 1.30, x)
    edge = edge + 0.055 * wobble(p, 9) * smoothstep(0.4, 0.9, x) + 0.02 * wobble(p, 26)
    bridge = (x < 0.17) & (y < -0.6) & (z > 5.97)
    w = smoothstep(-0.025, 0.025, edge - z)
    w[bridge] = 0
    return ORANGE + (CREAM - ORANGE) * w[:, None]


def build_head(fox, density=1.0):
    for state, mouth in (("closed", 0), ("open", 1), ("worried", 2)):
        fn = lambda p, m=mouth: head_sdf(p, m)
        v, f = sdf.mesh(fn, (-1.55, -1.45, 5.15), (1.55, 1.2, 7.4), 0.028)
        col = head_colour(v)
        mirrored = np.c_[np.abs(v[:, 0]), v[:, 1:]].astype(np.float32)
        inside = (mouth_cavity(mirrored, mouth) < 0.02) & (head_sdf(v, 0) < -0.02) if mouth else np.zeros(len(v), bool)
        col[inside] = lin("#6E1A16")
        head = fox.mesh(f"head_{state}", v, f, "fur", color=col)

        n = int(260000 * density)
        p = sample_surface(v, f, n)
        nr = sdf.normals(fn, p)
        x = np.abs(p[:, 0])
        cheek = smoothstep(0.62, 1.2, x) * (1 - smoothstep(6.15, 6.7, p[:, 2]))
        back = smoothstep(0.1, 0.7, p[:, 1])
        muzzle = smoothstep(-0.45, -0.75, p[:, 1])
        L = 0.050 + 0.20 * cheek + 0.08 * back * (1 - cheek) - 0.028 * muzzle
        L *= RNG.uniform(0.7, 1.2, n)
        comb = p - V(0, -1.05, 6.02)
        comb[:, 2] *= 0.75
        tip = smoothstep(0.95, 1.20, x)      # keep the cheek points sleek
        side = np.sign(p[:, :1]) * cheek[:, None]
        comb = comb / np.linalg.norm(comb, axis=1, keepdims=True) + side * V(0.9, 0, 0) + cheek[:, None] * V(0, 0.15, 0.10)
        q = p.copy(); q[:, 0] = x
        keep = np.linalg.norm(q - EYE, axis=1) > EYE_R + 0.035
        mx, mz = mouth_line()
        near = np.min(np.hypot(p[:, None, 0] - mx, p[:, None, 2] - mz), axis=1)
        keep &= ~((p[:, 1] < -0.5) & (near < 0.022))
        keep &= sdf.ellipsoid(p, (0, -1.20, 6.0), (0.21, 0.16, 0.14)) > 0
        if mouth:
            keep &= mouth_cavity(q, mouth) > 0.02
        c = head_colour(p) * RNG.uniform(0.86, 1.12, (n, 1))
        pts = grow(p, nr, comb, L * (1 - 0.35 * tip), (0.28 + 0.10 * cheek) * (1 - 0.6 * tip))
        fur = fox.strands(f"fur_head_{state}", pts[keep], 0.0045, c[keep], "strand")
        fox.tag("head", head, fur)

    build_cheek_tufts(fox, density)
    closed = lambda p: head_sdf(p, 0)
    x, z = mouth_line()
    y = [sdf.front(closed, a, b) for a, b in zip(x, z)]
    line = np.c_[x, np.array(y) - 0.004, z]
    end = np.clip(np.minimum(np.arange(41), 40 - np.arange(41)) / 5, 0.25, 1)
    fox.tag("head", fox.tube("mouth_closed", line, 0.012, "ink", taper=end))
    cz = np.linspace(5.745, 5.93, 8)
    fox.tag("head", fox.tube("lip_split", [(0, sdf.front(closed, 0, a) - 0.002, a) for a in cz], 0.009, "ink"))

    # Teeth and tongue for the open mouth
    tx = np.linspace(-0.27, 0.27, 25)
    upper = 5.745 + 0.95 * tx ** 2
    vv = []
    for drop in (0.0, 0.075):      # top and bottom edge, both set back behind the lip
        z = upper - drop * (1 - 0.5 * (np.abs(tx) / 0.27) ** 3)
        vv += [(x0, sdf.front(closed, x0, zz0 + 0.03) + 0.085, zz) for x0, zz, zz0 in zip(tx, z, upper)]
    ff = [(i, i + 1, i + 26, i + 25) for i in range(24)]
    teeth = fox.mesh("teeth_open", vv, ff, "teeth")
    sol = teeth.modifiers.new("t", "SOLIDIFY"); sol.thickness, sol.offset = 0.03, 0
    tv, tf = sdf.mesh(lambda p: sdf.ellipsoid(p, (0, -0.86, 5.53), (0.20, 0.25, 0.075)), (-0.3, -1.2, 5.4), (0.3, -0.5, 5.65), 0.02)
    fox.tag("head", teeth, fox.mesh("tongue_open", tv, tf, "tongue"),
            fox.mesh("tongue_worried", tv * V(.8, 1, 1) - V(0, 0, 0.03), tf, "tongue"))

    # Nose
    def nose(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0])
        d = sdf.ellipsoid(q, (0, -1.20, 6.045), (0.175, 0.12, 0.075))
        d = sdf.union(d, sdf.ellipsoid(q, (0, -1.20, 5.97), (0.10, 0.11, 0.075)), 0.07)
        return sdf.cut(d, sdf.ellipsoid(q, (0.085, -1.31, 5.985), (0.035, 0.05, 0.026)), 0.02)
    fox.tag("head", fox.mesh("nose", *sdf.mesh(nose, (-0.26, -1.40, 5.82), (0.26, -1.00, 6.18), 0.011), "nose"))
    build_eyes(fox, closed)
    build_ears(fox, density)
    build_glasses(fox)
    build_hair(fox, density)


def build_cheek_tufts(fox, density):
    """Overlapping pointed tufts that fan out from each cheek: orange on top, cream below."""
    pts, col = [], []
    for s in (1, -1):
        for layer, y0 in enumerate((-0.30, -0.16, -0.02, 0.12, 0.26)):
            for u in np.linspace(0, 1, 9):
                u = u + RNG.uniform(-0.04, 0.04)
                z0 = 6.12 - 0.56 * u
                reach = 0.64 - 0.42 * u - 0.035 * abs(layer - 2) + RNG.uniform(-0.05, 0.05)
                sweep = 0.30 + 0.10 * u + RNG.uniform(-0.06, 0.06)      # tufts lie back along the cheek
                x0, rise = 0.84 - 0.05 * u, 0.10 - 0.12 * u + RNG.uniform(-0.03, 0.03)
                g = [(s * x0, y0, z0), (s * (x0 + 0.45 * reach), y0 + 0.22 * sweep, z0 - 0.01),
                     (s * (x0 + 0.80 * reach), y0 + 0.62 * sweep, z0 + 0.35 * rise), (s * (x0 + reach), y0 + 1.1 * sweep, z0 + rise)]
                n = int(1100 * density)
                q = lock(g, 0.085, n, 0.6, k=9, jitter=0.010, prof=(0.5, 1.0, 0.74, 0.30, 0.01))
                pts.append(q)
                col.append(head_colour(q[:, 2] + V(0, 0.14, 0)) * RNG.uniform(0.86, 1.10, (n, 1)))
    fox.tag("head", fox.strands("fur_cheek_tufts", np.concatenate(pts), 0.0045, np.concatenate(col), "strand"))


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


def build_eyes(fox, skin):
    for s, tag in ((1, "L"), (-1, "R")):
        c = EYE * V(s, 1, 1)
        gaze = V(-0.10 * s, -1, 0.0)
        fox.tag("head", fox.mesh(f"eye_white.{tag}", *cap(c, EYE_R, (0, -1, 0), math.pi * 0.98, 40, 30), "eye"))
        for nm, r, ang, mat, d in (("iris", EYE_R + .002, 0.52, "iris", gaze), ("pupil", EYE_R + .004, 0.36, "pupil", gaze),
                                   ("glint", EYE_R + .007, 0.09, "glint", gaze + V(0.17, 0, 0.19))):
            fox.tag("head", fox.mesh(f"eye_{nm}.{tag}", *cap(c, r, d, ang), mat))
        # Lids: thin shells just outside the eyeball. "open" is a slim upper lid, "shut" covers the eye.
        for nm, lo in (("open", 0.84), ("shut", -1.30)):
            u = np.linspace(-1.75, 1.75, 40)
            e = np.linspace(0, 1, 16)
            vv = []
            for k in e:
                for a in u:
                    el = lo - 0.95 * (a / 1.75) ** 2 if nm == "open" else lo
                    el = el + (1.6 - el) * k
                    vv.append(c + (EYE_R + 0.016) * V(math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el)))
            ff = [(i * 40 + j, i * 40 + j + 1, i * 40 + j + 41, i * 40 + j + 40) for i in range(15) for j in range(39)]
            vv = np.array(vv)
            lid = fox.mesh(f"lid_{nm}.{tag}", vv, ff, "fur", color=np.tile(ORANGE * 0.93, (len(vv), 1)))
            m = lid.modifiers.new("t", "SOLIDIFY"); m.thickness = 0.02; m.offset = 1
            if nm == "open":
                j = np.arange(4, 36)
                lash = c + (vv[j] - c) * 1.03
            else:
                j = np.linspace(-1.05, 1.05, 32)
                el = 0.10 - 0.42 * j ** 2
                lash = c + (EYE_R + 0.035) * np.c_[np.sin(j) * np.cos(el), -np.cos(j) * np.cos(el), np.sin(el)]
            w = 0.55 + 0.45 * np.sin(np.linspace(0, math.pi, len(j)))
            fox.tag("head", lid, fox.tube(f"lash_{nm}.{tag}", lash, 0.013 if nm == "open" else 0.024, "ink", taper=w))
        for nm, pts in (("calm", [(0.20, 6.71), (0.36, 6.755), (0.56, 6.72), (0.72, 6.57)]),
                        ("worried", [(0.17, 6.86), (0.32, 6.80), (0.52, 6.68), (0.70, 6.53)]),
                        ("raised", [(0.20, 6.80), (0.36, 6.87), (0.56, 6.84), (0.72, 6.69)])):
            q = spline([(s * a, 0, b) for a, b in pts], 24)
            for r in q:
                r[1] = sdf.front(skin, r[0], r[2]) - 0.035
            taper = np.interp(np.linspace(0, 1, 24), [0, 0.04, 0.35, 0.8, 1], [0.75, 0.95, 1.0, 0.7, 0.2])
            b = fox.tube(f"brow_{nm}.{tag}", q, 0.062, "brow", taper=taper)
            fox.tag("head", b)


def build_ears(fox, density):
    # Outline in the ear's own plane: u across, w up. Taken from the front view.
    edge = spline([(-0.62, 6.42), (-1.00, 6.32), (-1.34, 6.62), (-1.54, 7.05), (-1.56, 7.45), (-1.47, 7.72),
                   (-1.28, 7.63), (-0.98, 7.40), (-0.62, 7.10), (-0.50, 6.75)], 70)
    mid = spline([(-0.80, 6.45), (-0.98, 6.75), (-1.17, 7.10), (-1.36, 7.45), (-1.44, 7.67)], 70)
    for s, tag in ((-1, "R"), (1, "L")):
        for side in ("back", "front"):
            rings, n = 14, len(edge)
            v, col = [], []
            for i in range(rings + 1):
                k = i / rings
                for j, e in enumerate(edge):
                    m = mid[np.argmin(np.abs(mid[:, 1] - np.clip(e[1], 6.5, 7.62)))]
                    x, z = m + (e - m) * k
                    h = smoothstep(7.70, 6.7, z)
                    bulge = (1 - k ** 2) * (0.12 + 0.34 * h)
                    y = 0.24 + 0.05 * (z - 6.4) + (bulge if side == "back" else bulge * 0.70 - 0.02 * k)
                    y += 0.55 * (abs(x) - 0.95)   # turned slightly outwards
                    v.append((-s * x if s > 0 else x, y, z))
                    dark = smoothstep(7.22, 7.42, z + 0.06 * math.sin(j * 2.1))
                    if side == "front" and k < 0.80 and z > 6.62:
                        col.append(CREAM * 0.97)
                    else:
                        col.append(ORANGE + (EARTIP - ORANGE) * dark)
            v, col = np.array(v, np.float32), np.array(col)
            f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
                 for i in range(rings) for j in range(n)]
            if (side == "back") == (s > 0):
                f = [q[::-1] for q in f]
            o = fox.mesh(f"ear_{side}.{tag}", v, f, "fur", color=col)
            fox.tag("head", o)
            tri = np.array([t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
            m = int((9000 if side == "back" else 6500) * density)
            area_v = v[tri]
            w = np.linalg.norm(np.cross(area_v[:, 1] - area_v[:, 0], area_v[:, 2] - area_v[:, 0]), axis=1)
            t = RNG.choice(len(tri), m, p=w / w.sum())
            r1, r2 = np.sqrt(RNG.random((m, 1))), RNG.random((m, 1))
            p = (1 - r1) * area_v[t, 0] + r1 * (1 - r2) * area_v[t, 1] + r1 * r2 * area_v[t, 2]
            c = (1 - r1) * col[tri[t, 0]] + r1 * (1 - r2) * col[tri[t, 1]] + r1 * r2 * col[tri[t, 2]]
            nr = np.tile(V(0, 1 if side == "back" else -1, 0), (m, 1))
            comb = np.tile(V(s * 0.35, 0, 1.0), (m, 1))
            L = np.full(m, 0.09)
            if side == "front":   # long soft tufts from the inner edge
                inner = smoothstep(0.55, 0.0, np.abs(p[:, 0]) - 0.62) * smoothstep(7.5, 7.0, p[:, 2])
                L = 0.07 + 0.22 * inner
                comb = comb + inner[:, None] * V(s * 1.1, 0, -0.2)
            fox.tag("head", fox.strands(f"fur_ear_{side}.{tag}", grow(p, nr, comb, L * RNG.uniform(0.7, 1.2, m), 0.35),
                                        0.0055, c * RNG.uniform(0.88, 1.1, (m, 1)), "strand"))


def build_glasses(fox):
    y = -1.00
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    for s, tag in ((1, "L"), (-1, "R")):
        e = 2 / 2.9
        x = 0.475 + 0.355 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * (1 + 0.05 * np.sin(t))
        z = 6.275 + 0.265 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e
        yy = y + 0.16 * np.clip((x - 0.3) / 0.55, 0, 1) ** 2
        thick = 1 + 0.35 * np.clip(np.sin(t), 0, 1)
        fox.tag("head", fox.tube(f"rim.{tag}", np.c_[s * x, yy, z], 0.024, "frame", closed=True, taper=thick))
        arm = spline([(s * 0.83, y + 0.16, 6.42), (s * 0.95, y + 0.24, 6.43), (s * 1.05, -0.35, 6.42), (s * 1.06, 0.12, 6.36)], 24)
        fox.tag("head", fox.tube(f"temple.{tag}", arm, 0.027, "frame"))
    b = spline([(-0.135, y, 6.35), (-0.07, y - 0.03, 6.395), (0.07, y - 0.03, 6.395), (0.135, y, 6.35)], 16)
    fox.tag("head", fox.tube("bridge", b, 0.027, "frame"))


def lock(guide, radius, n, flat=0.55, k=16, curl=0.0, jitter=0.009, prof=(0.12, 0.8, 1.0, 0.62, 0.04)):
    """A lock of hair: strands packed around a guide path, meeting at the tip."""
    g = spline(guide, k)
    t, a, b = frames(g)
    s = np.linspace(0, 1, k)
    prof = np.interp(s, [0, 0.18, 0.5, 0.8, 1], prof)
    u = RNG.uniform(0, 2 * math.pi, n)
    r = np.sqrt(RNG.uniform(0.25, 1, n))
    ca, sa = (np.cos(u) * r)[:, None], (np.sin(u) * r * flat)[:, None]
    tw = curl * s
    ox, oy = ca * np.cos(tw) - sa * np.sin(tw), ca * np.sin(tw) + sa * np.cos(tw)
    off = (ox[..., None] * a[None] + oy[..., None] * b[None]) * (radius * prof)[None, :, None]
    return g[None] + off + RNG.normal(0, jitter, (n, 1, 3)) * np.linspace(0.6, 1.6, k)[None, :, None]


def build_hair(fox, density):
    locks = []
    # Quiff: roots along the parting on the character's left, sweeping up and over to the right.
    for i, u in enumerate(np.linspace(0, 1, 13)):
        x0, y0 = 0.62 - 0.34 * u, -0.62 + 1.05 * u
        z0 = 7.02 + 0.14 * math.sin(math.pi * u)
        rise = 0.36 - 0.07 * u
        locks.append(([(x0 - 0.02, y0 + 0.30, z0 - 0.22), (x0 - 0.06, y0 + 0.02 - 0.14 * (1 - u), z0 + 0.6 * rise), (x0 - 0.22, y0 - 0.16 * (1 - u), z0 + rise + 0.03),
                       (x0 - 0.55, y0 - 0.22 * (1 - u), z0 + rise + 0.09), (-0.45 - 0.10 * u, y0 - 0.10 * (1 - u), z0 + 0.13),
                       (-0.86 - 0.05 * u, y0 + 0.02, z0 - 0.16 + 0.10 * u), (-1.12 + 0.05 * u, y0 + 0.10, z0 - 0.14 + 0.10 * u)],
                      0.20, 0.6))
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
    for x in np.linspace(-1, 1, 15):
        a = abs(x)
        locks.append(([(0.30 * x, 0.02, 7.28 - 0.05 * a), (0.72 * x, 0.66, 7.20 - 0.12 * a), (0.92 * x, 1.02 - 0.22 * a, 6.72),
                       (0.84 * x, 1.12 - 0.26 * a, 6.25), (0.55 * x, 1.02 - 0.16 * a, 5.92 + 0.18 * a), (0.34 * x, 0.94, 5.70 + 0.30 * a)],
                      0.20, 0.55))
    for x in np.linspace(-0.8, 0.8, 7):
        locks.append(([(0.25 * x - 0.1, -0.25, 7.30), (0.50 * x, 0.30, 7.44), (0.80 * x, 0.82, 7.14), (0.90 * x, 1.10 - 0.14 * abs(x), 6.70), (0.80 * x, 1.14 - 0.18 * abs(x), 6.25), (0.42 * x, 1.00, 5.86 + 0.2 * abs(x))], 0.19, 0.5))
    pts, col, sv, sf = [], [], [], []
    n = int(6500 * density)
    for g, r, flat in locks:
        q = lock(g, r, n, flat, curl=RNG.uniform(-0.5, 0.5))
        pts.append(q)
        path = spline(g, 18); tt, aa, bb = frames(path)
        prof = np.interp(np.linspace(0, 1, 18), [0, 0.18, 0.5, 0.8, 1], [0.12, 0.8, 1.0, 0.62, 0.04]) * r * 0.86
        w = np.linspace(0, 2 * math.pi, 12, endpoint=False)
        o = len(sv) * 216
        sv.append((path[:, None] + prof[:, None, None] * (np.cos(w)[None, :, None] * aa[:, None] + flat * np.sin(w)[None, :, None] * bb[:, None])).reshape(-1, 3))
        sf += [(o + i * 12 + j, o + i * 12 + (j + 1) % 12, o + i * 12 + 12 + (j + 1) % 12, o + i * 12 + 12 + j) for i in range(17) for j in range(12)]
        shade = RNG.uniform(0.90, 1.10) * RNG.uniform(0.74, 1.24, (n, 1))
        col.append(HAIR * shade)
    fox.tag("head", fox.strands("hair", np.concatenate(pts), 0.0032, np.concatenate(col), "hair", tip=0.4))
    sv = np.concatenate(sv)   # solid locks: fill the gaps, and stand in for the strands in GLB exports
    fox.tag("head", fox.mesh("hair_solid", sv, sf, "hair", color=np.tile(HAIR * 0.72, (len(sv), 1))))
    # Scalp under the strands so no orange shows through
    def scalp(p):
        d = sdf.ellipsoid(p, (0, 0.20, 6.62), (0.98, 0.86, 0.72))
        d = np.maximum(d, -(p[..., 2] - (6.98 - 1.35 * smoothstep(-0.55, 0.55, p[..., 1]))))
        return d
    v, f = sdf.mesh(scalp, (-1.1, -0.8, 5.5), (1.1, 1.2, 7.5), 0.04)
    fox.tag("head", fox.mesh("scalp", v, f, "hair", color=np.tile(HAIR * 0.55, (len(v), 1))))


# ------------------------------------------------------------------ clothes

Z = np.array([2.62, 2.9, 3.4, 4.0, 4.5, 4.9, 5.1, 5.25, 5.36, 5.44])
A = np.array([1.00, 0.96, 0.88, 0.90, 0.98, 1.00, 0.88, 0.64, 0.46, 0.38])
B = np.array([0.76, 0.73, 0.67, 0.67, 0.66, 0.58, 0.50, 0.43, 0.39, 0.36])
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
    opening = lambda z: float(np.interp(z, [2.62, 2.72, 2.9, 3.3, 3.9, 4.5, 5.0, 5.3], [0.62, 0.50, 0.42, 0.34, 0.30, 0.35, 0.34, 0.30]))
    zs = np.concatenate([np.linspace(2.62, 3.0, 9), np.linspace(3.08, 5.36, 40)])
    t = "chest"
    fox.tag(t, shell(fox, "jacket", zs, opening, 0.0, "navy", 0.06))
    fox.tag(t, shell(fox, "waistcoat", np.linspace(2.98, 4.95, 36),
                     lambda z: float(np.interp(z, [2.98, 3.12, 4.28, 4.95], [0.16, 0.0, 0.0, 0.40])), -0.075, "grey", 0.03))
    fox.tag(t, shell(fox, "shirt", np.linspace(3.0, 5.34, 30), None, -0.12, "white", 0.02))
    # Shirt collar: a band round the neck and two points
    n, v = 60, []
    for z, r in ((5.24, 0.40), (5.36, 0.385), (5.50, 0.375)):
        for a in np.linspace(0.16, 2 * math.pi - 0.16, n):
            v.append((r * math.sin(a), 0.02 - r * 0.98 * math.cos(a), z + 0.05 * (1 - math.cos(a)) / 2))
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(2) for j in range(n - 1)]
    band = fox.mesh("collar_band", v, f, "white")
    m = band.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = 0.04, 1
    fox.tag(t, band)
    for s in (1, -1):
        pts = np.array([(0.05, -0.41, 5.46), (0.22, -0.38, 5.50), (0.38, -0.22, 5.52),
                        (0.07, -0.50, 5.36), (0.25, -0.50, 5.34), (0.37, -0.45, 5.36),
                        (0.14, -0.60, 5.22), (0.25, -0.66, 4.99), (0.33, -0.62, 5.16)]) * V(s, 1, 1)
        fl = fox.mesh("collar_point", pts, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7)][::s], "white")
        q = fl.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = 3; q.subdivision_type = "SIMPLE"
        m = fl.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = 0.03, 0
        fox.tag(t, fl)
    # Neck
    fox.tag("head", fox.mesh("neck", *sdf.mesh(lambda p: sdf.cone(p, (0, 0.03, 5.0), (0, 0.03, 5.8), 0.33, 0.36),
                                              (-0.5, -0.5, 4.7), (0.5, 0.5, 6.1), 0.05), "white"))
    # Tie
    knot = lambda p: sdf.box(p * V(1, 1, 1) / np.stack([1 + 1.6 * (p[..., 2] - 5.13), 1 + 0 * p[..., 0], 1 + 0 * p[..., 0]], -1), (0, -0.60, 5.13), (0.115, 0.075, 0.10), 0.05)
    fox.tag(t, fox.mesh("tie_knot", *sdf.mesh(knot, (-0.2, -0.75, 4.95), (0.2, -0.45, 5.3), 0.015), "red"))
    rows = [(5.06, .085), (4.9, .115), (4.7, .15), (4.5, .175), (4.36, .18), (4.26, .10), (4.19, .012)]
    zz = np.linspace(5.06, 4.19, 26)
    ww = np.interp(zz, [r[0] for r in rows[::-1]], [r[1] for r in rows[::-1]])
    fox.tag(t, patch(fox, "tie", [(z, -w, w, 0.02) for z, w in zip(zz, ww)], -0.05, "red", 0.045))
    # Lapels with a notch, lying on the jacket edge
    for s in (1, -1):
        zz = np.linspace(3.98, 5.22, 30)
        ow = np.interp(zz, [3.98, 4.3, 4.72, 4.78, 4.80, 4.88, 5.22], [0.02, 0.18, 0.40, 0.42, 0.27, 0.33, 0.20])
        rows = []
        for z, w in zip(zz, ow):
            x0 = opening(z) - 0.02
            rows.append((z, s * x0, s * (x0 + w), 0.0))
        o = patch(fox, "lapel", rows, 0.085, "navy", 0.04)
        fox.tag(t, o)
    # Pocket square, pocket flaps, breast pocket
    fox.tag(t, patch(fox, "breast_pocket", [(4.45, .52, .74, 0), (4.51, .52, .74, 0)], 0.075, "navy", 0.03))
    sq = [(4.50, .55, .72, 0), (4.58, .545, .725, .02), (4.64, .55, .735, .03), (4.69, .60, .73, .03), (4.73, .665, .70, .02)]
    fox.tag(t, patch(fox, "pocket_square", sq, 0.085, "red", 0.04))
    for s in (1, -1):
        fox.tag(t, patch(fox, "pocket_flap", [(3.16, s * .50, s * .84, 0), (3.36, s * .50, s * .84, 0)], 0.085, "navy", 0.035))
    # Buttons
    for z in (3.90, 3.42):
        fox.tag(t, disc(fox, "jacket_button", torso(np.float64(-opening(z) - 0.09), np.float64(z), 0.06), (-0.35, -1, 0), 0.068, "gold", 0.05))
    for z in (4.18, 3.88, 3.58, 3.30):
        fox.tag(t, disc(fox, "waistcoat_button", torso(np.float64(0.04), np.float64(z), -0.045), (0, -1, 0), 0.042, "button"))
    # Belt
    v, n = [], 80
    for z in (2.90, 3.05):
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        v += torso(a, z * np.ones(n), -0.085, by_x=False).tolist()
    belt = fox.mesh("belt", v, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], "belt")
    m = belt.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = 0.05, 1
    y = torso(np.float64(0), np.float64(2.97), -0.02)[1] - 0.02
    buckle = fox.tube("buckle", [(-.12, y, 2.89), (.12, y, 2.89), (.12, y, 3.06), (-.12, y, 3.06)], 0.02, "gold", closed=True)
    fox.tag(t, belt, buckle, fox.tube("buckle_pin", [(-.11, y, 2.975), (.05, y - 0.01, 2.975)], 0.014, "gold"))


SHOULDER, ELBOW, WRIST = V(0.80, 0.0, 4.74), V(1.16, 0.04, 3.90), V(1.26, -0.12, 3.02)
HIP, KNEE, ANKLE = V(0.45, 0.0, 2.75), V(0.50, -0.05, 1.60), V(0.52, 0.02, 0.48)


def build_arms(fox):
    for s, tag in ((1, "L"), (-1, "R")):
        m = V(s, 1, 1)
        path = spline([SHOULDER * m, (SHOULDER + ELBOW) / 2 * m + V(s * .04, 0, 0), ELBOW * m, (ELBOW + WRIST) / 2 * m, WRIST * m], 46)
        t, a, b = frames(path)
        u = np.linspace(0, 1, 46)
        rad = np.interp(u, [0, .25, .5, .8, 1], [.33, .345, .32, .29, .29])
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
        for k, r in ((-0.10, .245), (0.10, .25)):
            for j in range(n):
                w = 2 * math.pi * j / n
                cuff.append(path[-1] + t[-1] * k + r * (math.cos(w) * a[-1] + math.sin(w) * b[-1]))
        cf = fox.mesh(f"cuff.{tag}", cuff, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], "white")
        md = cf.modifiers.new("t", "SOLIDIFY"); md.thickness, md.offset = 0.035, 0
        fox.tag("forearm." + tag, cf)
        for k in range(3):
            c = path[-4 - 4 * k]
            d = V(s * 0.8, -0.6, 0) / 1.0
            fox.tag("forearm." + tag, disc(fox, "cuff_button", c + d * (rad[-4] + 0.0), d, 0.038, "gold"))


def build_hands(fox):
    """Three swappable paws per side: relaxed, open palm, fist. Local frame: fingers -Z, palm -X, thumb -Y."""
    def fingers(q, spec, thumb):
        d = sdf.ellipsoid(q, (0.0, 0.0, -0.30), (0.155, 0.235, 0.27))
        d = sdf.union(d, sdf.cone(q, (0, 0, 0.06), (0, 0, -0.2), 0.17, 0.17), 0.08)
        for chain in spec:
            e = None
            for (a, ra), (b, rb) in zip(chain, chain[1:]):
                c = sdf.cone(q, a, b, ra, rb)
                e = c if e is None else np.minimum(e, c)
            d = sdf.union(d, e, 0.035)
        e = sdf.cone(q, thumb[0], thumb[1], 0.085, 0.09)
        e = np.minimum(e, sdf.cone(q, thumb[1], thumb[2], 0.09, 0.075))
        return sdf.union(d, e, 0.06)

    ys = (-0.165, -0.055, 0.055, 0.16)
    relaxed = [[((0, y, -.42), .085), ((-.02, y * 1.02, -.62), .083), ((-.11, y, -.78 + .05 * abs(i - 1.3)), .072)] for i, y in enumerate(ys)]
    opened = [[((0, y, -.42), .083), ((.02, y * 1.35, -.68), .08), ((.03, y * 1.65, -.90 + .05 * abs(i - 1.3)), .068)] for i, y in enumerate(ys)]
    fist = [[((.05, y, -.42), .095), ((-.04, y, -.56), .095), ((-.19, y, -.48), .088), ((-.19, y, -.32), .08)] for y in ys]
    thumbs = {"relaxed": ((0, -.16, -.16), (-.06, -.29, -.36), (-.10, -.27, -.54)),
              "open": ((0, -.17, -.18), (-.02, -.36, -.34), (-.02, -.47, -.50)),
              "fist": ((-.02, -.18, -.18), (-.17, -.24, -.34), (-.28, -.08, -.42))}
    for s, tag in ((1, "L"), (-1, "R")):
        for name, spec in (("relaxed", relaxed), ("open", opened), ("fist", fist)):
            v, f = sdf.mesh(lambda q: fingers(q, spec, thumbs[name]), (-.45, -.7, -1.1), (.35, .5, .3), 0.02)
            v = v * 1.12 * V(s, 1, 1) + WRIST * V(s, 1, 1) + V(0, 0, -0.10)
            fox.tag("hand." + tag, fox.mesh(f"paw_{name}.{tag}", v, f if s > 0 else f[:, ::-1], "paw"))


def build_legs(fox):
    def trousers(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0])
        d = sdf.ellipsoid(p, (0, 0.0, 2.85), (0.86, 0.62, 0.62))
        leg = np.minimum(sdf.cone(q, HIP, KNEE, 0.46, 0.385), sdf.cone(q, KNEE, ANKLE - V(0, 0, .35), 0.385, 0.335))
        d = sdf.union(d, leg, 0.10)
        fold = 0.009 * np.sin(p[..., 2] * 21 + 3 * q[..., 0] + 2 * p[..., 1]) * np.exp(-((p[..., 2] - 0.72) / 0.28) ** 2)
        fold = fold + 0.010 * np.sin(p[..., 2] * 17 + 4 * p[..., 0]) * np.exp(-((p[..., 2] - 1.65) / 0.25) ** 2)
        crease = -0.018 * np.exp(-((q[..., 0] - 0.50) / 0.035) ** 2) * (p[..., 1] < 0)
        d = np.maximum(d + fold + crease, 0.44 - p[..., 2])
        return np.maximum(d, p[..., 2] - 3.1)
    v, f = sdf.mesh(trousers, (-1.1, -0.85, 0.36), (1.1, 0.85, 3.2), 0.036)
    fox.groups.setdefault("skin_legs", []).append(fox.mesh("trousers", v, f, "navy"))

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
    ov, of = sdf.mesh(sole, (0.1, -1.1, -0.03), (1.0, 0.6, 0.16), 0.022)
    for s, tag in ((1, "L"), (-1, "R")):
        m = V(s, 1, 1)
        fox.tag("foot." + tag, fox.mesh(f"shoe.{tag}", sv * m, sf[:, ::s], "shoe"), fox.mesh(f"sole.{tag}", ov * m, of[:, ::s], "sole"))
        for y in (-0.36, -0.28, -0.20):
            z = [0.10 + max(0, 0) for _ in range(9)]
            x = np.linspace(0.42, 0.66, 9)
            pts = []
            for a in x:
                h = 0.9
                for _ in range(50):
                    h -= float(shoe(np.array([[a, y, h]], np.float32))[0]) * 0.8
                pts.append((s * a, y, h + 0.008))
            fox.tag("foot." + tag, fox.tube("lace", pts, 0.016, "sole"))


# ------------------------------------------------------------------ tail

def build_tail(fox, density):
    """Leaves the back of the jacket, sweeps out to the character's right, and hangs to a point."""
    d = V(-0.84, 0.54, 0)
    prof = [(0.35, 2.75), (0.90, 2.95), (1.45, 2.88), (1.95, 2.52), (2.30, 1.95), (2.36, 1.28)]
    path = spline([d * r + V(0, 0, z) for r, z in prof], 60)
    u = np.linspace(0, 1, 60)
    rad = np.interp(u, [0, .1, .28, .5, .72, .9, 1], [.24, .42, .68, .72, .46, .15, .02])
    t, a, b = frames(path)
    n, v = 40, []
    for i in range(60):
        for j in range(n):
            w = 2 * math.pi * j / n
            v.append(path[i] + rad[i] * (math.cos(w) * a[i] + math.sin(w) * b[i]))
    v = np.array(v, np.float32)
    f = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(59) for j in range(n)])

    def colour(uu, ang):
        edge = 0.50 + 0.07 * np.sin(ang * 5 + 1) + 0.045 * np.sin(ang * 11 + 2) + 0.03 * np.sin(ang * 23)
        w = smoothstep(-0.02, 0.02, uu - edge)
        return ORANGE + (CREAM - ORANGE) * w[:, None]
    uu, aa = np.repeat(u, n), np.tile(2 * math.pi * np.arange(n) / n, 60)
    skin = fox.mesh("tail_skin", v, f, "fur", color=colour(uu, aa))
    m = int(110000 * density)
    w = rad * np.linalg.norm(np.gradient(path, axis=0), axis=1)
    i = np.clip(np.interp(RNG.random(m), np.cumsum(w) / w.sum(), np.arange(60)), 0, 58.999)
    k, fr = i.astype(int), (i % 1)[:, None]
    ang = RNG.uniform(0, 2 * math.pi, m)
    mix = lambda q: q[k] * (1 - fr) + q[k + 1] * fr
    nr = np.cos(ang)[:, None] * mix(a) + np.sin(ang)[:, None] * mix(b)
    p = mix(path) + nr * (rad[k] * (1 - fr[:, 0]) + rad[k + 1] * fr[:, 0])[:, None]
    uf = i / 59
    clump = 0.5 + 0.5 * np.sin(ang * 14 + 6 * np.sin(uf * 20))
    L = (0.34 + 0.10 * clump) * np.interp(uf, [0, .15, .5, .9, 1], [.6, .9, 1.1, .9, .55]) * RNG.uniform(.75, 1.15, m)
    c = colour(uf + RNG.normal(0, 0.012, m), ang) * RNG.uniform(0.84, 1.12, (m, 1))
    fur = fox.strands("fur_tail", grow(p, nr, mix(t).copy(), L, 0.34, k=6, droop=0.10), 0.006, c, "strand")
    fox.tag("tail", skin, fur)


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
                kn = smoothstep(1.80, 1.40, co[:, 2])
                for tag, sd in (("L", left), ("R", 1 - left)):
                    tab[f"thigh.{tag}"] = (1 - hip) * sd * (1 - kn)
                    tab[f"shin.{tag}"] = (1 - hip) * sd * kn
                tab["root"] = hip
                weights(o, tab)
            else:
                b = arm.data.bones[bone]
                o.parent, o.parent_type, o.parent_bone = arm, "BONE", bone
                o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    return arm


# ------------------------------------------------------------------ poses

def _rot(a, b):
    return Vector(a).rotation_difference(Vector(b)).to_matrix()


def _basis(d, n):
    d = Vector(d).normalized(); n = Vector(n); n = (n - d * n.dot(d)).normalized()
    return Matrix((d, n, d.cross(n))).transposed()


# wrist: target; pole: where the elbow points; fingers, palm: directions. Written for the
# character's left (+X); "R" entries are given directly in world space too.
POSES = {
    "idle": dict(
        L=dict(wrist=(1.26, -0.12, 3.02), pole=(2, 0.6, 3.9), fingers=(-0.05, -0.10, -1), palm=(-0.75, 0.66, 0), paw="relaxed"),
        R=dict(wrist=(-1.26, -0.12, 3.02), pole=(-2, 0.6, 3.9), fingers=(0.05, -0.10, -1), palm=(0.75, 0.66, 0), paw="relaxed")),
    "thinking": dict(
        head=(4, -5, 8), eyes=(0.10, 0.22), brows="raised",
        L=dict(wrist=(0.34, -1.02, 5.02), pole=(1.3, -0.9, 3.4), fingers=(-0.45, 0.10, 1), palm=(-0.2, 1, 0), paw="fist"),
        R=dict(wrist=(0.30, -1.02, 4.02), pole=(-1.7, -0.5, 3.4), fingers=(1, -0.05, 0.10), palm=(0, 1, 0), paw="relaxed")),
    "pointing": dict(
        head=(0, 0, 5), mouth="open", brows="raised",
        L=dict(wrist=(2.10, -0.95, 4.55), pole=(1.6, 0.5, 3.2), fingers=(1, -0.25, 0.18), palm=(0.0, -0.45, 1), paw="open")),
    "happy": dict(
        head=(-3, 4, 0), mouth="open", lids="shut", brows="raised",
        L=dict(wrist=(0.78, -1.12, 4.55), pole=(1.7, -0.2, 3.2), fingers=(-0.10, -0.12, 1), palm=(-0.3, 1, 0), paw="fist"),
        R=dict(wrist=(-0.78, -1.12, 4.55), pole=(-1.7, -0.2, 3.2), fingers=(0.10, -0.12, 1), palm=(0.3, 1, 0), paw="fist")),
    "worried": dict(
        head=(5, 0, 0), mouth="worried", brows="worried",
        L=dict(wrist=(0.92, -0.93, 4.70), pole=(1.7, -0.7, 3.0), fingers=(0.05, 0.12, 1), palm=(-0.7, 1, 0), paw="open"),
        R=dict(wrist=(-0.92, -0.93, 4.70), pole=(-1.7, -0.7, 3.0), fingers=(-0.05, 0.12, 1), palm=(0.7, 1, 0), paw="open")),
    "celebrate": dict(
        head=(-6, 6, 0), mouth="open", brows="raised", lift=0.75, lean=(4, 6),
        L=dict(wrist=(2.12, -0.25, 6.05), pole=(2.4, 0.3, 4.6), fingers=(0.25, 0, 1), palm=(0, -1, 0), paw="fist"),
        R=dict(wrist=(-2.12, -0.25, 6.05), pole=(-2.4, 0.3, 4.6), fingers=(-0.25, 0, 1), palm=(0, -1, 0), paw="fist"),
        legs={"thigh.L": (-34, -16), "shin.L": (62, 0), "thigh.R": (-6, 20), "shin.R": (66, 0)}),
}


def apply_pose(arm, name):
    """Set the skeleton, paws, mouth, lids, brows, and gaze for one story pose."""
    spec = POSES[name]
    pb, upd = arm.pose.bones, bpy.context.view_layer.update
    for b in pb:
        b.matrix_basis = Matrix()
    arm.location = (0, 0, spec.get("lift", 0.0))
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
        for kind in ("relaxed", "open", "fist"):
            show(f"paw_{kind}.{tag}", kind == paw)
    for bone, (bx, by) in spec.get("legs", {}).items():
        m = pb[bone].matrix.copy()
        r = Matrix.Rotation(math.radians(by), 3, "Y") @ Matrix.Rotation(math.radians(bx), 3, "X")
        pb[bone].matrix = Matrix.Translation(m.translation) @ (r @ m.to_3x3()).to_4x4()
        upd()
    mouth, shut = spec.get("mouth", "closed"), spec.get("lids") == "shut"
    for k in ("closed", "open", "worried"):
        for n in ("head", "fur_head", "mouth", "teeth", "tongue"):
            if f"{n}_{k}" in bpy.data.objects:
                show(f"{n}_{k}", k == mouth)
    for tag in "LR":
        for k in ("open", "shut"):
            show(f"lid_{k}.{tag}", (k == "shut") == shut)
            show(f"lash_{k}.{tag}", (k == "shut") == shut)
        for k in ("calm", "worried", "raised"):
            show(f"brow_{k}.{tag}", k == spec.get("brows", "calm"))
        gx, gz = spec.get("eyes", (0, 0))
        c = Vector(EYE * V(1 if tag == "L" else -1, 1, 1))
        for part in ("iris", "pupil", "glint"):
            r = (Matrix.Rotation(gx * 1.6, 4, "Z") @ Matrix.Rotation(-gz * 1.6, 4, "X"))
            bpy.data.objects[f"eye_{part}.{tag}"].matrix_basis = Matrix.Translation(c) @ r @ Matrix.Translation(-c)
    upd()


def show(name, on):
    o = bpy.data.objects[name]
    o.hide_render = o.hide_viewport = not on


def build(density=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fox = Fox()
    build_head(fox, density)
    build_torso(fox)
    build_arms(fox)
    build_hands(fox)
    build_legs(fox)
    build_tail(fox, density)
    arm = build_rig(fox)
    apply_pose(arm, "idle")
    return fox, arm
