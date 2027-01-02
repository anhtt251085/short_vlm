"""WUBWINK, the brand in 3D: the bright studio, the name in fat letters, a one-eyed wink, Oz rushing past the camera, and joining the parts.

  python brand.py sweep --actors DIR --out sweep            Oz on a transparent background, to wipe from one scene to the next
  python brand.py join STORY.mp4 OUT.mp4 [--parts DIR]      opening + story + ending, with Oz carrying away the picture at both seams

The opening and the ending are written like episodes: story_intro.py and story_outro.py, drawn with show.py and cut with cut.py.
"""

import argparse
import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT)]
PARTS = ROOT / "season1/brand"
FONT = str(ROOT / "assets/fonts/TitanOne.woff2")                            # SIL Open Font License, see TitanOne-OFL.txt beside it
FPS = 24
SWEEP, COVER = 15, 7                                                       # pictures in the sweep, and the one where Oz fills the screen
MARK = (40, 150, 230, .70)                                                # left, top, width, and how solid the small name in the corner is
STUDIO = 90.0                                                              # the studio stands this far to the side of the other sets
INK, WHITE, PINK = "#16204A", "#FFFFFF", "#FF2460"


# ------------------------------------------------------------------ the studio

def studio():
    """A round stage in front of a turning sunburst. Returns the lights like every other set."""
    from kit import box, circle, cyl, light, plate, tube
    from stage import holder
    X = STUDIO
    low, high, floor = "#FFC300", "#FFE81F", "#F8BC10"
    box((X, 3.4, 1.6), (12, .05, 9), low, "matt", r=0)
    rays = holder("rays", [plate([(.25 * math.cos(a), .25 * math.sin(a)), (7 * math.cos(a - .10), 7 * math.sin(a - .10)), (7 * math.cos(a + .10), 7 * math.sin(a + .10))], .01, high, "matt", r=0) for a in np.arange(16) * math.pi / 8])
    rays.location = (X, 3.34, 1.15)
    box((X, 0, -.05), (12, 7, .10), floor, "matt", r=0)
    cyl((X, .15, .02), 1.25, .04, "#FFF3D6", "matt", bevel=.015); tube([(a, b, .045) for a, b in circle(1.18, 64, X, .15)], .012, "#FF7A3D", "matt", closed=True)
    return {"normal": [light((X - 1.9, -2.9, 2.9), 120, "#FFF0DC", 1.4, aim=(X, 0, .8)), light((X + 2.4, -2.6, 1.6), 46, "#DCE8FF", 1.8, aim=(X, 0, .8)),
                       light((X + 1.6, 1.3, 2.7), 80, "#FFE0B0", .6, aim=(X, 0, .9)), light((X - 1.6, 1.3, 2.5), 70, "#FFD0E0", .6, aim=(X, 0, .9)),
                       light((X, 1.4, 4.2), 92, "#FFF2D0", 2.5, aim=(X, 3.4, 1.4))], "rays": rays}


# ------------------------------------------------------------------ the name

def outline(c, fat):
    """A letter as closed lines with round corners, `fat` thicker all round than in the font: (x, z) for size 1, from the middle of the letter. Longest line first."""
    from PIL import Image, ImageDraw, ImageFont
    from scipy import ndimage
    from skimage import measure
    k = 400
    im = Image.new("L", (3 * k, 3 * k)); ImageDraw.Draw(im).text((k, k), c, font=ImageFont.truetype(FONT, k), fill=255)
    ink = np.asarray(im) > 127
    y, x = np.where(ink)
    far = ndimage.distance_transform_edt(~ink) - ndimage.distance_transform_edt(ink)
    lines = sorted((q for q in measure.find_contours(ndimage.gaussian_filter(far, 5), fat * k) if len(q) > 40), key=len, reverse=True)
    return [[((q[1] - (x.min() + x.max()) / 2) / k, ((y.min() + y.max()) / 2 - q[0]) / k) for q in line[:-1:5]] for line in lines]


def cut_out(lines, size, depth, colour, finish, y, r):
    """A flat shape with holes."""
    from kit import plate
    o = plate([(x * size, z * size) for x, z in lines[0]], depth, colour, finish, (0, y, 0), r=r)
    for line in lines[1:]:
        s = o.data.splines.new("POLY"); s.points.add(len(line) - 1); s.use_cyclic_u = True
        s.points.foreach_set("co", np.array([(x * size, z * size, 0, 1) for x, z in line], float).ravel())
    return o


def letter(c, size, colour):
    """One fat, shiny letter with a dark edge. Its middle is the origin."""
    from stage import holder
    front, back = outline(c, -.022), outline(c, .082)[:1]
    wide = (max(x for x, _ in front[0]) - min(x for x, _ in front[0]) + .05) * size
    return holder(c, [cut_out(front, size, .09 * size, colour, "shiny", 0, .028 * size),
                      cut_out(back, size, .09 * size, INK, "matt", (.060 + .008 * (sum(map(ord, c)) % 5)) * size, .012 * size)]), wide


def word(text, wide, colour, gap=.075):
    """A flat line of fat letters, `wide` from end to end, with clear air between the letters and open holes. Its middle is the origin."""
    from stage import holder
    shapes = [outline(c, -.012) for c in text]
    sides = [(min(x for x, _ in q[0]), max(x for x, _ in q[0])) for q in shapes]
    size = wide / (sum(b - a for a, b in sides) + gap * (len(text) - 1))
    parts, x = [], -wide / 2
    for q, (a, b) in zip(shapes, sides):
        o = cut_out(q, size, .07 * size, colour, "matt", 0, .010 * size); o.location.x = x - a * size
        parts.append(o); x += (b - a + gap) * size
    return holder(text, parts)


class Name:
    """WUB over WINK, or both in one line. The U smiles and has two eyes on its arms; one of them can wink."""

    def __init__(self, size=.10, line=False):
        from kit import ball, cyl, tube
        from stage import holder
        self.size, self.parts = size, []
        rows = ("WUB", WHITE), ("WINK", PINK)
        gap, x = .10 * size, 0.0
        for j, (word, colour) in enumerate(rows):
            made = [letter(c, size, colour) for c in word]
            if not line:
                x = -(sum(w for _, w in made) + gap * (len(made) - 1)) / 2
            for i, (o, w) in enumerate(made):
                self.parts.append((o, np.array((x + w / 2, (-.02 * j - .006 * (i % 2)) * size * 2.5, -.86 * size * j * (not line))), (i - (len(made) - 1) / 2), j))
                if word[i] == "U":
                    self.u, self.half = o, w
                x += w + gap
        if line:
            for _, at, _, _ in self.parts:
                at[0] -= (x - gap) / 2
        s, r = size, .135 * size
        self.eyes, self.shut = [], []
        for k in (-1, 1):                                                  # on top of the arms of the U
            at = np.array((k * self.half * .335, -.06 * s, .50 * s))
            e = holder("eye", [cyl((0, .012 * s, 0), r * 1.28, .05 * s, INK, "shiny", rot=(90, 0, 0), bevel=.012 * s), ball((0, 0, 0), (r, r * .6, r), WHITE, "shiny"), ball((-.02 * s, -r * .42, -.01 * s), (r * .52, r * .3, r * .58), INK, "shiny"),
                               ball((.015 * s, -r * .70, .045 * s), r * .17, WHITE, "glow")])
            c = holder("shut", [cyl((0, .012 * s, 0), r * 1.28, .05 * s, INK, "shiny", rot=(90, 0, 0), bevel=.012 * s),
                                tube([(r * .85 * math.cos(a), -.03 * s, r * .75 * math.sin(a) - r * .25) for a in np.linspace(.15, math.pi - .15, 14)], r * .17, WHITE, "shiny")])
            for o in (e, c):
                o.parent, o.location = self.u, at
            self.eyes.append(e); self.shut.append(c)

    def show(self, cam, dist, top, t, first, second, wink=(9, 9), zoom=1.0):
        """Hang the name in front of the camera: `top` is where the upper row stands, in parts of the picture's height from its middle. `first` and `second`: when the rows arrive."""
        from mathutils import Euler, Matrix, Vector
        m = cam.matrix_basis @ Matrix.Translation(Vector((0, 0, -dist))) @ Matrix.Rotation(math.radians(-90), 4, "X")
        tall = 36 / cam.data.lens * dist
        for n, (o, at, side, j) in enumerate(self.parts):
            dt = t - (first, second)[j] - .025 * abs(side)
            k = 0.0 if dt <= 0 else 1 - math.exp(-11 * dt) * math.cos(19 * dt)
            away = Vector((side * .05 * self.size * 0, 0, top * tall))
            o.matrix_basis = m @ Matrix.Translation(Vector(at * zoom) + away) @ Euler((0, math.radians(4 * side + 1.5 * math.sin(t * 5 + n)), 0)).to_matrix().to_4x4() @ Matrix.Scale(max(k, 1e-4) * zoom, 4)
        self.look(wink[0] <= t < wink[1])

    def look(self, shut):
        """Open eyes, or one of them winks."""
        for i, (e, c) in enumerate(zip(self.eyes, self.shut)):
            closed = shut and i == 1
            e.scale, c.scale = ((1e-4,) * 3 if closed else (1, 1, 1)), ((1, 1, 1) if closed else (1e-4,) * 3)


# ------------------------------------------------------------------ one eye

def one_eye(actor, side=1):
    """Let one eye shut on its own: afterwards actor.arm["wink"] goes from 0 to 1. side 1 is the eye on our right."""
    arm = actor.arm
    arm["wink"] = 0.0
    for o in arm.children_recursive:
        if o.name.startswith("lid_") and o.parent and o.parent.get("side") == side and o.animation_data:
            for f in o.animation_data.drivers:
                for v in f.driver.variables:
                    if v.targets[0].data_path == '["blink"]':
                        v.targets[0].data_path = '["wink"]'
                f.driver.expression = f.driver.expression                  # read it again


def wink(t, at, hold=.26):
    """How far the eye is shut: quick down, a moment, softer up."""
    return float(np.clip((t - at) / .07, 0, 1) * np.clip((at + hold + .12 - t) / .12, 0, 1))


# ------------------------------------------------------------------ small things

def star(r=.05, colour=WHITE):
    """The sparkle of a wink: four long points."""
    from kit import plate
    return plate([(r * (1 if i % 2 == 0 else .20) * math.cos(a), r * (1 if i % 2 == 0 else .20) * math.sin(a)) for i, a in enumerate(np.arange(8) * math.pi / 4)], .004, colour, "glow", r=.001)


class Confetti:
    """Paper that bursts out of one point, slows down in the air and sinks."""

    def __init__(self, n=84, seed=3):
        from kit import box
        r = np.random.default_rng(seed)
        self.o = [box((0, 0, 0), (.062, .004, .042), ["#FF4D5E", "#21C7B7", "#FFFFFF", "#7A3FC4", "#2F6BFF", "#FF7A3D"][i % 6], "matt", r=0) for i in range(n)]
        a = r.uniform(0, 2 * math.pi, n)
        self.v, self.w = np.c_[np.cos(a) * r.uniform(.4, 2.6, n), np.sin(a) * r.uniform(.2, .9, n) - .25, r.uniform(1.6, 5.4, n)], r.uniform(-9, 9, (n, 3))

    def at(self, t, start, where):
        f = t - start
        for o, v, w in zip(self.o, self.v, self.w):
            k = (1 - math.exp(-2.6 * f)) / 2.6 if f > 0 else 0
            o.location = np.array(where) + v * k + (0, 0, -.62 * f * f * min(1, 1.2 * f)) if f > 0 else (0, 0, -9)
            o.rotation_euler = w * f


# ------------------------------------------------------------------ Oz rushes past

BIG, VIEW = 1.95, 1.42 * 36 / 30 * 9 / 16                                    # his size, and how wide the picture is where he runs


def way(i):
    """Where Oz is at picture i: in fast, a short look at us, out fast."""
    u = (i - COVER) / COVER
    return -2.4 * (.20 * u + .80 * u ** 3)


def sweep(actors, out, size, samples, only=None):
    """Oz runs across the picture from right to left, close to the lens, looking at us. Everything else is transparent."""
    import bpy
    import rig
    import stage
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cam = stage.camera(size, samples)
    sc = bpy.context.scene
    sc.render.film_transparent, sc.render.image_settings.color_mode = True, "RGBA"
    cam.data.lens, cam.data.dof.use_dof = 30, False
    cam.location, cam.rotation_euler = (0, -1.42, .90), (math.radians(90), 0, 0)
    x = rig.Actor.load(Path(actors) / "otto.blend"); x.wear(None)
    stage.light((-1.5, -2.6, 2.4), 74, "#FFF0DC", 1.3, aim=(0, 0, .9)); stage.light((1.9, -2.3, 1.3), 34, "#DCE8FF", 1.6, aim=(0, 0, .9)); stage.light((1.2, .9, 2.4), 60, "#FFD08A", .6, aim=(0, 0, .9))
    stage.sky("#A8A0D8", .40)
    out.mkdir(parents=True, exist_ok=True)
    for i in range(SWEEP) if only is None else only:
        f = out / f"{i:04d}.png"
        if f.exists():
            continue
        u = (i - COVER) / COVER                                            # -1 to 1, 0 in the middle
        w = i * 1.15
        x.place((way(i), 0, -.42 + .05 * math.sin(w)), 0, BIG)
        x.squash(.97 + .04 * math.sin(w * 2))
        x.turn("body", 0, -12 * min(1, abs(u) * 1.6), 0); x.turn("head", 2, 4, 0); x.turn("bulb", 0, 14 * u, 0)
        x.face(open=.55, wide=.5, smile=1, lids=12, brow=0, worry=-10, gaze_x=16 * u, gaze_y=0, blink=0, squint=6)
        for n in range(8):                                                 # legs streaming behind (to our right) and two reaching ahead
            s = .07 * math.sin(w * 1.6 + n * 1.3)
            lead = n in (5, 6)
            sgn = -1 if lead else 1
            z = (.30, .16, .10, .22, .34, .20, .46, .12)[n]
            y = (-.22, -.10, .10, .22, .05, -.16, -.26, .18)[n]
            p = [(sgn * .12, y * .5, .40), (sgn * .36, y, z + .10 + s * .3), (sgn * .62, y * 1.1, z + s), (sgn * .84, y * 1.1, z + .08 - s), (sgn * (.98 if not lead else .92), y, z + .20 - s)]
            x.reach(f"arm{n}", rig.spline([np.array(q, float) for q in p], 24), under=(0, 0, -1))
        bpy.context.view_layer.update()
        sc.render.filepath = str(f.resolve())
        bpy.ops.render.render(write_still=True)
        print("frame", i, flush=True)


# ------------------------------------------------------------------ joining

def seconds(f):
    return float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=duration,codec_type", "-of", "json", str(f)]))["streams"][0]["duration"])


def frames_of(clip, many):
    """The pictures of a clip, one after the other. If some are missing at the end, the last one stays."""
    dec, last = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(clip), "-vf", f"fps={FPS},scale=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE), None
    for _ in range(many):
        raw = dec.stdout.read(1080 * 1920 * 3)
        last = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3) if len(raw) == 1080 * 1920 * 3 else last
        yield last
    dec.stdout.close(); dec.terminate(); dec.wait()


# Peaks between two samples count too, and packing the sound adds a little: so the limiter works at four times the rate and stays well below 0.
PEAKS = "aresample=192000,alimiter=limit=.80:attack=3:release=60:level=disabled,aresample=48000"


def join(story, out, parts, crf=17):
    """Opening + story + ending. At both seams Oz runs through the picture: in front of him is the old scene, behind him the new one."""
    from PIL import Image
    wipe = [np.asarray(Image.open(f).convert("RGBA").resize((1080, 1920), Image.LANCZOS), np.float32) for f in sorted((parts / "sweep").glob("*.png"))]
    assert len(wipe) == SWEEP, f"the sweep has {len(wipe)} of {SWEEP} pictures"
    clips = [parts / "intro.mp4", Path(story), parts / "outro.mp4"]
    count = [round(seconds(c) * FPS) for c in clips]
    sys.path[:0] = [str(ROOT)]
    from app import sound
    gust, air = sound.cue("rush") * .8, np.zeros(round(sum(count) / FPS * sound.SR), np.float32)
    for at in (count[0], count[0] + count[1]):                             # it is loudest when Oz fills the picture
        i = round((at / FPS - .17) * sound.SR); air[i:i + len(gust)] += gust[:len(air) - i]
    tmp = tempfile.TemporaryDirectory()
    with wave.open(tmp.name + "/air.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sound.SR); w.writeframes((air.clip(-1, 1) * 32767).astype("<i2").tobytes())
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", *[q for c in clips for q in ("-i", str(c))], "-i", tmp.name + "/air.wav",
                            "-filter_complex", ";".join(f"[{i + 1}:a]apad,atrim=0:{n / FPS},asetpts=PTS-STARTPTS[a{i}]" for i, n in enumerate(count)) + ";[a0][a1][a2]concat=n=3:v=0:a=1[b];[b][4:a]amix=inputs=2:normalize=0," + PEAKS + "[a]", "-map", "0:v", "-map", "[a]",
                            "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    small = Image.open(parts / "mark.png").convert("RGBA").resize((MARK[2], round(MARK[2] * .28)), Image.LANCZOS)
    small = np.asarray(small, np.float32); dim = small[..., 3:] / 255 * MARK[3]
    spot = (slice(MARK[1], MARK[1] + small.shape[0]), slice(MARK[0], MARK[0] + small.shape[1]))

    def marked(f):
        """The story carries the name, small and half transparent, in a corner that no app covers."""
        f = f.copy(); f[spot] = (f[spot] * (1 - dim) + small[..., :3] * dim).astype(np.uint8)
        return f
    film = [frames_of(c, n) for c, n in zip(clips, count)]
    film[1] = map(marked, film[1])
    ahead, old = [next(f) for f in film], None                             # the first picture of each part, ready before its turn

    def seam(i, old, new, back):
        """Picture i of the sweep over the two scenes. On the way back he runs from left to right."""
        x = round(540 + way(i) / VIEW * 1080)
        im = np.concatenate([old[:, :max(0, min(1080, x))], new[:, max(0, min(1080, x)):]], 1)
        w = wipe[i]
        if back:
            x = 1080 - x
            im, w = np.concatenate([new[:, :max(0, min(1080, x))], old[:, max(0, min(1080, x)):]], 1), w[:, ::-1]
        a = w[..., 3:] / 255
        return (im * (1 - a) + w[..., :3] * a).clip(0, 255).astype(np.uint8)
    for p, many in enumerate(count):
        for n in range(many):
            now = ahead[p] if n == 0 else next(film[p])
            show = now
            if p and n < SWEEP - COVER:                                    # Oz is still on his way out
                show = seam(COVER + n, old, now, p == 2)
            if p < 2 and many - n <= COVER:                                # Oz is coming in
                show = seam(COVER - (many - n), now, ahead[p + 1], p == 1)
            enc.stdin.write(show.tobytes())
        old = now
    enc.stdin.close()
    if enc.wait():
        sys.exit("ffmpeg could not write the video.")
    print(json.dumps({"video": str(out), "seconds": round(sum(count) / FPS, 2), "opening": round(count[0] / FPS, 2), "ending": round(count[2] / FPS, 2)}))


def main():
    a = argparse.ArgumentParser()
    s = a.add_subparsers(dest="what", required=True)
    w = s.add_parser("sweep"); w.add_argument("--actors", type=Path, default=ROOT / "assets/actors"); w.add_argument("--out", type=Path, required=True)
    w.add_argument("--size", type=int, nargs=2, default=(720, 1280)); w.add_argument("--samples", type=int, default=8); w.add_argument("--only", type=int, nargs="*")
    j = s.add_parser("join"); j.add_argument("story", type=Path); j.add_argument("out", type=Path); j.add_argument("--parts", type=Path, default=PARTS)
    j.add_argument("--crf", type=int, default=17, help="picture quality: higher is a smaller file; 21 for videos over a minute")
    a = a.parse_args()
    sweep(a.actors, a.out, a.size, a.samples, a.only) if a.what == "sweep" else join(a.story, a.out, a.parts, a.crf)


if __name__ == "__main__":
    main()
