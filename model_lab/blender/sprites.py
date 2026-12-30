"""Render the Fox once as a library of pictures, so videos can be assembled without Blender or a GPU.

  python sprites.py poses --blend out/fox.blend --out ../../assets/character/fox_sprites [--only idle happy]
  python sprites.py props --out ../../assets/character/fox_sprites

For each pose: one full picture, plus small patches that replace only the mouth or the eyes.
"""

import argparse
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from PIL import Image

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import fox_model as fm  # noqa: E402
import props  # noqa: E402
import render_fox  # noqa: E402
import talk  # noqa: E402

SCALE = 225                               # pixels per model unit
X0, X1, Z0, Z1 = -3.2, 3.4, 1.0, 9.0      # what the full picture shows (model units)
BLINKS = {"half": 0.55, "shut": 1.0}


def mouths():
    """The nine shapes plus half-open versions, so the mouth can move in small steps."""
    m = {k: talk.vec(k) for k in talk.SHAPES}
    for k in ("A", "O", "U", "E"):
        v = m[k].copy(); v[0] *= 0.5
        m[k + "_half"] = v
    v = m["rest"].copy(); v[0], v[1] = 0.22, 0.41
    m["smile"] = v
    return m


def pose_specs():
    p = {k: dict(v) for k, v in fm.POSES.items()}
    talk.body(bpy.data.objects["Fox_rig"], 0.0, 1.0)
    p["explain"] = dict(fm.POSES.pop("_talk"), head=(0, 2, 3))
    for v in p.values():
        v["mouth"] = "open"                                 # the mouth that talk.Face can move
    p["celebrate"]["lift"] = 0.0                            # the app adds the jump itself
    return p


def camera(sc):
    w, h = round((X1 - X0) * SCALE), round((Z1 - Z0) * SCALE)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    cam = sc.camera
    c = Vector(((X0 + X1) / 2, 0, (Z0 + Z1) / 2))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(X1 - X0, Z1 - Z0)
    cam.location = c + Vector((0, -26, 0))
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    return w, h


def rect(sc, arm, pts, w, h):
    """Pixel box around head-local points, for the current pose."""
    b = arm.pose.bones["head"]
    m = arm.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()
    q = np.array([world_to_camera_view(sc, sc.camera, m @ Vector(p))[:2] for p in pts])
    x0, x1 = int(q[:, 0].min() * w), int(q[:, 0].max() * w) + 1
    y0, y1 = int((1 - q[:, 1].max()) * h), int((1 - q[:, 1].min()) * h) + 1
    return max(0, x0), max(0, y0), min(w, x1), min(h, y1)


def shoot(sc, path, box=None, w=0, h=0):
    r = sc.render
    r.use_border = r.use_crop_to_border = box is not None
    if box:
        # The small offset keeps rounding from dropping a pixel at the edges
        r.border_min_x, r.border_max_x = (box[0] + 0.1) / w, (box[2] + 0.1) / w
        r.border_min_y, r.border_max_y = 1 - (box[3] - 0.1) / h, 1 - (box[1] - 0.1) / h
    tmp = str(path) + ".png"
    r.filepath = tmp
    r.image_settings.color_mode = "RGBA"
    bpy.ops.render.render(write_still=True)
    im = Image.open(tmp).convert("RGBA")
    if box:
        want = (box[2] - box[0], box[3] - box[1])
        assert abs(im.width - want[0]) <= 1 and abs(im.height - want[1]) <= 1, (im.size, want)
        im = im.resize(want) if im.size != want else im
    im.save(str(path) + ".webp", quality=90, method=6)
    Path(tmp).unlink()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["poses", "props"])
    p.add_argument("--blend")
    p.add_argument("--out", required=True)
    p.add_argument("--only", nargs="+")
    p.add_argument("--samples", type=int, default=20)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "props":
        for name, build in props.ALL.items():
            if a.only and name not in a.only:
                continue
            bpy.ops.wm.read_factory_settings(use_empty=True)
            fox = fm.Fox()
            props.extra_materials(fox)
            build(fox)
            cam = render_fox.stage()
            sc = bpy.context.scene
            bpy.data.objects["floor"].hide_render = True
            cam.data.type, cam.data.ortho_scale = "ORTHO", 2.75
            c = Vector((0, 0, 0.05))
            cam.location = c + Vector((3.2, -12, 3.0))
            cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
            for o in bpy.data.lights:
                o.energy *= 0.55
            sc.render.resolution_x = sc.render.resolution_y = 480
            sc.cycles.samples = a.samples
            shoot(sc, out / f"prop_{name}")
            print("prop", name, flush=True)
        return
    sc, arm = talk.setup(a.blend, (100, 100), a.samples)
    bpy.data.objects["floor"].hide_render = True
    w, h = camera(sc)
    specs = pose_specs()
    fm.apply_pose(arm, "idle")
    face = talk.Face()
    shapes = mouths()
    for name, spec in specs.items():
        if a.only and name not in a.only:
            continue
        fm.POSES["_sprite"] = spec
        fm.apply_pose(arm, "_sprite")
        face.mouth(shapes["rest"])
        shut = spec.get("lids") == "shut"
        if not shut:
            face.blink(0)
        mb = rect(sc, arm, [(x, -1.25, z) for x in (-0.62, 0.62) for z in (5.16, 6.02)], w, h)
        eb = rect(sc, arm, [(x, -0.95, z) for x in (-0.80, 0.80) for z in (5.94, 6.66)], w, h)
        shoot(sc, out / name)
        for k, v in shapes.items():
            face.mouth(v)
            shoot(sc, out / f"{name}_mouth_{k}", mb, w, h)
        face.mouth(shapes["rest"])
        if not shut:
            for k, b in BLINKS.items():
                face.blink(b)
                shoot(sc, out / f"{name}_eyes_{k}", eb, w, h)
            face.blink(0)
        meta = dict(size=[w, h], scale=SCALE, center_x=round(-X0 * SCALE), floor_y=round(Z1 * SCALE), mouth=mb,
                    eyes=None if shut else eb, mouths={k: [round(float(x), 4) for x in v] for k, v in shapes.items()})
        (out / f"{name}.json").write_text(json.dumps(meta))
        print("pose", name, flush=True)


if __name__ == "__main__":
    main()
