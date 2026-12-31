"""Render a character once as a library of pictures, so videos can be assembled without Blender or a GPU.

  python sprites.py face --blend out/cat.blend --out ../../assets/character/cat_sprites
  python sprites.py arms --blend out/cat.blend --out ../../assets/character/cat_sprites [--only idle happy]
  python sprites.py props --out ../../assets/character/props

One head with patches for mouths and emotions, a tail, and in-between frames for every arm gesture.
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

X0, X1 = -3.2, 3.3                        # what the full picture shows (model units)
# Pixels per model unit, bottom, and top. Wide ears and horns need a smaller scale to fit beside a prop.
FRAMES = {"rabbit": (215, 1.25, 8.7), "buffalo": (215, 1.25, 8.7), "leopard": (232, 1.6, 8.5), "leopard_aodai": (232, 1.6, 8.5)}
FRAME = (250, 2.0, 8.4)
STEPS = 10                                # in-between frames for each arm gesture
FACE_STEPS = 6                            # in-between pictures for each emotion
BLINKS = (30, 65, 100)                    # percent closed
# Mouth pictures: every jaw opening, for every lip shape, for every mood. The app blends neighbours.
OPENS = [0.0, 0.10, 0.20, 0.32, 0.46, 0.62, 0.80, 1.0]
LIPS = [(0.345, 0.115, 0.0), (0.318, 0.078, 0.0), (0.255, 0.030, 0.40), (0.180, -0.010, 0.95)]      # wide ... round
MOODS = {"smile": 0.035, "calm": 0.0, "sad": -0.065}                                                # corners up or down
FRONT_HAND = ("thinking", "worried")      # gestures where a paw passes in front of the chin


def between(a, b, k):
    """Arms part of the way from one gesture to another."""
    out = {}
    for side in "LR":
        out[side] = {q: talk.mix(a[side][q], b[side][q], k) for q in ("wrist", "pole", "fingers", "palm")}
        out[side]["paw"] = (b if k > 0.45 else a)[side]["paw"]
    return out


def camera(sc):
    SCALE, Z0, Z1 = FRAMES.get(fm.NAME, FRAME)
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
    return im


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["face", "arms", "props"])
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
    every = [o for o in bpy.data.collections["Fox"].objects if o != arm]
    head = {o for o in every if o.parent_bone == "head" and o.name != "neck"}
    tail = {o for o in every if o.parent_bone == "tail"}
    hand = {o for o in every if o.parent_bone == "hand.L"}
    fur = [o for o in every if o.type == "CURVES"]

    def only(objs, cut=()):
        """Show just these to the camera. `cut` objects punch holes; the rest still cast shadows."""
        for o in every:
            o.visible_camera, o.is_holdout = o in objs or o in cut, o in cut
    pixel = lambda p: ((lambda q: [round(q.x * w, 1), round((1 - q.y) * h, 1)])(world_to_camera_view(sc, sc.camera, Vector(p))))

    if a.cmd == "face":
        fm.apply_pose(arm, "idle")
        fm.POSES["_front"] = dict(fm.POSES["idle"], head=(0, 0, 0))
        fm.apply_pose(arm, "_front")
        rest = (0.0, *LIPS[0], 0.0, 0.0)
        fm.set_mouth(rest)
        mb = rect(sc, arm, [(x, -1.40, z) for x in (-0.56, 0.56) for z in (5.10, 6.00)], w, h)
        eb = rect(sc, arm, [(x, -0.95, z) for x in (-0.80, 0.80) for z in (5.98, 6.94)], w, h)
        hb = rect(sc, arm, [(x, y, z) for x in (-1.90, 1.90) for y in (-1.5, 1.0) for z in (5.0, 8.15)], w, h)
        only(tail)
        shoot(sc, out / "tail")
        for o in set(every) - head:
            o.hide_render = True                            # no body shadow under the chin: the head moves by itself
        only(head)
        shoot(sc, out / "head", hb, w, h)
        for mood, up in MOODS.items():
            for i, (lw, lift, purse) in enumerate(LIPS):
                for j, op in enumerate(OPENS):
                    fm.set_mouth((op, lw, lift + up * lw / LIPS[0][0], purse, 0.1, 0.0))
                    shoot(sc, out / f"m_{mood}_{i}{j}", mb, w, h)
            fv = talk.vec("FV"); fv[2] += up
            fm.set_mouth(fv)
            shoot(sc, out / f"m_{mood}_fv", mb, w, h)
        print("mouths", flush=True)
        fm.set_mouth(rest)
        for name in fm.EXPRESSIONS:
            for k in range(1, FACE_STEPS + 1) if name != "neutral" else ():
                fm.set_expression(name, k / FACE_STEPS)
                shoot(sc, out / f"x_{name}_{k}", eb, w, h)
            for b in BLINKS:
                fm.set_expression(name, 1.0, b / 100)
                shoot(sc, out / f"b_{name}_{b}", eb, w, h)
        b, t = arm.pose.bones["head"], arm.pose.bones["tail"]
        meta = dict(id=fm.NAME, size=[w, h], center_x=round(-X0 * FRAMES.get(fm.NAME, FRAME)[0]), neck=pixel(arm.matrix_world @ b.head), tail=pixel(arm.matrix_world @ t.head),
                    mouth=mb, eyes=eb, head=hb, opens=OPENS, lips=[q[0] for q in LIPS], moods=list(MOODS), steps=STEPS, face_steps=FACE_STEPS,
                    expressions=[x for x in fm.EXPRESSIONS if x != "neutral"], blinks=list(BLINKS), front_hand=list(FRONT_HAND))
        (out / "character.json").write_text(json.dumps(meta))
        print("face", flush=True)
        return

    # Arm gestures: the body without head and tail, from the resting place to each gesture
    for o in fur:
        o.hide_render = True                                # not in the picture, and slow to load
    boxes = {}
    scale, _, top = FRAMES.get(fm.NAME, FRAME)
    area = (round((-1.75 - X0) * scale), max(0, round((top - 7.0) * scale)), round((3.0 - X0) * scale), h)      # arms never leave this part
    for name, spec in list(fm.POSES.items()):
        if name.startswith("_") or (a.only and name not in a.only):
            continue
        for k in range(STEPS + 1):
            if k == 0 and name != "idle":
                continue                                    # every gesture shares the same first frame
            fm.POSES["_step"] = dict(between(fm.HUB, spec, k / STEPS), head=(0, 0, 0))
            fm.apply_pose(arm, "_step")
            for o in [*fur, *head]:
                o.hide_render = True                        # the head moves by itself, so its shadow must not stay on the neck
            front = name in FRONT_HAND
            body = set(every) - head - tail
            only(body - hand if front else body)
            f = "hub" if k == 0 else f"{name}_{k}"
            boxes[f] = trim(shoot(sc, out / f"a_{f}", area, w, h), out / f"a_{f}.webp", area)
            if front:
                only(hand, body - hand)
                boxes[f + "_hand"] = trim(shoot(sc, out / f"a_{f}_hand", area, w, h), out / f"a_{f}_hand.webp", area)
        (out / f"arms_{name}.json").write_text(json.dumps({k: v for k, v in boxes.items() if k == "hub" or k.startswith(name)}))
        print("arms", name, flush=True)


def trim(im, path, area=(0, 0)):
    """Cut away the empty border and return where the picture belongs."""
    box = im.getchannel("A").getbbox() or (0, 0, 1, 1)
    assert box[0] > 0 and box[1] > 0 and box[2] < im.width, f"{path.name} is cut off"
    im.crop(box).save(path, quality=90, method=6)
    return [box[0] + area[0], box[1] + area[1], box[2] + area[0], box[3] + area[1]]


if __name__ == "__main__":
    main()
