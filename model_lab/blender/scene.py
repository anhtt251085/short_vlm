"""A real 3D shot: a character inside a room, sharing its light, filmed by a moving camera.

  python scene.py still --blend out/fox.blend --out out --at 0.6 3.0 6.0
  python scene.py clip  --blend out/fox.blend --out out --lines lines.json --part 0 2

Unlike the picture library, nothing here is pasted together. The story is `SHOTS` (cameras) and `ACT` (acting keys);
both are in seconds. `lines.json` is a list of {"at": seconds, "file": 16-bit WAV, "text": words}. Units are metres; characters are modelled at five times that.
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import fox_model as fm  # noqa: E402
import kit  # noqa: E402
import premium  # noqa: E402
from kit import box, cyl, lathe, lin, light, text  # noqa: E402
from modellab.lipsync import align, hissing, loudness, mouth_keys, mouth_track, to_units  # noqa: E402

K = 0.2                                              # character units to metres
SPOT = Vector((0.05, -1.15, 0))                      # where the character stands
DESK, DY = 0.66, -1.62                               # desk height and centre

# Acting keys: time, head (nod, tilt, turn), lean forward, expression, its strength, gaze (side, up), hands
# hands: "type", "table", "chin", "finger"
ACT = [
    (0.0, (9, 0, 0), 3, "worry", .5, (0, -.20), "type"),
    (0.8, (11, -4, 3), 5, "worry", .8, (.03, -.20), "type"),
    (1.6, (5, 5, -4), 0, "worry", 1.0, (0, -.14), "table"),
    (2.6, (12, 5, 0), 5, "worry", 1.0, (0, -.22), "table"),
    (3.6, (17, -3, 5), 8, "worry", .9, (-.05, -.20), "table"),
    (4.3, (15, -5, 6), 7, "worry", .9, (0, -.18), "table"),
    (4.95, (3, -4, 3), 1, "open", .6, (.02, -.04), "table"),
    (5.6, (0, -3, -2), 0, "open", .9, (0, 0), "finger"),
    (6.6, (2, 4, -3), 5, "open", 1.0, (0, 0), "finger"),
    (9.0, (2, 5, -3), 7, "open", 1.0, (0, 0), "finger"),
]
# How far the corners of the mouth go up or down
MOOD = [(0, -.14), (1.4, -.15), (4.6, -.13), (5.2, -.07), (8, -.06)]
BLINKS = [1.5, 4.85, 6.35]
# Shots: start, camera from, to; look at from, to; lens; f-stop
SHOTS = [
    (0.0, (.62, -2.80, 1.10), (.34, -2.52, 1.20), (.05, -1.3, 1.18), (.05, -1.3, 1.24), 50, 1.6),
    (2.15, (.06, -1.30, 1.22), (.03, -1.40, 1.10), (0, -1.70, .765), (0, -1.71, .775), 34, 2.8),
    (3.35, (.18, -2.22, 1.08), (.13, -2.10, 1.11), (.045, -1.45, 1.20), (.045, -1.45, 1.20), 52, 2.0),
    (4.25, (-.28, -2.72, 1.20), (-.06, -2.32, 1.25), (.11, -1.35, 1.17), (.11, -1.35, 1.215), 48, 1.6),
]


def frank():
    """Open and level: both brows up a little, eyes wide, looking straight at you. Never sly."""
    e = fm.EXPRESSIONS
    half = [(np.asarray(a) + np.asarray(b)) / 2 for a, b in zip(e["neutral"][:2], e["raised"][:2])]
    e["open"] = (*half, e["neutral"][2] + .16, fm.LOW - .02, (0, 0))


def paws(kind, s):
    a = dict(type=dict(wrist=(s * .52, -1.60, 3.30), pole=(s * 2.2, .2, 2.8), fingers=(-s * .12, -1, -.12), palm=(0, -.1, -1), paw="relaxed"),
             table=dict(wrist=(s * 1.02, -1.45, 3.28), pole=(s * 2.3, .3, 3.0), fingers=(-s * .35, -1, -.10), palm=(0, -.1, -1), paw="open"))
    if kind == "finger":
        return dict(fm.POSES["explain"]["L"], wrist=(.96, -1.20, 4.35)) if s > 0 else a["table"]
    return a[kind]


def ease(x):
    return x * x * (3 - 2 * x)


def acting(t):
    i = max(j for j, k in enumerate(ACT) if k[0] <= t)
    a, b = ACT[i], ACT[min(i + 1, len(ACT) - 1)]
    k = ease((t - a[0]) / (b[0] - a[0])) if b is not a else 0.0
    mix = lambda p, q: np.asarray(p, float) * (1 - k) + np.asarray(q, float) * k
    face = []
    for key in (a, b):
        n, e = fm.EXPRESSIONS["neutral"], fm.EXPRESSIONS[key[3]]
        face.append([np.asarray(n[j], float) * (1 - key[4]) + np.asarray(e[j], float) * key[4] for j in range(4)] + [np.asarray(key[5], float)])
    fm.EXPRESSIONS["_now"] = tuple(mix(p, q) for p, q in zip(*face))
    arms = {}
    hk = float(np.clip((k - .15) / .7, 0, 1))
    for tag, s in (("L", 1), ("R", -1)):
        p, q = paws(a[6], s), paws(b[6], s)
        arms[tag] = {j: tuple(np.asarray(p[j], float) * (1 - hk) + np.asarray(q[j], float) * hk) for j in ("wrist", "pole", "fingers", "palm")}
        arms[tag]["paw"] = (q if hk > .5 else p)["paw"]
        if a[6] == b[6] == "type":                                     # fingers at work
            arms[tag]["wrist"] = tuple(np.array(arms[tag]["wrist"]) + (0, 0, .05 * max(0, math.sin(t * 21 + s))))
    breath = .5 * math.sin(t * 2.4)
    head = mix(a[1], b[1]) + (.8 * math.sin(t * 3.7), .6 * math.sin(t * 2.3 + 1), .8 * math.sin(t * 1.9))
    return dict(**arms, head=tuple(head), lean=(float(mix(a[2], b[2])) + breath, .8 * math.sin(t * 1.3)))


def pose(arm, t, mouth, blink):
    mouth = np.array(mouth, float)
    mouth[2] += float(np.interp(t, *zip(*MOOD))) * mouth[1] / .335
    spec = acting(t)
    fm.POSES["_scene"] = dict(spec, mouth="closed", expr="_now")
    fm.apply_pose(arm, "_scene")
    fm.set_mouth(mouth)
    fm.set_expression("_now", 1.0, blink)


def the_set():
    premium.state["night"] = True
    premium.office()
    box((0, -4.3, 1.9), (4.8, .1, 3.9), "#33404A", "plaster", r=0)      # the wall behind the camera
    for i, z in enumerate((.95, 1.45, 1.95)):
        box((-.2, -4.12, z), (2.6, .26, .03), "#6A432B", "woodx", r=.004)
        premium.books(-1.4 + .5 * i, -4.12, z + .015, .7, f"back{i}", .25)
        premium.books(.35 - .3 * i, -4.12, z + .015, .5, f"side{i}", .22)
    for x, z in ((-1.7, 1.5), (1.6, 1.35), (.95, 1.72)):
        kit.ball((x, -4.0, z), .09, "#FFD9A0", "glow"); light((x, -3.9, z), 3, "#FFC67E", .09)
    box((0, DY, DESK - .025), (1.9, .74, .05), "#5E3B26", "woodx", r=.012)
    y = DY + .02                                                       # laptop: its screen faces the character
    box((0, y, DESK + .009), (.38, .26, .016), "#AEB4BB", "metal", r=.006)
    for i in range(12):
        for j in range(5):
            box((-.148 + .027 * i, y - .045 + .027 * j, DESK + .019), (.022, .022, .004), "#23272D", "soft", r=.003)
    tilt = 14
    top = bpy.data.objects.new("lid", None)
    bpy.context.scene.collection.objects.link(top)
    before = set(bpy.data.objects)
    box((0, 0, .125), (.38, .010, .25), "#AEB4BB", "metal", r=.006)
    cyl((0, -.0065, .13), .022, .003, "#FFB703", "glow", rot=(90, 0, 0))
    box((0, .0062, .128), (.36, .002, .225), "#1C3263", "glow", r=0)
    text("KHÁCH ĐÃ MUA", (0, .0085, .185), .024, "#9FC4FF", "glow", rot=(0, 0, 180), depth=.001)
    text("0", (0, .0085, .105), .095, "#FF6B5E", "glow", rot=(0, 0, 180), depth=.001)
    text("sau 90 ngày", (0, .0085, .072), .015, "#9FB4DD", "glow", rot=(0, 0, 180), depth=.001)
    kit.tube([(.15 - .03 * i, .0085, .035) for i in range(11)], .0014, "#FF6B5E", "glow", smooth=False)      # sales: a flat line
    for i in range(3):
        box((0, .0077, .035 + .012 * i), (.31, .0006, .0008), "#4B68A5", "glow", r=0)
    for o in set(bpy.data.objects) - before:
        o.parent = top
    top.location, top.rotation_euler = (0, y - .13, DESK + .015), (math.radians(tilt), 0, 0)
    lathe((.42, DY - .08, DESK), [(.034, 0), (.042, .01), (.042, .09), (.037, .09), (.035, .012), (0, .012)], "#F4EEE4", "lacquer")
    for i in range(3):                                                 # a long night
        lathe((.60 + .085 * (i % 2), DY + .02 + .07 * i, DESK), [(.026, 0), (.037, .09), (.034, .09), (.024, .008), (0, .008)], "#E9DFCF", "matt")
    premium.books(-.72, DY + .08, DESK, .22, "scene", .20)
    for i, c in enumerate(("#FFD95A", "#FF9E7A", "#9ADCC8")):
        box((-.40 + .09 * i, DY - .16 + .05 * (i % 2), DESK + .002), (.076, .076, .003), c, "matt", r=0, rot=(0, 0, 12 * i - 10))


def lamps():
    """Cool screen light on the face, a warm lamp from one side, moonlit city on the edges."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"]
    b.inputs[0].default_value, b.inputs[1].default_value = (*lin("#4A5C9A"), 1), .22
    light((0, DY - .02, DESK + .17), 1.3, "#8FB8FF", .30, aim=(.05, -1.3, 1.25))
    light((.1, DY - .02, DESK + .32), .9, "#A9C6FF", .12)                                       # screen glow on the keys
    light((1.05, -2.05, 1.75), 17, "#FFC27E", .45, aim=(.05, -1.3, 1.15))                      # key
    light((-1.0, -2.6, 1.5), 3.2, "#9DB4FF", .9, aim=(.05, -1.3, 1.1))                         # fill
    light((-.95, -.25, 2.15), 26, "#7FA6FF", .5, aim=(.05, -1.2, 1.25))                        # rims
    light((1.0, -.2, 2.0), 22, "#FFB067", .4, aim=(.05, -1.2, 1.2))
    light((0, .2, 2.9), 14, "#FFD9B0", 1.6, aim=(0, .9, 1.2))
    for o in sc.objects:
        if o.type == "LIGHT":
            o.visible_camera = False


def knit(objects):
    """Fine ribs in the sweater, which is otherwise a flat pale shape."""
    m = bpy.data.materials.get("knit")
    if not m:
        return
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    c, w, u = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexWave"), n.new("ShaderNodeBump")
    w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value = 9, .25
    u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = .35, .02 * K
    l.new(c.outputs["Object"], w.inputs["Vector"]); l.new(w.outputs["Fac"], u.inputs["Height"]); l.new(u.outputs["Normal"], b.inputs["Normal"])


def setup(blend, size, samples):
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    fm.opened()
    sc, arm = bpy.context.scene, bpy.data.objects["Fox_rig"]
    for m in bpy.data.materials:                                       # light travels through skin by real distances
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Subsurface Scale"].default_value *= K
            if n.type == "BUMP":
                n.inputs["Distance"].default_value *= K
    frank()
    knit(bpy.data.objects)
    for o in [o for o in sc.objects if o.parent is None and o != arm]:   # the photo studio the file was saved with
        bpy.data.objects.remove(o)
    sc.render.film_transparent = False
    root = bpy.data.objects.new("actor", None)
    sc.collection.objects.link(root)
    arm.parent = root
    root.scale, root.location = (K, K, K), SPOT
    the_set()
    lamps()
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 36
    cam.data.clip_start = .02
    cam.data.dof.use_dof = True
    r = sc.render
    r.engine, r.use_persistent_data = "CYCLES", True
    c = sc.cycles
    c.device, c.samples, c.use_denoising, c.max_bounces, c.sample_clamp_indirect = "CPU", samples, True, 3, 3
    c.use_adaptive_sampling, c.adaptive_threshold = True, .1
    c.denoising_quality, c.denoising_prefilter = "BALANCED", "FAST"
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "AgX", "AgX - Medium High Contrast", .5
    r.resolution_x, r.resolution_y, r.resolution_percentage = *size, 100
    r.image_settings.file_format = "PNG"
    return sc, arm


def through_the_eyes(arm, on):
    """In a shot from the character's own view, the camera sits where the head is, so only the arms are seen."""
    for o in arm.children:
        limb = o.parent_bone.startswith(("hand", "forearm")) or any(g.name.startswith("forearm") for g in o.vertex_groups)
        o.visible_camera = limb or not on


def film(cam, t, end):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    t0, p, q, a, b, lens, stop = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else end
    k = min(1.0, (t - t0) / (t1 - t0))
    at = Vector(p).lerp(Vector(q), k) + Vector((.004 * math.sin(t * 1.9), 0, .003 * math.sin(t * 2.7)))   # a held camera
    look = Vector(a).lerp(Vector(b), k)
    cam.location, cam.rotation_euler = at, (look - at).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.dof.aperture_fstop = lens, stop
    cam.data.dof.focus_distance = (look - at).length


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["still", "clip"])
    p.add_argument("--blend", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--lines", help="what is said, and when")
    p.add_argument("--seconds", type=float, default=8.0)
    p.add_argument("--at", nargs="+", type=float, default=[0.6, 3.0, 6.2])
    p.add_argument("--size", nargs=2, type=int, default=[720, 1280])
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--part", nargs=2, type=int, default=[0, 1], help="render every Nth frame: index N")
    a = p.parse_args()
    out = Path(a.out) / "frames"
    out.mkdir(parents=True, exist_ok=True)
    end = a.seconds
    times = np.arange(math.ceil(end * a.fps)) / a.fps
    track = np.tile(np.array(fm.MOUTHS["closed"]), (len(times), 1))
    for li in json.loads(Path(a.lines).read_text()) if a.lines else ():
        e, units = loudness(li["file"]), to_units(li["text"], "north")
        said = (times >= li["at"] - .1) & (times <= li["at"] + len(e) * .01 + .15)
        track[said] = mouth_track(mouth_keys(units, align(e, units, hissing(li["file"]))), e, times[said] - li["at"])
    sc, arm = setup(a.blend, a.size, a.samples)
    todo = [round(t * a.fps) for t in a.at] if a.cmd == "still" else range(a.part[0], len(times), a.part[1])
    for i in todo:
        f = out / f"{i:04d}.png"
        if a.cmd == "clip" and f.exists():
            continue
        t = i / a.fps
        blink = max(float(np.interp(t, [b - .08, b, b + .03, b + .14], [0, 1, 1, 0])) for b in BLINKS)
        clock = time.time()
        pose(arm, t, track[min(i, len(track) - 1)], blink)
        film(sc.camera, t, end)
        through_the_eyes(arm, SHOTS[1][0] <= t < SHOTS[2][0])
        posed = time.time() - clock
        sc.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        print(f"frame {i} posed {posed:.1f} s, rendered {time.time() - clock - posed:.1f} s", flush=True)


if __name__ == "__main__":
    main()
