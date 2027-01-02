"""The channel's pictures: profile picture, banner, and watermarks.

  python brand_art.py profile|banner|mark --actors DIR --out DIR [--scale .25] [--samples 8]
  python brand_art.py finish --out DIR

profile    Wub winks (Wub-wink), and one of Oz's arms is the round frame
banner     2560 x 1440. A phone shows the middle: the name and three faces. A computer shows a strip across: what Oz's arms are up to.
           A television shows everything.
mark       the whole name in one line, transparent, for the corner of a picture

`finish` turns profile.png into what YouTube wants: profile picture 800 x 800, and a round watermark under 1 MB.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import bits  # noqa: E402
import brand  # noqa: E402
import rig  # noqa: E402
import show  # noqa: E402
import stage  # noqa: E402
from kit import ball, lathe, light, spline, tube  # noqa: E402

X = brand.STUDIO
SIZES = {"profile": (1600, 1600), "banner": (2560, 1440), "mark": (1500, 420)}
SKIN, CUP = "#7A3FC4", "#F3D3FF"


def tentacle(points, thick=.10, thin=.022, cups=None, every=.085, lift=(0, 0, 0)):
    """An arm of Oz as long as we like, along `points`. `cups`: the side the suckers are on, as a function of (direction, place)."""
    p = np.asarray(spline([tuple(q) for q in points], len(points) * 16), float) + np.array(lift)
    d = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.r_[0, np.cumsum(d)]
    u = np.linspace(0, 1, 40)
    wide = thin + (thick - thin) * (1 - u) ** .8
    o = tube(p, thick, SKIN, "shiny", smooth=False, taper=list(np.interp(np.linspace(0, 1, 40), u, wide) / thick))
    o.data.bevel_resolution = 8
    ball(tuple(p[-1]), thin, SKIN, "shiny")                                 # a round tip
    if cups:
        at = .25
        while at < s[-1] - .03:
            q = np.array([np.interp(at, s, p[:, i]) for i in range(3)]); e = np.array([np.interp(min(at + .02, s[-1]), s, p[:, i]) for i in range(3)]) - q
            r = np.interp(at / s[-1], u, wide)
            n = np.array(cups(e / max(np.linalg.norm(e), 1e-9), q), float); n /= max(np.linalg.norm(n), 1e-9)
            ball(tuple(q + n * r * .86), r * .40, CUP, "shiny")
            at += max(every * r / thick * 1.25, .022)
    return o


def start(size, samples, clear=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cam = stage.camera(size, samples)
    c = bpy.context.scene.cycles
    c.adaptive_threshold, c.max_bounces = .04, 3
    cam.data.dof.use_dof = False
    if clear:
        sc = bpy.context.scene
        sc.render.film_transparent, sc.render.image_settings.color_mode = True, "RGBA"
        sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Standard", "None", 0
    return cam


def wub(actors, at, size=1.0, heading=0, left="up", right="up", head=(0, 0, 0), lean=0, **face):
    x = rig.Actor.load(actors / "pip.blend"); brand.one_eye(x, 1)
    x.place(at, heading, size); x.turn("body", lean, 0, 0); x.turn("head", *head); x.turn("tuft", -8, 6, 0)
    x.reach("wing.L", show.POSE["L"][left], under=(-1, .2, 0)); x.reach("wing.R", show.POSE["R"][right], under=(1, 0, 0))
    x.face(**{**dict(open=0, round=0, wide=0, blink=0, lids=10, worry=-5, smile=.9, brow=0, gaze_x=0, gaze_y=0, squint=0), **face})
    return x


def shut(x, k=1.0):
    x.arm["wink"] = k; x.arm.update_tag()


def profile(actors, cam):
    brand.studio()
    cam.data.lens, cam.location = 70, (X, -3.05, .86)
    cam.rotation_euler = (math.radians(90), 0, 0)
    x = wub(actors, (X - .01, 0, -.485), 1.52, left="low", right="low", head=(-2, -9, 0), open=.95, wide=.8, lids=22, smile=1, worry=-8)
    shut(x)
    # one arm of Oz goes round him: in front at the bottom, behind his head at the top
    far = lambda a: -.92 + 1.15 * (.5 + .5 * math.sin(a)) ** .8  # noqa: E731
    out = lambda a: (3.05 + far(a)) / 3.05 * .655                # further away it must be larger to look the same  # noqa: E731
    ring = [(out(a) * math.cos(a), far(a), out(a) * math.sin(a)) for a in np.radians(np.linspace(-58, 236, 24))]
    curl = [(.455 * k * math.cos(a), -.93, .455 * k * math.sin(a)) for a, k in zip(np.radians((247, 255, 259, 255, 244)), (.985, .90, .80, .71, .67))]
    first = [(.44, -.95, -.80), (.33, -.95, -.55)]
    tentacle([*first, *ring, *curl], .088, .026, cups=lambda d, q: (X - q[0], -.45, .86 - q[2]), every=.10, lift=(X, 0, .86))
    s = brand.star(.095); s.location = (X + .31, -1.0, 1.19)
    s = brand.star(.045); s.location = (X + .385, -1.0, 1.085)
    light((X, -2.2, .5), 10, "#FFFFFF", 1.2, aim=(X, 0, .9))


def banner(actors, cam):
    from mathutils import Euler, Matrix, Vector
    brand.studio()
    cam.data.lens, cam.location, cam.rotation_euler = 60, (X, -5.95, .945), (math.radians(90), 0, 0)
    for s in (-1, 1):                                                      # the wide picture needs light at its ends too
        light((X + s * 3.6, -3.4, 2.9), 52, "#FFF0DC", 1.6, aim=(X + s * 2.3, 0, .9)); light((X + s * 2.9, 1.5, 4.3), 130, "#FFF6DC", 2.2, aim=(X + s * 3.2, 3.4, 2.4))
    Z = lambda *p: [(X + a, b, c) for a, b, c in p]  # noqa: E731
    # one long step for the three, painted like a stage
    stage.box((X, .30, .215), (3.9, .95, .42), "#7A3FC4", "matt", r=.05); stage.box((X, .30, .415), (4.0, 1.02, .035), "#FFF3D6", "matt", r=.014)
    for i in range(13):
        ball((X - 1.8 + i * .30, -.185, .23), .032, "#FFF3B0", "glow")
    # the name; the first letter is no longer quite in its place
    n = brand.Name(.465, line=True)
    for i, (o, at, side, j) in enumerate(n.parts):
        tilt, dz, dx = ((-8, .030, -.03) if i == 0 else (2.5 * (-1) ** i, .010 * (-1) ** i, 0))
        o.matrix_basis = Matrix.Translation(Vector((X + at[0] + dx, -.60 + at[1], .838 + dz))) @ Euler((0, math.radians(tilt), 0)).to_matrix().to_4x4()
    n.look(False)
    stage.box((X, -.64, .578), (2.36, .05, .158), "#FFFFFF", "soft", r=.024); brand_text("Little characters. Endless stories.", (X, -.680, .580), .126)
    # Wub is curious about the letter that moves, Oz knows nothing about it, Wink has seen it all
    wub(actors, (X + .05, .22, .42), .86, left="high", right="high", head=(3, 7, -18), open=.6, round=.5, lids=22, worry=12, gaze_x=-20, gaze_y=-8, smile=.4)
    w = rig.Actor.load(actors / "miso.blend"); brand.one_eye(w, 1)
    w.place((X + 1.16, .22, .43), -5, .82); w.turn("head", 2, -8, -4)
    w.reach("leg.L", show.POSE["paw"]["rest"], under=(0, 1, 0))
    w.reach("tail", [(.10, .24, .10), (.34, .30, .05), (.58, .20, .10), (.74, .08, .30), (.72, .02, .54), (.82, .0, .66)])
    w.face(open=0, round=0, wide=0, blink=0, lids=-2, worry=0, smile=.9, gaze_x=0, gaze_y=0, squint=0); shut(w)
    for (dx, z), r in (((.36, 1.34), .095), ((.465, 1.20), .046)):
        brand.star(r).location = (X + 1.16 + dx, -.5, z)
    o = rig.Actor.load(actors / "otto.blend"); o.wear(None)
    o.place((X - 1.30, .24, .55), 10, .86); o.turn("head", -3, 9, 6); o.turn("bulb", 0, 5, 0)
    o.face(open=0, round=0, wide=0, blink=0, lids=8, worry=-8, smile=1, gaze_x=24, gaze_y=14, squint=8)
    for i in range(8):
        o.reach(f"arm{i}", [np.array(p) for p in rig.curl(i, far=.46)])
    back = lambda d, q: (0, -.55, -1) if abs(d[0]) > abs(d[2]) else (-1 if d[2] > 0 else 1, -.5, 0)  # noqa: E731
    # the tip of one arm on the corner of the W
    tentacle(Z((-1.28, .0, .92), (-1.52, -.20, .90), (-1.62, -.48, 1.00), (-1.48, -.74, 1.11), (-1.31, -.84, 1.04), (-1.25, -.84, .94)), .066, .030, back)
    # what the other arms are up to, further and further out
    left = [((-1.4, .25, .78), (-1.85, .10, .74), (-2.16, .0, .92), (-2.30, -.02, 1.12), (-2.28, -.02, 1.25)), ((-1.4, .30, .66), (-1.95, .20, .50), (-2.45, .05, .46), (-2.84, -.02, .62), (-2.93, -.02, .84)),
            ((-1.35, .35, .8), (-1.80, .55, 1.0), (-2.05, .6, 1.62), (-1.80, .6, 2.02), (-2.02, .6, 2.30)), ((-1.1, .45, .9), (-.72, .75, 1.1), (-.66, .8, 1.72), (-.86, .8, 2.02), (-.70, .8, 2.24))]
    for p in left:
        tentacle(Z(*p), .078, .026, back)
    # and one goes behind everybody, all the way to the other end, for the fish behind Wink
    tentacle(Z((-.9, .62, .60), (-.3, .95, .56), (.7, .95, .58), (1.6, .80, .56), (2.10, .45, .60), (2.45, .15, .80), (2.60, .0, .98)), .078, .026, back)
    bits.put(stage.phone("#FF2460", "#5FD0FF"), (X - 2.27, -.10, 1.40), (0, 10, 14), 2.5)
    bits.put(stage.piggy(), (X - 2.90, -.06, .86), (0, -8, 24), 1.35)
    moon, faces = bits.cheese_moon()
    for f in faces[1:]:
        for q in f:
            q.hide_render = True
    bits.put(moon, (X - 1.98, .52, 2.42), (0, -8, 0), 1.0)
    bits.put(stage.mic(), (X - .69, .76, 2.36), (0, 16, 0), 1.9)
    fish = stage.holder("fish", [ball((0, 0, 0), (.15, .05, .085), "#2F8BFF", "shiny"), ball((.03, -.02, -.03), (.10, .04, .05), "#CFE8FF", "shiny"), stage.plate([(-.12, 0), (-.24, .085), (-.20, 0), (-.24, -.085)], .02, "#1F6FDB", "shiny", r=.01),
                                 stage.plate([(-.04, .07), (.03, .14), (.07, .06)], .02, "#1F6FDB", "shiny", r=.008), ball((.085, -.045, .02), .020, "#FFFFFF", "shiny"), ball((.090, -.062, .02), .011, "#15151C", "shiny")])
    bits.put(fish, (X + 2.72, -.05, 1.10), (0, -14, 0), 1.45)
    # in front of the stage: things from the stories, for those with a big screen
    lock, _ = bits.padlock(); bits.put(lock, (X + 2.34, -.85, .0), (0, 0, -12), 1.30)
    crate, lid = bits.crate(.56); bits.put(crate, (X + 1.78, -.42, .0), (0, 0, -14)); bits.lids(lid, .30)
    bits.put(bits.duck(), (X + .86, -1.25, .0), (0, 0, 10), 1.6)
    bits.put(stage.machine()[0], (X - 2.42, -.45, .0), (0, 0, 14), 1.15)
    bits.put(bits.helmet(), (X - 1.45, -1.05, .0), (0, 0, 0), .85)
    r = np.random.default_rng(8)
    for i in range(20):
        bits.put(stage.coin(), (X - 1.0 + .09 * i + r.uniform(-.1, .1), -1.25 + .45 * r.random(), .045), (r.uniform(25, 60), r.uniform(-30, 30), r.uniform(-40, 40)), 1.35)


def brand_text(words, at, size):
    """The line under the name, in dark letters."""
    import kit
    kit.FONTS.insert(0, brand.FONT)
    o = kit.text(words, at, size, brand.INK, "matt", depth=.004); kit.FONTS.pop(0)
    return o


def lamps():
    light((-1.6, -2.6, 2.2), 120, "#FFFFFF", 1.4, aim=(0, 0, 0)); light((2.0, -2.4, .9), 60, "#FFF4E4", 1.6, aim=(0, 0, 0)); stage.sky("#FFFFFF", .55)


def alone(cam, width, lens=85):
    """The camera straight ahead, so that `width` fits across the picture."""
    r = bpy.context.scene.render
    cam.data.lens = lens
    cam.location, cam.rotation_euler = (0, -lens / 36 * width * r.resolution_y / r.resolution_x, 0), (math.radians(90), 0, 0)


def mark(actors, cam):
    from mathutils import Matrix, Vector
    n = brand.Name(.40, line=True)
    for o, at, *_ in n.parts:
        o.matrix_basis = Matrix.Translation(Vector(at) + Vector((0, 0, -.05)))
    n.look(True); lamps(); alone(cam, 2.60, 140)


def finish(folder):
    """The files for YouTube Studio, from the drawn pictures: profile 800 x 800, banner 2560 x 1440 under 6 MB, and a round watermark under 1 MB."""
    from PIL import Image, ImageDraw, ImageEnhance
    fresh = lambda f: ImageEnhance.Brightness(ImageEnhance.Color(Image.open(folder / f).convert("RGB")).enhance(1.28)).enhance(1.10)  # small pictures need stronger colours  # noqa: E731
    p = fresh("profile.png")
    p.resize((800, 800), Image.LANCZOS).save(folder / "wubwink-profile-800.png", optimize=True)
    fresh("banner.png").save(folder / "wubwink-banner-2560x1440.jpg", quality=94, subsampling=0)
    n, k = 300, 4
    cover = Image.new("L", (n * k, n * k)); ImageDraw.Draw(cover).ellipse((6, 6, n * k - 7, n * k - 7), fill=255)
    w = p.resize((n * k, n * k), Image.LANCZOS).convert("RGBA"); w.putalpha(cover)
    w.resize((n, n), Image.LANCZOS).save(folder / "wubwink-watermark-300.png", optimize=True)
    for f, most in (("wubwink-profile-800.png", 15e6), ("wubwink-banner-2560x1440.jpg", 6e6), ("wubwink-watermark-300.png", 1e6)):
        size = (folder / f).stat().st_size
        assert size < most, f"{f} is too large for YouTube"
        print(f, Image.open(folder / f).size, f"{size / 1e6:.2f} MB")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("what", choices=[*SIZES, "finish"]); a.add_argument("--actors", type=Path, default=brand.ROOT / "assets/actors"); a.add_argument("--out", type=Path, default=Path("out"))
    a.add_argument("--scale", type=float, default=1.0); a.add_argument("--samples", type=int, default=64)
    a = a.parse_args()
    if a.what == "finish":
        return finish(a.out)
    size = [round(q * a.scale) for q in SIZES[a.what]]
    cam = start(size, a.samples, a.what == "mark")
    globals()[a.what](a.actors, cam)
    if a.what in ("profile", "banner"):
        stage.sky("#8FA6C8", .30)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = size
    bpy.context.view_layer.update()
    a.out.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str((a.out / f"{a.what}.png").resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
