"""Render the Fox once as a library of pictures, so videos can be assembled without Blender or a GPU.

  python sprites.py poses --blend out/fox.blend --out ../../assets/character/fox_sprites [--only idle happy]
  python sprites.py props --out ../../assets/character/fox_sprites

For each pose: the body, the head, and small patches that replace only the mouth or the eyes.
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

SCALE = 250                               # pixels per model unit
X0, X1, Z0, Z1 = -3.2, 3.3, 2.0, 8.4      # what the full picture shows (model units)
BLINKS = {"30": 0.30, "65": 0.65, "100": 1.0}
# Mouth pictures: every jaw opening for every lip shape. The app blends between neighbours.
OPENS = [0.0, 0.10, 0.20, 0.32, 0.46, 0.62, 0.80, 1.0]
LIPS = [(0.345, 0.115, 0.0), (0.318, 0.078, 0.0), (0.255, 0.030, 0.40), (0.180, -0.010, 0.95)]      # wide ... round
FRONT_HAND = ("thinking", "worried")      # poses where a paw is in front of the chin


def pose_specs():
    return {k: dict(v, mouth="open") for k, v in fm.POSES.items() if not k.startswith("_")}   # the mouth talk.Face can move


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
    m = arm.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ fm.HEAD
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
    sc.cycles.denoising_quality = "HIGH"
    bpy.data.objects["floor"].hide_render = True
    w, h = camera(sc)
    specs = pose_specs()
    fm.apply_pose(arm, "idle")
    face = talk.Face()
    every = [o for o in bpy.data.collections["Fox"].objects if o != arm]
    head = {o for o in every if o.parent_bone == "head" and o.name != "neck"}
    hand = {o for o in every if o.parent_bone == "hand.L"}

    def only(objs):
        """Show just these to the camera. The others still cast their shadows."""
        for o in every:
            o.visible_camera = o in objs
    for name, spec in specs.items():
        if a.only and name not in a.only:
            continue
        fm.POSES["_sprite"] = spec
        fm.apply_pose(arm, "_sprite")
        face.lid = spec.get("lid", fm.LID)
        rest = (0.0, *LIPS[0], 0.0, 0.0)
        face.mouth(rest)
        mb = rect(sc, arm, [(x, -1.40, z) for x in (-0.56, 0.56) for z in (5.10, 6.00)], w, h)
        eb = rect(sc, arm, [(x, -0.95, z) for x in (-0.80, 0.80) for z in (5.98, 6.94)], w, h)
        hb = rect(sc, arm, [(x, y, z) for x in (-1.62, 1.62) for y in (-1.5, 1.0) for z in (5.0, 7.95)], w, h)
        front = name in FRONT_HAND
        only(set(every) - head - (hand if front else set()))
        shoot(sc, out / f"{name}_body")
        if front:
            # The sleeve and watch cut out the part of the paw they cover
            only(set(every) - head)
            for o in set(every) - head - hand:
                o.is_holdout = True
            q = [world_to_camera_view(sc, sc.camera, o.matrix_world @ v.co) for o in hand if not o.hide_render for v in o.data.vertices]
            fb = [max(0, int(min(v.x for v in q) * w) - 3), max(0, int((1 - max(v.y for v in q)) * h) - 3),
                  int(max(v.x for v in q) * w) + 4, int((1 - min(v.y for v in q)) * h) + 4]
            shoot(sc, out / f"{name}_hand", fb, w, h)
            for o in every:
                o.is_holdout = False
        only(head)
        shoot(sc, out / f"{name}_head", hb, w, h)
        for i, lip in enumerate(LIPS):
            for j, op in enumerate(OPENS):
                face.mouth((op, *lip, 0.1, 0.0))
                shoot(sc, out / f"{name}_m{i}{j}", mb, w, h)
        face.mouth(talk.vec("FV"))
        shoot(sc, out / f"{name}_mfv", mb, w, h)
        face.mouth(rest)
        for k, b in BLINKS.items():
            face.blink(b)
            shoot(sc, out / f"{name}_e{k}", eb, w, h)
        face.blink(0)
        if spec.get("brows", "calm") != "worried":
            for tag in "LR":
                for k in ("calm", "raised"):
                    fm.show(f"brow_{k}.{tag}", k == "raised")
            shoot(sc, out / f"{name}_eup", eb, w, h)
        b = arm.pose.bones["head"]
        neck = world_to_camera_view(sc, sc.camera, arm.matrix_world @ b.matrix @ Vector((0, 0, 0)))
        meta = dict(size=[w, h], center_x=round(-X0 * SCALE), pivot=[round(neck.x * w, 1), round((1 - neck.y) * h, 1)], mouth=mb, eyes=eb, head=hb,
                    hand=fb if front else None, brow=spec.get("brows", "calm") != "worried", opens=OPENS, lips=LIPS)
        (out / f"{name}.json").write_text(json.dumps(meta))
        print("pose", name, flush=True)


if __name__ == "__main__":
    main()
