"""Turns the worldwide cast into reusable actors, and moves them.

  python rig.py build --out ../../assets/actors            sculpt, rig and save pip.blend, otto.blend, miso.blend
  python rig.py poses --who otto --actors ../../assets/actors --out out      a test sheet of poses and faces

Each .blend holds one character with a skeleton. Face controls are sliders (custom properties) on the skeleton, so they
also work by hand in Blender: blink, lids, squint, worry, gaze_x, gaze_y, and the mouth (open, round, wide, smile).

In a script:
  a = Actor.load("otto.blend"); a.place((0, 0, 0), heading=20, scale=1.1)
  a.face(blink=0, open=.6); a.turn("head", nod=5, tilt=-4, yaw=10); a.reach("arm1", points, under=(0, -1, 0))
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from scipy import ndimage

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import trio  # noqa: E402
from fox_model import smoothstep, spline  # noqa: E402

COSTUMES = ("boss", "courier", "banker", "cat")
LOOK = {"pip": "A", "otto": "B", "miso": "C"}
CH = 16                                                                    # bones in a tentacle
AT = 1 - (1 - np.linspace(0, 1, CH + 1)) ** 1.35                           # closer together towards the tip, where it curls
FACE = {"blink": (0, 0, 1), "lids": (0, -30, 40), "squint": (0, -20, 40), "worry": (0, -30, 30), "gaze_x": (0, -40, 40), "gaze_y": (0, -30, 30),
        "open": (0, 0, 1.3), "round": (0, 0, 1), "wide": (0, 0, 1), "smile": (0, -1, 1), "brow": (0, -1, 1)}


# ------------------------------------------------------------------ building

def skeleton(name, table):
    """table: bone -> (head, tail, parent, direction its Z axis faces)."""
    arm = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for b, (head, tail, parent, z) in table.items():
        e = arm.data.edit_bones.new(b)
        e.head, e.tail = Vector(head), Vector(tail)
        e.align_roll(Vector(z))
        if parent:
            e.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in arm.pose.bones:
        b.rotation_mode = "QUATERNION"
    for k, (v, lo, hi) in FACE.items():
        arm[k] = float(v)
        arm.id_properties_ui(k).update(min=lo, max=hi, soft_min=lo, soft_max=hi)
    arm.show_in_front = True
    return arm


def weigh(o, arm, weights):
    """weights: bone -> array with one number per vertex."""
    total = np.maximum(sum(weights.values()), 1e-6)
    for b, w in weights.items():
        q = np.round(w / total * 2000).astype(int)                          # coarser steps show as terraces on the skin
        g = o.vertex_groups.new(name=b)
        order = np.argsort(q, kind="stable")
        order = order[q[order] > 0]
        for same in np.split(order, np.flatnonzero(np.diff(q[order])) + 1) if len(order) else ():
            g.add(same.tolist(), q[same[0]] / 2000, "REPLACE")
    o.parent = arm
    m = o.modifiers.new("skeleton", "ARMATURE"); m.object = arm


def chain_weights(t, name, at=AT):
    """Share each vertex smoothly between three neighbouring bones of a chain; t runs from 0 to 1 along it."""
    n = len(at) - 1
    u = np.interp(t, (at[1:] + at[:-1]) / 2, np.arange(n))
    out = {}
    for j in range(n):
        d = np.abs(u - j)
        out[f"{name}.{j}"] = np.where(d < .5, .75 - d ** 2, .5 * np.clip(1.5 - d, 0, 1) ** 2)
    return out


def nearest(p, path):
    """Where along a path each point is (0 to 1, without steps), and how far from it."""
    k = np.concatenate([np.argmin(((a[:, None] - path[None]) ** 2).sum(-1), 1) for a in np.array_split(p, len(p) // 4000 + 1)])
    best, at = np.full(len(p), 9.), np.zeros(len(p))
    for side in (-1, 0):                                                   # the piece of path before and after the nearest point
        i = np.clip(k + side, 0, len(path) - 2)
        a, ab = path[i], path[i + 1] - path[i]
        t = np.clip(((p - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
        d = np.linalg.norm(p - a - ab * t[:, None], axis=1)
        at, best = np.where(d < best, i + t, at), np.minimum(d, best)
    return at / (len(path) - 1), best


def hang(o, arm, bone):
    """Attach an object to one bone without moving it."""
    m = o.matrix_basis.copy()
    b = arm.data.bones[bone]
    o.parent, o.parent_type, o.parent_bone = arm, "BONE", bone
    o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    o.matrix_basis = m


def drive(target, path, index, expr, arm, /, **props):
    """Tie a value to sliders: `expr` uses the names in `props`, which point at the sliders."""
    d = (target.driver_add(path, index) if index is not None else target.driver_add(path)).driver
    for v, p in props.items():
        k = d.variables.new(); k.name = v
        k.targets[0].id, k.targets[0].data_path = arm, f'["{p}"]'
    d.type, d.expression = "SCRIPTED", expr


def drive_eye(e, arm):
    s, turn, up, low, roll = e["side"], e["turn"], e["upper"], e["lower"], e["roll"]
    for o in e.children:
        if o.name.startswith("eyeball"):
            drive(o, "rotation_euler", 0, "radians(-y)", arm, y="gaze_y")
            drive(o, "rotation_euler", 2, f"radians(x-({turn * s}))", arm, x="gaze_x")
        elif o.name.startswith("lid_up"):
            drive(o, "rotation_euler", 0, f"radians(-(({up}+l)*(1-b)-16*b))", arm, b="blink", l="lids")
            drive(o, "rotation_euler", 1, f"radians(({roll * s}+w*({s}))*(1-b))", arm, b="blink", w="worry")
        elif o.name.startswith("lid_low"):
            drive(o, "rotation_euler", 0, f"radians(180+({low}-q)*(1-b)+13*b)", arm, b="blink", q="squint")


def mouths(o, arm, closed, shapes):
    """The mouth is sculpted open. Store it closed, with one shape per mouth on top of that."""
    me = o.data
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    base = closed(v)
    me.vertices.foreach_set("co", base.ravel())
    o.shape_key_add(name="closed")
    for k, fn in shapes.items():
        b = o.shape_key_add(name=k, from_mix=False)
        b.data.foreach_set("co", fn(v).astype(np.float32).ravel())
        b.slider_min, b.slider_max = -1, 1.5
        drive(b, "value", None, "k", arm, k=k)


def points(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def solid(o):
    """Turn a tube into a mesh, so it can bend."""
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(o.matrix_basis)
    n = bpy.data.objects.new(o.name, me)
    bpy.context.scene.collection.objects.link(n)
    for k in o.keys():
        n[k] = o[k]
    bpy.data.objects.remove(o)
    return n


def finish(root, arm, skins):
    """Everything that is not skin hangs from the bone named on it."""
    for o in list(root.children):
        if o.type == "CURVES":
            o.parent = arm
        elif o.name.split(".")[0] in skins:
            weigh(o, arm, skins[o.name.split(".")[0]](o))
        elif o.get("bone") in ("strap", "neck", "tuft"):
            bone = o["bone"]
            o = solid(o)
            weigh(o, arm, skins[bone](o))
        else:
            if "side" in o:
                drive_eye(o, arm)
            hang(o, arm, o.get("bone") or "head")
    bpy.data.objects.remove(root)


def build_pip(hair):
    root, _ = trio.pip(LOOK["pip"], rig=True, hair=hair)
    I, W = trio.INFO["pip"], trio.INFO["wings"]
    H, top = I["head"], I["top"]
    k = np.array(I["beak"], float)
    F = (0, -1, 0)
    T = {"root": ((0, 0, 0), (0, 0, .10), None, F), "body": ((0, .01, .10), (0, .01, .44), "root", F), "chest": ((0, .01, .44), (0, 0, .67), "body", F),
         "head": ((0, 0, .67), (0, 0, 1.08), "chest", F), "tuft": ((0, 0, top - .01), (.03, -.02, top + .12), "head", F),
         "jaw": (k + (0, .07, -.010), k + (0, -.07, -.022), "head", (0, 0, 1)), "bag": (np.array(I["bag"]) + (0, 0, .09), np.array(I["bag"]) - (0, 0, .03), "body", F)}
    for s, side in ((1, "L"), (-1, "R")):
        T[f"foot.{side}"] = ((s * .125, -.06, .05), (s * .15, -.20, .03), "root", (0, 0, 1))
        p = spline(list(W[side]), 7)[::2]
        for j in range(3):
            T[f"wing.{side}.{j}"] = (p[j], p[j + 1], "chest", (-s, 0, 0))
    arm = skeleton("pip", T)

    def trunk(o):
        p = points(o)
        z, a = p[:, 2], smoothstep(.30, .56, p[:, 2])
        b, t = smoothstep(.58, .80, z), smoothstep(top + .005, top + .05, z)
        return {"body": 1 - a, "chest": a * (1 - b), "head": b * (1 - t), "tuft": t}

    def wing(o):
        side = o["bone"][-1]
        e = W[side]
        return chain_weights(nearest(points(o), spline(list(e), 60))[0], f"wing.{side}", np.linspace(0, 1, 4))

    for o in root.children:
        if "brow" in o:
            s = o["brow"]
            m = solid(o)
            p = points(m); c = (p.min(0) + p.max(0)) / 2
            m.data.transform(Matrix.Translation([-float(x) for x in c])); m.location = c; m.parent = root
            drive(m, "rotation_euler", 1, f"radians({s}*w*1.1)", arm, w="worry")
            drive(m, "location", 2, f"{c[2]:.5f}+.030*r", arm, r="brow")
        elif "throat" in o:                                                 # comes forward and grows, so no feathers show inside the open beak
            m = solid(o)
            p = points(m); c = (p.min(0) + p.max(0)) / 2
            m.data.transform(Matrix.Translation([-float(x) for x in c])); m.location = c; m.parent = root
            drive(m, "location", 1, f"{c[1]:.5f}-.020*o-.010*r", arm, o="open", r="round")
            drive(m, "location", 2, f"{c[2]:.5f}-.014*o", arm, o="open")
            drive(m, "scale", 0, "1+.12*o", arm, o="open")
            drive(m, "scale", 2, "1+.42*o+.15*r", arm, o="open", r="round")
    finish(root, arm, {"pip_body": trunk, "pip_wing": wing, "strap": trunk})
    j = arm.pose.bones["jaw"]
    j.rotation_mode = "XYZ"
    drive(j, "rotation_euler", 0, "-radians(30*o+9*r+5*w)", arm, o="open", r="round", w="wide")
    drive(j, "scale", 0, "1-.25*r+.10*w", arm, r="round", w="wide")
    return arm


def build_otto(hair):
    root, _ = trio.otto(LOOK["otto"], rig=True)
    I = trio.INFO["otto"]
    F = (0, -1, 0)
    T = {"root": ((0, 0, 0), (0, 0, .12), None, F), "body": ((0, 0, .22), (0, 0, .50), "root", F), "head": ((0, 0, .50), (0, 0, .82), "body", F), "bulb": ((0, .03, .82), (0, .12, 1.2), "head", F)}
    paths = [np.array([np.interp(AT, np.linspace(0, 1, 60), p[:, a]) for a in range(3)]).T for p in I["arms"]]
    for i, p in enumerate(paths):
        for j in range(CH):
            T[f"arm{i}.{j}"] = (p[j], p[j + 1], "body", (0, 0, -1))
    arm = skeleton("otto", T)

    def skin(o):
        """Weights are worked out on a grid in space and blurred there, so the skin bends without ripples."""
        p = points(o)
        lo, step = p.min(0) - .08, .026
        ax = [np.arange(lo[k], p[:, k].max() + .08, step) for k in range(3)]
        g = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
        at = ((p - lo) / step).T
        out = {}
        for k, w in share_out(g.reshape(-1, 3)).items():
            w = ndimage.gaussian_filter(w.reshape(g.shape[:3]).astype(np.float32), 1.3, mode="nearest")
            out[k] = np.clip(ndimage.map_coordinates(w, at, order=3, mode="nearest"), 0, 1)
        return out

    def share_out(p):
        near = [nearest(p, a) for a in I["arms"]]
        t, d = np.stack([n[0] for n in near]), np.stack([n[1] for n in near])
        share = np.exp(-(d - d.min(0)) / .022) * smoothstep(.02, .30, t)   # between two arms, follow both
        limb = smoothstep(.10, .36, (t * share).sum(0) / np.maximum(share.sum(0), 1e-6)) * smoothstep(.54, .34, p[:, 2])
        share /= np.maximum(share.sum(0), 1e-6)
        h, b = smoothstep(.44, .58, p[:, 2]), smoothstep(.80, 1.02, p[:, 2])
        out = {"body": (1 - limb) * (1 - h), "head": (1 - limb) * h * (1 - b), "bulb": (1 - limb) * h * b}
        for a in range(8):
            out |= {k: v * limb * share[a] for k, v in chain_weights(t[a], f"arm{a}").items()}
        return out

    def cups(o):
        a, t = I["cups"].T
        return {k: v * (a == i) for i in range(8) for k, v in chain_weights(t, f"arm{i}").items()}

    finish(root, arm, {"otto_body": skin, "otto_cups": cups})
    m = I["mouth"]
    o = next(o for o in arm.children if o.name.startswith("otto_body"))
    mouths(o, arm, lambda v: m.move(v, .094, .0012, .0012), {
        "open": lambda v: m.move(v, .084, .020, .070), "round": lambda v: m.move(v, .046, .030, .042, lift=-.006),
        "wide": lambda v: m.move(v, .108, .012, .022, curl=.5), "smile": lambda v: m.move(v, .102, .0012, .0012, curl=2.2, skew=.05)})
    t = trio.ball((0, -.150, .512), (.046, .060, .020), "#E8607C", "shiny"); t.name = "tongue"
    hang(t, arm, "head")
    drive(t, "location", 2, ".535-.040*o", arm, o="open")
    for w in COSTUMES:                                                     # every costume is in the file, switched off
        r_ = trio.empty(f"wear_{w}")
        trio.disguise(r_, w, I["head"], I["body"])
        for o in list(r_.children):
            hang(o, arm, o.get("bone") or "head")
            for q in (o, *o.children_recursive):
                q["costume"], q.hide_render, q.hide_viewport = w, True, True
        bpy.data.objects.remove(r_)
    return arm


def build_miso(hair):
    root, _ = trio.miso(LOOK["miso"], rig=True, hair=hair)
    I = trio.INFO["miso"]
    F = (0, -1, 0)
    tail, w = I["tail"], I["watch"]
    tp = np.array([np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, len(tail)), tail[:, a]) for a in range(3)]).T
    T = {"root": ((0, 0, 0), (0, 0, .08), None, F), "body": ((0, .08, .06), (0, .05, .36), "root", F), "chest": ((0, .05, .36), (0, -.03, .62), "body", F),
         "head": ((0, -.02, .64), (0, -.05, 1.05), "chest", F), "watch": (w, w - (0, .01, .15), "chest", F)}
    for j in range(8):
        T[f"tail.{j}"] = (tp[j], tp[j + 1], "body", (0, 0, 1))
    legs = {}
    for s, side in ((1, "L"), (-1, "R")):
        T[f"ear.{side}"] = ((s * .165, -.01, 1.02), (s * .240, .02, 1.20), "head", F)
        legs[side] = np.array([(s * .090, -.115, .42), (s * .086, -.150, .27), (s * .082, -.185, .12), (s * .082, -.235, .035)])
        for j in range(3):
            T[f"leg.{side}.{j}"] = (legs[side][j], legs[side][j + 1], "chest", (0, 1, 0))
    arm = skeleton("miso", T)

    def skin(o):
        p = points(o)
        x, y, z = p.T
        q = np.c_[np.abs(x), y, z].astype(np.float32)
        a, h = smoothstep(.28, .46, z), smoothstep(.60, .70, z)
        e = smoothstep(1.02, 1.07, z) * smoothstep(.03, .008, I["ear"](q))
        return {"body": (1 - a), "chest": a * (1 - h), "head": h * (1 - e), "ear.L": h * e * (x > 0), "ear.R": h * e * (x < 0)}

    def leg(o):
        side = o["bone"][-1]
        return chain_weights(nearest(points(o), spline(list(legs[side]), 40))[0], f"leg.{side}", np.linspace(0, 1, 4))

    def tail_(o):
        return chain_weights(nearest(points(o), tail)[0], "tail", np.linspace(0, 1, 9))

    def neck(o):
        return {"chest": np.ones(len(o.data.vertices))}

    finish(root, arm, {"miso_body": skin, "miso_leg": leg, "miso_tail": tail_, "neck": neck})
    m = I["mouth"]
    o = next(o for o in arm.children if o.name.startswith("miso_body"))
    mouths(o, arm, I["closed"], {"open": lambda v: m.move(v, .046, .0006, .044, fall=.045), "round": lambda v: m.move(v, .026, .001, .026, fall=.045),
                                 "wide": lambda v: m.move(v, .058, .0006, .016, fall=.045), "smile": lambda v: m.move(v, .056, .0004, .0004, curl=1.6, fall=.045)})
    return arm


BUILD = {"pip": build_pip, "otto": build_otto, "miso": build_miso}


def save(who, out, hair):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    trio.RNG = np.random.default_rng(4)
    arm = BUILD[who](hair)
    col = bpy.data.collections.new(who)
    bpy.context.scene.collection.children.link(col)
    for o in list(bpy.context.scene.collection.objects):
        bpy.context.scene.collection.objects.unlink(o)
        col.objects.link(o)
    bpy.data.orphans_purge(do_recursive=True)
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str((out / f"{who}.blend").resolve()), compress=True)
    print(who, len(arm.data.bones), "bones", round((out / f"{who}.blend").stat().st_size / 1e6, 1), "MB")


# ------------------------------------------------------------------ moving

def resample(p, n):
    """n + 1 points along a path, spaced like the bones of a chain."""
    p = np.asarray(p, float)
    p = spline(list(p), 120) if len(p) > 2 else np.linspace(p[0], p[1], 120)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = (AT if n == CH else np.linspace(0, 1, n + 1)) * d[-1]
    return np.stack([np.interp(at, d, p[:, i]) for i in range(3)], -1)


class Actor:
    def __init__(self, arm):
        self.arm, self.b = arm, arm.pose.bones
        self.rest = {b.name: b.bone.matrix_local.copy() for b in arm.pose.bones}

    @classmethod
    def load(cls, path, who=None):
        who = who or Path(path).stem
        with bpy.data.libraries.load(str(path)) as (src, dst):
            dst.collections = [who]
        col = dst.collections[0]
        bpy.context.scene.collection.children.link(col)
        return cls(next(o for o in col.all_objects if o.type == "ARMATURE"))

    def wear(self, costume=None):
        """Put on one of Otto's costumes, or none."""
        for o in self.arm.children_recursive:
            if "costume" in o:
                o.hide_render = o.hide_viewport = o["costume"] != costume

    def part(self, name):
        return next(o for o in self.arm.children_recursive if o.name.split(".")[0] == name)

    def place(self, at, heading=0.0, scale=1.0):
        self.arm.location, self.arm.scale = at, (scale,) * 3
        self.arm.rotation_euler = (0, 0, math.radians(heading))

    def face(self, **k):
        for n, v in k.items():
            self.arm[n] = float(v)
        self.arm.update_tag()

    def turn(self, bone, nod=0.0, tilt=0.0, yaw=0.0, shift=(0, 0, 0), scale=(1, 1, 1)):
        """Turn a bone by degrees seen from the front: nod is down, tilt is to our right, yaw is to our right."""
        R = self.rest[bone].to_3x3()
        b = self.b[bone]
        q = Euler((math.radians(nod), math.radians(tilt), math.radians(yaw))).to_matrix()
        b.rotation_quaternion = (R.transposed() @ q @ R).to_quaternion()
        b.location = R.transposed() @ Vector(shift)
        if b.name != "jaw":
            b.scale = (scale[0], scale[2], scale[1]) if bone in ("root", "body", "chest", "head", "bulb") else scale

    def squash(self, k):
        """k above 1 is tall and thin, below 1 is short and wide."""
        s = self.b["root"]
        s.scale = (1 / math.sqrt(k), k, 1 / math.sqrt(k))

    def reach(self, chain, path, under=None, twist=0.0):
        """Lay a tentacle, wing, leg or tail along a path (in the character's own space).
        `under` is the way the cups, palm or sole faces: one direction, or one at the root and one at the tip."""
        n = sum(1 for b in self.rest if b.startswith(chain + ".") and b[len(chain) + 1:].isdigit())
        p = resample(path, n)
        first = self.rest[f"{chain}.0"]
        t0, z = np.array(first.col[1][:3]), np.array(first.col[2][:3])
        for j in range(n):
            d = p[j + 1] - p[j]
            L = np.linalg.norm(d); d = d / max(L, 1e-9)
            if under is not None:
                u = np.asarray(under, float)
                u = u if u.ndim == 1 else u[0] + (u[1] - u[0]) * j / max(n - 1, 1)
                side = u - d * (u @ d)
                z = side / np.linalg.norm(side) if np.linalg.norm(side) > .15 else z - d * (z @ d)
            else:                                                          # carry the facing along without twisting
                ax = np.cross(t0, d); s, c = np.linalg.norm(ax), float(t0 @ d)
                if s > 1e-6:
                    z = np.array(Matrix.Rotation(math.atan2(s, c), 3, Vector(ax / s)) @ Vector(z))
                z = z - d * (z @ d)
            z = z / max(np.linalg.norm(z), 1e-9)
            t0 = d
            f = np.array(Matrix.Rotation(math.radians(twist * j / n), 3, Vector(d)) @ Vector(z)) if twist else z
            x = np.cross(d, f)
            k = L / self.b[f"{chain}.{j}"].bone.length
            M = Matrix([[*(x[i], d[i] * k, f[i]), p[j][i]] for i in range(3)] + [[0, 0, 0, 1]])
            self.b[f"{chain}.{j}"].matrix_basis = self.rest[f"{chain}.{j}"].inverted() @ M
        return p


# Ways to hold things, in the character's own space: a path and where the underside faces
def curl(i, far=.47, tight=.098, turns=4.6, lift=0.0):
    """Tentacle i on the floor with its tip wound up, cups outside."""
    a = math.radians(-90 + 22.5 + 45 * i)
    d, s, k = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)), 1 if i % 2 else -1
    keys = [d * .10 + (0, 0, .46), d * .21 + (0, 0, .27), d * .33 + (0, 0, .105), d * far + s * k * .03 + (0, 0, .070)]
    c = d * (far + .03) + s * k * .06 + (0, 0, .165 + lift)
    for j, q in enumerate(np.linspace(-.35, turns, 9)):
        keys.append(c + d * math.sin(q) * tight * (1 - .088 * j) + (0, 0, -math.cos(q) * tight * (1 - .088 * j)) + s * k * .011 * j)
    return keys


WAVE = [(.12, -.05, .44), (.30, -.14, .36), (.47, -.20, .42), (.55, -.23, .60), (.50, -.25, .76), (.41, -.26, .80), (.36, -.265, .73), (.40, -.27, .675), (.445, -.275, .70)]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("what", choices=["build", "poses"])
    a.add_argument("--who", choices=list(BUILD))
    a.add_argument("--out", type=Path, default=Path("out"))
    a.add_argument("--actors", type=Path, default=Path(__file__).resolve().parents[2] / "assets/actors")
    a.add_argument("--wear", choices=COSTUMES)
    a.add_argument("--hair", type=float, default=.45, help="how many strands, compared with the still pictures")
    a.add_argument("--size", type=int, nargs=2, default=(400, 500))
    a.add_argument("--samples", type=int, default=10)
    a = a.parse_args()
    if a.what == "build":
        for w in [a.who] if a.who else BUILD:
            save(w, a.out, a.hair)
        return
    tests(a)


def tests(a):
    """Four pictures per character that show the range of the rig."""
    rest_arms = lambda x, skip=(): [x.reach(f"arm{i}", curl(i)) for i in range(8) if i not in skip]  # noqa: E731
    SHEET = {
        "pip": [dict(), dict(face=dict(open=1, lids=14, brow=1, worry=10), turn=[("head", -6, 8, 0)], wings=((.62, -.10, .80), (-.62, -.10, .80))),
                dict(face=dict(blink=1, open=.2), turn=[("head", 8, -6, 18), ("chest", 4, -5, 8)], wings=((.34, -.40, .62), (-.42, -.04, .32))),
                dict(face=dict(gaze_x=20, worry=-16, lids=-12, round=1), turn=[("body", 0, 9, 0), ("head", 4, -12, -20)], wings=((.48, .05, .40), (-.24, -.42, .74)))],
        "otto": [dict(), dict(face=dict(open=1, lids=20), turn=[("head", -5, 0, 0)], wave=True), dict(face=dict(blink=1, smile=1), turn=[("head", 4, 8, 15), ("bulb", 0, 10, 0)]),
                 dict(face=dict(round=1, lids=34, worry=14, gaze_x=-18), turn=[("head", 0, -6, -12)], wave=True)],
        "miso": [dict(), dict(face=dict(open=1, lids=10), turn=[("head", 0, 8, 0)]), dict(face=dict(blink=1, smile=1), turn=[("head", 10, -8, 20), ("ear.L", 0, 14, 0)], paw=(.03, -.34, .56)),
                 dict(face=dict(round=1, lids=24, gaze_x=-14), turn=[("head", -4, -4, -24)], tail=True)],
    }[a.who]
    a.out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    x = Actor.load(a.actors / f"{a.who}.blend")
    if a.wear:
        x.wear(a.wear)
    trio.studio(trio.BACKDROP[a.who], a.size, a.samples, 1.30, turn=12)
    for i, t in enumerate(SHEET):
        x.face(**{k: v[0] for k, v in FACE.items()} | t.get("face", {}))
        for b in x.b:
            if b.name != "jaw":
                b.matrix_basis = Matrix()
        for q in t.get("turn", []):
            x.turn(*q)
        if a.who == "otto":
            rest_arms(x, (1,) if t.get("wave") else ())
            if t.get("wave"):
                x.reach("arm1", WAVE, under=((0, 0, -1), (0, -1, 0)))
        if "wings" in t:
            for side, tip, s in zip("LR", t["wings"], (1, -1)):
                sh = np.array((s * .262, -.015, .625))
                x.reach(f"wing.{side}", [sh, (sh + tip) / 2 + (s * .05, 0, -.03), np.array(tip)], under=(-s, 0, 0))
        if "paw" in t:
            x.reach("leg.L", [(.090, -.115, .42), (.13, -.27, .38), t["paw"]], under=((0, 1, 0), (0, .3, 1)))
        if t.get("tail"):
            x.reach("tail", [(.10, .24, .10), (.30, .30, .14), (.44, .20, .34), (.42, .16, .58), (.50, .14, .70)])
        bpy.context.scene.render.filepath = str((a.out / f"rig_{a.who}_{i}.png").resolve())
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
