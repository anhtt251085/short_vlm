"""Building blocks for sets and objects: rounded boxes, cylinders, turned shapes, tubes, cloth, and text.

Colours are hex strings. Finishes: matt (default), shiny, metal, glow, glass, fabric.
"""

import math
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from fox_model import lin, material, spline

FINISH = {"matt": dict(rough=0.65), "shiny": dict(rough=0.3, coat=0.5), "metal": dict(rough=0.25, metal=0.85, coat=0.3), "glow": dict(rough=0.5, emit=2.2),
          "soft": dict(rough=0.6, emit=0.6), "lit": dict(rough=0.6, emit=0.85), "ember": dict(rough=0.7, emit=0.34), "lamp": dict(rough=0.6, emit=0.62), "fabric": dict(rough=0.9, sheen=0.4, fabric=0.12), "glass": dict(rough=0.05, coat=1.0), "mirror": dict(rough=0.04, metal=1.0)}


# Finishes with a pattern, for sets that should look built and not painted.
# (pattern, stretch in x y z, how much darker and lighter, roughness, metal, coat, bump)
TEXTURED = {
    "wood": ("grain", (14, 14, .9), (.62, 1.16), .42, 0, .15, .10), "woodx": ("grain", (.9, 14, 14), (.62, 1.16), .42, 0, .15, .10), "woody": ("grain", (14, .9, 14), (.62, 1.16), .30, 0, .35, .06),
    "marble": ("veins", (1.5, 1.5, 1.5), (.55, 1.0), .12, 0, .6, 0), "terrazzo": ("chips", (26, 26, 26), (.55, 1.12), .22, 0, .4, 0), "stone": ("cloud", (5, 5, 5), (.72, 1.12), .8, 0, 0, .5),
    "plaster": ("cloud", (1.6, 1.6, 1.6), (.93, 1.04), .85, 0, 0, .10), "concrete": ("cloud", (2.4, 2.4, 2.4), (.8, 1.08), .7, 0, 0, .15), "brass": ("cloud", (6, 6, 6), (.9, 1.05), .24, 1, 0, 0),
    "velvet": ("cloud", (9, 9, 9), (.75, 1.15), .85, 0, 0, .15), "leather": ("chips", (60, 60, 60), (.86, 1.05), .38, 0, .25, .25), "linen": ("cloud", (70, 70, 70), (.88, 1.05), .95, 0, 0, .25),
    "leafy": ("cloud", (4, 4, 4), (.6, 1.25), .4, 0, .2, 0), "lacquer": ("cloud", (3, 3, 3), (.85, 1.1), .12, 0, 1, 0)}


def textured(name, colour, finish):
    kind, stretch, (low, high), rough, metal, coat, bump = TEXTURED[finish]
    m = material(name, lin(colour), rough=rough, metal=metal, coat=coat, sheen={"velvet": .5, "linen": .12}.get(finish, 0))
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    co, info, shift, mp = (n.new("ShaderNode" + k) for k in ("TexCoord", "ObjectInfo", "VectorMath", "Mapping"))
    mul = n.new("ShaderNodeVectorMath"); mul.operation = "SCALE"; mul.inputs[0].default_value = (7.3, 5.1, 9.7)
    l.new(info.outputs["Random"], mul.inputs["Scale"])                         # no two boards have the same grain
    l.new(co.outputs["Object"], shift.inputs[0]); l.new(mul.outputs[0], shift.inputs[1]); l.new(shift.outputs[0], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = stretch
    z = n.new("ShaderNodeTexVoronoi" if kind == "chips" else "ShaderNodeTexNoise")
    z.inputs["Scale"].default_value = 1
    if kind != "chips":
        z.inputs["Detail"].default_value = 7 if kind != "cloud" else 4
        z.inputs["Distortion"].default_value = {"grain": .7, "veins": 1.6}.get(kind, 0)
    l.new(mp.outputs[0], z.inputs["Vector"])
    fac = z.outputs["Color"] if kind == "chips" else z.outputs["Fac"] if "Fac" in z.outputs else z.outputs[0]
    ramp = n.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    c = np.array(lin(colour), float)
    at = {"grain": (.32, .68), "veins": (.485, .55), "chips": (0, 1), "cloud": (.3, .7)}[kind]
    e[0].position, e[1].position = at
    e[0].color, e[1].color = (*np.clip(c * low, 0, 1), 1), (*np.clip(c * high, 0, 1), 1)
    if kind == "veins":                                                        # thin dark lines in a light stone
        k = e.new(.43); k.color = (*np.clip(c * high, 0, 1), 1)
    l.new(fac, ramp.inputs[0])
    tone = n.new("ShaderNodeHueSaturation")
    if kind == "grain":
        r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .78, 1.16
        l.new(info.outputs["Random"], r.inputs[0]); l.new(r.outputs[0], tone.inputs["Value"])
    l.new(ramp.outputs[0], tone.inputs["Color"]); l.new(tone.outputs[0], b.inputs["Base Color"])
    if bump:
        u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, .01
        l.new(fac, u.inputs["Height"]); l.new(u.outputs[0], b.inputs["Normal"])
    return m


def paint(colour, finish="matt"):
    name = f"{colour}_{finish}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if finish in TEXTURED:
        return textured(name, colour, finish)
    m = material(name, lin(colour), **FINISH[finish])
    if finish == "glass":
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Alpha"].default_value = 0.25
    return m


def gradient(low, high):
    """A material that gives its own light, from one colour at the bottom to another at the top."""
    m = bpy.data.materials.new("sky"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    t, x, r, e, o = (n.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "ValToRGB", "Emission", "OutputMaterial"))
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*lin(low), 1), (*lin(high), 1)
    l.new(t.outputs["Generated"], x.inputs[0]); l.new(x.outputs["Z"], r.inputs[0]); l.new(r.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
    return m


def add(me, colour, finish="matt", smooth=True, name="part"):
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(paint(colour, finish))
    bpy.context.scene.collection.objects.link(o)
    return o


def turn(o, rot, at):
    """Rotate in degrees about the object's own centre, then place it."""
    o.rotation_euler = [math.radians(a) for a in rot]
    o.location = at
    return o


def box(at, size, colour, finish="matt", r=0.02, rot=(0, 0, 0)):
    """A box with rounded edges. `size` is the full width, depth, and height."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    r = min(r, min(size) * 0.45)
    if r > 0.001:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=3, affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new("box")
    bm.to_mesh(me); bm.free()
    o = add(me, colour, finish, name="box")
    w = o.modifiers.new("n", "WEIGHTED_NORMAL"); w.keep_sharp = False
    return turn(o, rot, at)


def lathe(at, profile, colour, finish="matt", rot=(0, 0, 0), n=40):
    """A shape turned on a wheel: profile is a list of (radius, height)."""
    p = np.array(profile, float)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    v = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:], n, 1)], -1).reshape(-1, 3)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple(range((len(p) - 1) * n, len(p) * n))]
    me = bpy.data.meshes.new("lathe")
    me.from_pydata(v.tolist(), [], f)
    o = add(me, colour, finish, name="lathe")
    for q in me.polygons:
        q.use_smooth = len(q.vertices) == 4
    me.set_sharp_from_angle(angle=math.radians(35))
    return turn(o, rot, at)


def cyl(at, r, h, colour, finish="matt", rot=(0, 0, 0), bevel=0.012):
    b = min(bevel, r * 0.4, h * 0.4)
    return lathe(at, [(r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2)], colour, finish, rot)


def ball(at, size, colour, finish="matt", rot=(0, 0, 0)):
    """An ellipsoid; `size` is a radius or three radii."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=22, radius=1)
    bmesh.ops.scale(bm, vec=(size,) * 3 if np.isscalar(size) else size, verts=bm.verts)
    me = bpy.data.meshes.new("ball")
    bm.to_mesh(me); bm.free()
    return turn(add(me, colour, finish, name="ball"), rot, at)


def tube(pts, r, colour, finish="matt", closed=False, smooth=True, taper=None):
    """A round line through the points."""
    pts = np.asarray(pts, float)
    if smooth and len(pts) > 2 and not closed:
        pts = np.asarray(spline([tuple(p) for p in pts], len(pts) * 8))
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 5, True
    s = cu.splines.new("POLY")
    s.points.add(len(pts) - 1)
    s.points.foreach_set("co", np.c_[pts, np.ones(len(pts))].ravel())
    if taper:
        s.points.foreach_set("radius", np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(taper)), taper))
    s.use_cyclic_u, s.use_smooth = closed, True
    o = bpy.data.objects.new("tube", cu)
    cu.materials.append(paint(colour, finish))
    bpy.context.scene.collection.objects.link(o)
    return o


def plate(outline, depth, colour, finish="matt", at=(0, 0, 0), rot=(0, 0, 0), r=0.01):
    """A flat shape cut from a sheet: outline is a list of (x, z), facing the camera."""
    cu = bpy.data.curves.new("plate", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", depth / 2, r, 2
    s = cu.splines.new("POLY")
    s.points.add(len(outline) - 1)
    s.points.foreach_set("co", np.array([(x, z, 0, 1) for x, z in outline], float).ravel())
    s.use_cyclic_u = True
    o = bpy.data.objects.new("plate", cu)
    cu.materials.append(paint(colour, finish))
    bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = "XYZ"
    return turn(o, (90 + rot[0], rot[1], rot[2]), at)


def sheet(fn, nu, nv, colour, finish="fabric", thick=0.015):
    """A surface from fn(u, v) -> (x, y, z), with u and v from 0 to 1. For cloth, roofs, and hills."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    p = np.stack(np.broadcast_arrays(*fn(u, v), u)[:3], -1).reshape(-1, 3)
    me = bpy.data.meshes.new("sheet")
    me.from_pydata(p.tolist(), [], [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu - 1)])
    o = add(me, colour, finish, name="sheet")
    if thick:
        m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = thick
    return o


FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def text(t, at, size, colour, finish="matt", rot=(0, 0, 0), depth=0.01):
    cu = bpy.data.curves.new("text", "FONT")
    for f in FONTS:
        try:
            cu.font = bpy.data.fonts.load(f, check_existing=True)
            break
        except RuntimeError:
            continue
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = t, size, depth, "CENTER", "CENTER"
    o = bpy.data.objects.new("text", cu)
    cu.materials.append(paint(colour, finish))
    bpy.context.scene.collection.objects.link(o)
    return turn(o, (90 + rot[0], rot[1], rot[2]), at)


def light(at, power, colour="#FFD9A0", size=0.25, aim=None):
    li = bpy.data.lights.new("lamp", "AREA" if aim else "POINT")
    li.energy, li.color = power, lin(colour)
    if aim:
        li.size = size
    else:
        li.shadow_soft_size = size
    o = bpy.data.objects.new("lamp", li)
    o.location = at
    if aim:
        o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def rand(*key):
    """Repeatable random numbers for this name."""
    return np.random.default_rng(zlib.crc32(repr(key).encode()))


def circle(r, n=32, x=0.0, z=0.0, rz=None):
    return [(x + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def rounded(w, h, r, n=6):
    """Outline of a rounded rectangle."""
    return [(sx * (w / 2 - r) + r * math.cos(a), sz * (h / 2 - r) + r * math.sin(a))
            for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, n))]
