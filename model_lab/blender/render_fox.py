"""Build the Fox and render it.

  python render_fox.py build --out DIR        writes fox.blend and fox.glb
  python render_fox.py render --blend DIR/fox.blend --out DIR --views front side --poses idle

Runs with the `bpy` package (pip install bpy scikit-image) or inside Blender's own Python.
"""

import argparse
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fox_model  # noqa: E402

VIEWS = {"front": 0, "three_quarter": -35, "side": 90, "back": 180}
BLUE = "#97C7FD"


def stage(background=BLUE, transparent=False):
    sc = bpy.context.scene
    world = bpy.data.worlds.new("studio")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.80, 0.88, 1.0, 1)
    bg.inputs[1].default_value = 0.68
    for name, loc, power, size, col in (("key", (-6, -10, 10), 960, 7, (1, 0.96, 0.9)), ("fill", (8, -8, 5), 360, 9, (0.9, 0.95, 1)),
                                        ("rim_l", (-6, 7, 9), 450, 6, (1, 0.97, 0.93)), ("rim_r", (6, 7, 9), 450, 6, (1, 0.97, 0.93))):
        li = bpy.data.lights.new(name, "AREA")
        li.energy, li.size, li.color = power, size, col
        o = bpy.data.objects.new(name, li)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 4)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    floor = bpy.data.objects.new("floor", me)
    floor.is_shadow_catcher = True
    sc.collection.objects.link(floor)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.lens = 85
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.render.film_transparent = True      # composited over a flat colour, so masks stay exact
    sc.view_settings.view_transform = "Standard"
    return cam


def aim(cam, angle, target=(0, 0, 3.9), dist=22.5):
    a = math.radians(angle)
    t = Vector(target)
    cam.location = t + Vector((dist * math.sin(a), -dist * math.cos(a), 0.6))
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()


def flatten(path, colour):
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, colour)
    Image.alpha_composite(bg, im).convert("RGB").save(path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["build", "render"])
    p.add_argument("--out", required=True)
    p.add_argument("--blend")
    p.add_argument("--character", default="fox", choices=list(fox_model.LOOKS), help="who to build")
    p.add_argument("--views", nargs="+", default=["front"], choices=list(VIEWS))
    p.add_argument("--poses", nargs="+", default=["idle"], choices=list(fox_model.POSES))
    p.add_argument("--size", nargs=2, type=int, default=[720, 1000])
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--closeup", action="store_true", help="head and shoulders")
    p.add_argument("--background", default=BLUE, help="hex colour, or 'none' for transparent")
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t = time.time()
    if a.cmd == "build":
        fox_model.build(a.character)
        stage()
        aim(bpy.context.scene.camera, 0)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{a.character}.blend"), compress=True)
        # GLB for web and game viewers: meshes, colours, and the skeleton.
        for o in ("floor", "camera", "key", "fill", "rim_l", "rim_r"):
            bpy.data.objects[o].select_set(False)
        for o in bpy.data.collections["Fox"].objects:
            o.select_set(o.type != "CURVES" and not o.hide_viewport)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{a.character}.glb"), use_selection=True, export_apply=True,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False)
        print(f"{a.character} built in {time.time() - t:.0f}s")
        return
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    fox_model.opened()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = a.size
    sc.cycles.samples = a.samples
    arm = bpy.data.objects["Fox_rig"]
    for pose in a.poses:
        fox_model.apply_pose(arm, pose)
        for view in a.views:
            lift = fox_model.POSES[pose].get("lift", 0) * 0.5
            aim(sc.camera, VIEWS[view], (0, 0, 6.15 + fox_model.LEG) if a.closeup else (0, 0, 4.1 + lift), 9.0 if a.closeup else 24.0)
            f = out / f"{fox_model.NAME}_{pose}_{view}{'_close' if a.closeup else ''}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            if a.background != "none":
                flatten(f, a.background)
            print(f"{f.name} {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
