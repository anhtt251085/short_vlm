"""The people in a story, acting it out.

Heads, clothes, hands, and furniture are pictures from model_lab/blender/people.py. Arms and legs are drawn here as
soft bending shapes, lit like the pictures, so any person can do any action at any speed.

Lengths are in metres. Everyone faces right in their own space, with the floor at height 0; the stage mirrors them.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

FILES = Path(__file__).resolve().parent.parent / "assets" / "people"
PX = 640                                       # pixels per metre in the pictures
CLOTH = np.array((0x4F, 0xB0, 0x6A), float)    # the colour that stands for "any colour" in the pictures


@dataclass(frozen=True)
class Look:
    label: str
    skin: str
    wide: float                                # half the shoulder width
    body: float = 1.0
    head: float = 1.0
    limb: float = 1.0                          # thickness of arms and legs
    female: bool = False
    child: bool = False


LOOKS = {
    "man": Look("Young man", "#E3AE86", .205), "woman": Look("Young woman", "#EDBE99", .168, .95, .97, .84, True),
    "uncle": Look("Man of about 50, glasses", "#D79E74", .22, 1.0, 1.0, 1.05), "aunt": Look("Woman of about 45", "#E6B38B", .185, .94, .97, .92, True),
    "grandpa": Look("Old man, white beard", "#D49C74", .195, .95, 1.0, .94), "grandma": Look("Old woman, grey bun", "#DDA981", .18, .88, .96, .92, True),
    "boy": Look("Boy of about 9", "#E8B48B", .165, .70, .92, 1.05, child=True), "girl": Look("Girl of about 8", "#F0C19C", .155, .68, .90, 1.0, True, True),
}
OUTFITS = {"casual": "Everyday clothes", "apron": "Apron: shop, café, or kitchen", "office": "Jacket: office or meeting", "farmer": "Brown áo bà ba", "doctor": "Doctor's coat", "school": "School shirt and red scarf",
           "aodai": "Áo dài in their colour: Tết, weddings, ceremonies, traditional elegance", "dress": "Dress in their colour, belt and pearls (women)", "coat": "Long camel coat with a scarf in their colour: cool days, travel, street style",
           "sport": "Sports clothes in their colour: gym, running, stretching", "king": "Golden dragon robe and crown: a Vietnamese king of the past (men)", "mandarin": "Blue court robe and winged hat: officials and envoys of the past", "ancient": "Dark tunic and turban: ordinary people of the past"}
COLOURS = {"red": "#D9534A", "orange": "#EE8F3C", "yellow": "#EFC04A", "green": "#4C9F70", "teal": "#2E8C94", "blue": "#3F74C4", "navy": "#33456F", "purple": "#8263B8", "pink": "#E88BA4", "grey": "#7D8796", "white": "#F1EEE8"}
# feeling: eyes, resting mouth, mouths while talking, brow lift (m), brow slant (degrees, + lifts the inner end), head tilt
FEELINGS = {
    "neutral": ("open", "smile", ("small", "wide", "smile", "round"), 0, 0, 0), "happy": ("open", "smile", ("laugh", "wide", "smile", "small"), .008, 3, -3),
    "joy": ("glad", "laugh", ("laugh", "wide", "laugh", "smile"), .014, 4, -6), "sad": ("half", "sad", ("small", "sad", "round", "sad"), .002, 15, 8),
    "worried": ("open", "wavy", ("small", "wavy", "round", "sad"), .006, 17, 5), "surprised": ("wide", "round", ("round", "wide", "small", "round"), .020, 3, -5),
    "angry": ("half", "sad", ("wide", "small", "sad", "wide"), -.010, -17, 3), "tired": ("half", "flat", ("small", "flat", "small", "flat"), -.004, 9, 10),
}
ACTIONS = {
    "stand": "Stands and listens", "walk": "Walks into the picture", "talk": "Talks with their hands", "greet": "Waves hello", "think": "Thinks, hand on the chin", "worry": "Holds their head in worry",
    "cheer": "Jumps for joy", "phone": "Looks at a phone", "type": "Works at a laptop", "sit": "Sits at a table (with an object on it)", "tired": "Slumps, sighs", "give": "Hands an object over", "carry": "Carries an object",
    "point": "Points at something", "write": "Writes at a table", "work": "Works at a counter (with an object on it)", "exercise": "Lifts weights, bends the knees", "sleep": "Sleeps in bed",
    "squat": "Does squats, arms forward", "stretch": "Stretches arms up and bends to the side", "jog": "Runs", "plank": "Holds a plank on the floor", "jump": "Does jumping jacks", "breathe": "Sits cross-legged, breathes slowly",
}
NEEDS_THING = {"give": "gift", "carry": "parcel", "phone": "phone", "exercise": "dumbbell"}      # what is held if nothing is named


def ready() -> bool:
    return (FILES / "set_desk.webp").exists() and all((FILES / k / "where.json").exists() for k in LOOKS)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


# ------------------------------------------------------------------ pictures

@dataclass
class Part:
    a: np.ndarray              # colours multiplied by opacity
    x: float                   # where the origin is, in pixels of `a`
    y: float


def _trim(a, x, y):
    ys, xs = np.where(a[..., 3] > 0)
    if not len(ys):
        return Part(a[:2, :2], x, y)
    x0, y0 = max(xs.min() - 2, 0), max(ys.min() - 2, 0)
    return Part(np.ascontiguousarray(a[y0:ys.max() + 3, x0:xs.max() + 3]), x - x0, y - y0)


def _load(path):
    return np.asarray(Image.open(path).convert("RGBA"), np.float32)


def _multiplied(a):
    return np.concatenate([a[..., :3] * (a[..., 3:] / 255), a[..., 3:]], -1).round().astype(np.uint8)


SKIRTED = tuple(f"torso_{q}" for q in ("aodai", "dress", "king", "mandarin", "ancient"))


@lru_cache(maxsize=512)
def part(look, name, colour=""):
    """One picture, with its origin: the hip for clothes, the wrist for hands, the middle of the head for faces."""
    a = _load(FILES / look / f"{'torso_coat' if name == 'over_scarf' else name}.webp")
    if name == "over_scarf":                                        # the scarf of the coat by itself, for any other clothes
        a = np.concatenate([a[..., :3], a[..., 3:] * np.clip((1 - np.maximum(a[..., :1], a[..., 2:3]) / np.maximum(a[..., 1:2], 1) - .16) / .10, 0, 1)], -1)
    if colour:
        c = a[..., :3]
        green = np.clip((c[..., 1] - np.maximum(c[..., 0], c[..., 2])) / 48, 0, 1)[..., None]
        light = (c[..., 1:2] / CLOTH[1]) ** 1.0
        a = np.concatenate([c * (1 - green) + np.clip(rgb(colour) * light, 0, 255) * green, a[..., 3:]], -1)
    if name in SKIRTED:                                             # fades into the skirt below, so no seam shows
        a[..., 3] *= np.clip((.625 - np.arange(len(a)) / PX) / .055, 0, 1)[:, None]
    origin = (.53, .60) if name.startswith("hat_") else (.43, .40) if name.startswith(("head", "eyes", "mouth", "brow", "glasses", "hat", "jewels")) else (.36, .59) if name.startswith(("torso", "over")) else (.15, .09)
    return _trim(_multiplied(a), origin[0] * PX, origin[1] * PX)


@lru_cache(maxsize=32)
def furniture(name):
    return _trim(_multiplied(_load(FILES / f"{name}.webp")), *((1.0 * PX, .35 * PX) if name.startswith("set_") else (.12 * PX, .06 * PX)))


@lru_cache(maxsize=16)
def brows(look):
    return json.loads((FILES / look / "where.json").read_text())


# ------------------------------------------------------------------ drawing

def move(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])


def spin(degrees):
    """Counter-clockwise, in a space where up is positive."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def grow(sx, sy=None):
    return np.diag([sx, sx if sy is None else sy, 1.0])


def under(frame, a, m):
    """Lay picture `a` on the frame; m takes its pixels to the frame's."""
    h, w = a.shape[:2]
    corners = m[:2] @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.0]])
    x0, y0 = np.maximum(np.floor(corners.min(1)).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(corners.max(1)).astype(int) + 1, (frame.shape[1], frame.shape[0]))
    if x1 <= x0 or y1 <= y0:
        return
    q = m[:2].copy(); q[:, 2] -= (x0, y0)
    size = math.sqrt(abs(np.linalg.det(m[:2, :2])))
    p = cv2.warpAffine(a, q, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA if size < .5 else cv2.INTER_LINEAR)
    lay(frame, p, x0, y0)


def lay(frame, p, x0, y0):
    h, w = p.shape[:2]
    spot = frame[y0:y0 + h, x0:x0 + w]
    left = cv2.cvtColor(255 - p[..., 3], cv2.COLOR_GRAY2BGR)
    cv2.add(cv2.multiply(spot, left, scale=1 / 255), p[..., :3], dst=spot)


def limb(frame, m, points, widths, colours, light=(-.42, -.62, .66), hem=False):
    """hem: the end is cut like the edge of a skirt instead of round.
    A soft tube through the points, in metres. widths: [(share of the length, radius)], colours: [(up to this share, colour)]."""
    pts = (m[:2] @ np.c_[points, np.ones(len(points))].T).T
    size = math.sqrt(abs(np.linalg.det(m[:2, :2])))
    seg = np.diff(pts, axis=0)
    length = np.maximum(np.hypot(*seg.T), 1e-6)
    along = np.r_[0, np.cumsum(length)]
    s_at, r_at = np.array([w[0] for w in widths]), np.array([w[1] for w in widths]) * size
    most = r_at.max() + 3
    x0, y0 = np.maximum(np.floor(pts.min(0) - most).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(pts.max(0) + most).astype(int) + 1, (frame.shape[1], frame.shape[0]))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    step = 3
    gx, gy = np.meshgrid(np.arange(x0, x1 + step, step, dtype=np.float32), np.arange(y0, y1 + step, step, dtype=np.float32))
    dx, dy = gx[..., None] - pts[:-1, 0], gy[..., None] - pts[:-1, 1]
    t = np.clip((dx * seg[:, 0] + dy * seg[:, 1]) / length ** 2, 0, 1)
    ex, ey = dx - t * seg[:, 0], dy - t * seg[:, 1]
    d2 = ex * ex + ey * ey
    k = d2.argmin(-1)[..., None]
    pick = lambda q: np.take_along_axis(q, k, -1)[..., 0]
    far = np.sqrt(pick(d2))
    share = (along[k[..., 0]] + pick(t) * length[k[..., 0]]) / along[-1]
    r = np.interp(share, s_at, r_at)
    w, h = int(x1 - x0), int(y1 - y0)
    coarse = np.dstack([far - r, pick(ex) / r, pick(ey) / r, share]).astype(np.float32)
    q = cv2.warpAffine(coarse, np.array([[step, 0, 0], [0, step, 0.0]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    alpha = np.clip(.5 - q[..., 0], 0, 1)
    if hem:
        way = seg[-1] / length[-1]
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        past = (xx - pts[-1, 0]) * way[0] + (yy - pts[-1, 1]) * way[1]
        side = (xx - pts[-1, 0]) * way[1] - (yy - pts[-1, 1]) * way[0]
        r = r_at[-1]
        alpha = alpha * np.clip(.5 + r * .16 * np.sqrt(np.clip(1 - (side / r) ** 2, 0, 1)) - past, 0, 1)
    nx, ny = q[..., 1], q[..., 2]
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    shine = .80 + .27 * (nx * light[0] + ny * light[1] + nz * light[2]) - .10 * (1 - nz) ** 2
    colour = np.empty((h, w, 3), np.float32)
    colour[:] = rgb(colours[-1][1])
    for (end, c), (_, after) in reversed(list(zip(colours, colours[1:]))):
        mix = np.clip((end - q[..., 3]) * along[-1] / 1.5 + .5, 0, 1)[..., None]      # a crisp hem
        colour = colour * (1 - mix) + rgb(c).astype(np.float32) * mix
        shine = shine - .16 * np.clip(1 - np.abs(q[..., 3] - end - .02) * along[-1] / (9 * size / 600), 0, 1) * (q[..., 3] > end)
    out = np.empty((h, w, 4), np.uint8)
    out[..., :3] = np.clip(colour * shine[..., None] * 1.03, 0, 255) * alpha[..., None]
    out[..., 3] = alpha * 255
    lay(frame, out, x0, y0)


def bend(a, b, upper, lower, side):
    """Two bones from a towards b. Returns a smooth line and the end point; `side` says which way the joint points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = b - a
    d = np.clip(np.hypot(*v), abs(upper - lower) + .02, (upper + lower) * .998)
    v = v / max(np.hypot(*v), 1e-6)
    b = a + v * d
    c = (upper ** 2 + d ** 2 - lower ** 2) / (2 * upper * d)
    j = a + upper * (c * v + side * math.sqrt(max(1 - c * c, 0)) * np.array([v[1], -v[0]]))
    p, q = a + (j - a) * .68, j + (b - j) * .32                                  # a rounded elbow or knee
    u = np.linspace(0, 1, 7)[:, None]
    return np.vstack([a, (a + p) / 2, (1 - u) ** 2 * p + 2 * u * (1 - u) * j + u ** 2 * q, (q + b) / 2, b]), b, math.degrees(math.atan2(*(b - j)[::-1]))


# ------------------------------------------------------------------ acting

@dataclass
class Pose:
    """Hands are measured from the hip, feet from the spot on the floor. Units: metres of an adult."""
    hip: float = .682
    lean: float = 0.0
    turn: float = 0.0                         # head, on top of the feeling
    near: tuple = (-.13, -.02)
    far: tuple = (.20, -.02)
    near_hand: str = "relaxed"
    far_hand: str = "relaxed"
    near_angle: float | None = None           # None: in line with the arm
    far_angle: float | None = None
    near_side: float = 1.0                    # which way the elbow points
    far_side: float = 1.0
    near_foot: tuple = (-.085, 0.0, 0.0)      # x, height, angle
    far_foot: tuple = (.085, 0.0, 0.0)
    far_front: bool = False                   # the far arm is in front of the body
    over_face: bool = False                   # hands in front of the head
    x: float = 0.0
    y: float = 0.0                            # height above the floor
    thing: tuple | None = None                # (x, z from the hip, size, angle)
    thing_first: bool = False                 # behind the hands
    flat: bool = False                        # lying down
    before: list = field(default_factory=list)    # furniture behind the person: (picture, x, height)
    after: list = field(default_factory=list)     # furniture in front
    table_thing: tuple | None = None          # (x, height, size)
    eyes: str = ""
    crossed: bool = False                     # sits on the floor with crossed legs


def wave(t, hz, phase=0.0):
    return math.sin(2 * math.pi * hz * t + phase)


def soft(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def pose(action, t, since, seed=0.0, thing=False):
    """Where everything is. t runs with the video; since counts from the moment the scene starts."""
    b = wave(t, .28, seed)                                   # breathing
    p = Pose(hip=.682 + .003 * b, lean=.6 * b, turn=1.2 * wave(t, .17, seed))
    p.near = (-.15 + .006 * b, -.03 + .008 * b); p.far = (.215 + .006 * b, -.03 + .006 * b)
    enter = soft(since / .55)
    if action == "walk":
        k = t * 1.0
        go = min(since / 2.6, 1.0)
        p.x = -1.15 * (1 - go) ** 1.5 if go < 1 else 0.0
        a = 1 - soft((since - 2.1) / .5)                     # comes to a stop
        s, c = wave(k, 1.0), wave(k, 1.0, math.pi / 2)
        p.near_foot = (-.085 * (1 - a) + a * .21 * s, a * .10 * max(c, 0), a * (-16 * s if s < 0 else 10 * s))
        p.far_foot = (.085 * (1 - a) - a * .21 * s, a * .10 * max(-c, 0), a * (16 * s if s > 0 else -10 * s))
        p.near, p.far = (-.10 - .17 * s * a - .04 * (1 - a), .0 + .04 * a * abs(s)), (.13 + .17 * s * a + .06 * (1 - a), .0 + .04 * a * abs(s))
        p.hip += a * (-.030 + .016 * abs(c)); p.lean += 4 * a
    elif action == "talk":
        g, h = wave(t, .55, seed), wave(t, .83, seed + 1)
        p.near, p.near_hand, p.near_angle = (.10 + .05 * g, .20 + .05 * h), "open", 25 + 14 * g
        p.far, p.far_hand, p.far_angle, p.far_front = (.36 + .04 * h, .20 + .07 * g), "open", 45 + 16 * h, True
        p.turn += 2.5 * g; p.lean += 1.5 * h
    elif action == "greet":
        p.far, p.far_hand, p.far_side = (.40 + .035 * wave(t, 1.5), .62 * enter + .1), "open", 1
        p.far_angle = 172 + 17 * wave(t, 1.5, .8); p.turn += 3 * wave(t, .75)
    elif action == "think":
        p.near, p.near_hand, p.near_angle, p.over_face = (.085, .468 + .006 * b), "fist", 160, True
        p.far, p.far_front = (.06, .16), True
        p.turn += 5 + 2.5 * wave(t, .25); p.far_hand, p.far_angle = "relaxed", 200
    elif action == "worry":
        s = .008 * wave(t, 1.1)
        p.near, p.far = (-.155 + s, .80), (.225 - s, .80)
        p.near_hand = p.far_hand = "open"
        p.near_angle, p.far_angle, p.near_side, p.far_side, p.over_face = 150, 212, -1, 1, True
        p.lean += 5; p.turn += 5 + 4.5 * wave(t, .55); p.hip -= .012
    elif action == "cheer":
        j = abs(wave(since, .85)) * math.exp(-since / 4) if since < 6 else 0
        p.y = .15 * j; s = wave(t, 1.7)
        p.near, p.far = (-.33 + .02 * s, .80 + .03 * j), (.38 - .02 * s, .80 + .03 * j)
        p.near_hand = p.far_hand = "fist"; p.near_angle, p.far_angle, p.near_side, p.far_side = 195, 168, -1, 1
        p.near_foot, p.far_foot = (-.11, 0, -26 * j), (.12, 0, -26 * j); p.hip -= .03 * (1 - j); p.turn += 4 * s
    elif action == "phone":
        p.near, p.near_hand, p.near_angle = (.17, .245 + .004 * b), "hold", 118
        p.far, p.far_hand, p.far_angle, p.far_front = (.30, .19 + .006 * wave(t, 1.6)), "relaxed", 128, False
        p.thing, p.thing_first = (.235, .33 + .004 * b, .27, -8), True
        p.turn += 9 + 2 * wave(t, .3); p.lean += 3
    elif action in ("type", "write", "sit"):
        p.hip = .50 + .003 * b
        p.near_foot, p.far_foot = (.20, 0, 0), (.34, 0, 0)
        p.before = [("set_stool", .0, .47)]
        if action == "type":
            p.after = [("set_desk", .33, .73)]
            p.near, p.far, p.far_front = (.20 + .010 * wave(t, 2.1), .255 + .010 * wave(t, 2.9)), (.44 + .010 * wave(t, 2.4), .255 + .010 * wave(t, 3.1, 1)), True
            p.near_angle = p.far_angle = 80; p.lean += 5; p.turn += 4 + 2 * wave(t, .23)
        elif action == "write":
            p.after = [("set_table", .33, .70)]
            p.near, p.near_hand, p.near_angle = (.28 + .03 * wave(t, .9) + .01 * wave(t, 3.1), .245 + .006 * wave(t, 3.7)), "fist", 60
            p.far, p.far_front, p.far_angle = (.42, .235), True, 90
            p.lean += 9; p.turn += 9 + 2 * wave(t, .3); p.table_thing = (.36, .70, .24)
        else:
            p.after = [("set_table", .40, .70)]
            p.near, p.near_angle, p.far, p.far_front, p.far_angle = (.15, .235), 85, (.32, .235 + .003 * b), True, 95
            p.table_thing = (.50, .70, .30); p.turn += 2 * wave(t, .22)
    elif action == "tired":
        s = soft(.5 + .5 * wave(since, .22, -math.pi / 2))
        p.lean += 9 + 3 * s; p.turn += 13 + 6 * s; p.hip -= .02 + .008 * s
        p.near, p.far = (-.03 + .02 * s, -.055 - .01 * s), (.27 + .02 * s, -.055 - .01 * s)
    elif action == "give":
        s = .5 + .5 * wave(t, .3)
        p.near, p.far, p.far_front = (.27 * enter + .02 * s, .215), (.47 * enter + .02 * s, .235), True
        p.near_hand = p.far_hand = "open"; p.near_angle = p.far_angle = 80; p.lean += 5 * enter
        p.thing = (.42 * enter + .02 * s, .385 + .004 * b, .30, 2 * wave(t, .4)); p.thing_first = True
    elif action == "carry":
        s = wave(t, .5)
        p.near, p.far, p.far_front = (.05, .13 + .006 * s), (.38, .15 + .006 * s), False
        p.near_hand = p.far_hand = "hold"; p.near_angle, p.far_angle = 95, 95
        p.thing = (.215, .30 + .006 * s, .44, 1.5 * s); p.thing_first = True; p.lean -= 4
    elif action == "point":
        p.far, p.far_hand, p.far_angle, p.far_front = (.20 + .36 * enter, .45 + .012 * wave(t, .8)), "point", 100, True
        p.turn += 2 * wave(t, .3); p.lean += 2
    elif action == "work":
        s, c = wave(t, 1.05), wave(t, 1.05, math.pi / 2)
        p.after = [("set_counter", .30, .86)]
        p.near, p.near_hand, p.near_angle = (.13 + .035 * s, .275 + .03 * max(c, 0)), "relaxed", 65
        p.far, p.far_hand, p.far_angle, p.far_front = (.50 - .025 * s, .285 + .03 * max(-c, 0)), "relaxed", 280, True
        p.table_thing = (.33, .86, .32); p.lean += 5; p.turn += 8 + 2 * wave(t, .3)
    elif action == "exercise":
        s = soft(.5 + .5 * wave(since, .42, -math.pi / 2))
        p.hip -= .15 * (1 - s); p.near_foot, p.far_foot = (-.16, 0, 0), (.17, 0, 0)
        p.near, p.far = (-.06, .56 + .29 * s), (.23, .56 + .29 * s)
        p.near_hand = p.far_hand = "fist"; p.near_angle = p.far_angle = 180; p.near_side, p.far_side, p.over_face = -1, 1, True
        p.thing = (.085, .575 + .31 * s, .46, -12); p.thing_first = True
    elif action == "squat":
        s = soft(.5 + .5 * wave(since, .40, -math.pi / 2))                                       # down slowly, up again
        p.hip -= .27 * s; p.lean += 4 + 15 * s; p.turn -= 10 * s
        p.near_foot, p.far_foot = (-.15, 0, 0), (.16, 0, 0)
        p.near, p.far, p.far_front = (.10 + .24 * s, .12 + .26 * s), (.22 + .22 * s, .12 + .27 * s), True
        p.near_hand = p.far_hand = "fist"
    elif action == "stretch":
        s = wave(since, .20)
        p.lean += 15 * s; p.turn += 5 * s; p.near_foot, p.far_foot = (-.13, 0, 0), (.14, 0, 0)
        up = soft(since / .8)
        p.near, p.far = (-.12 + .07 * up, .50 + .37 * up), (.20 - .08 * up, .50 + .37 * up)
        p.near_hand = p.far_hand = "open"; p.near_angle = p.far_angle = 180; p.near_side, p.far_side, p.over_face = -1, 1, True
    elif action == "jog":
        s, c = wave(t, 1.2), wave(t, 1.2, math.pi / 2)
        p.y = .035 * abs(c); p.lean += 9; p.hip -= .03
        p.near_foot = (.25 * s, .24 * max(c, 0) ** 1.2 * (.8 - .2 * s), -34 * max(-s, 0) + 12 * max(s, 0))
        p.far_foot = (-.25 * s, .24 * max(-c, 0) ** 1.2 * (.8 + .2 * s), -34 * max(s, 0) + 12 * max(-s, 0))
        p.near, p.far = (.02 - .20 * s, .19 + .05 * abs(s)), (.20 + .20 * s, .20 + .05 * abs(s))
        p.near_hand = p.far_hand = "fist"
    elif action == "plank":
        p.hip = .385 + .006 * b; p.lean = 72; p.turn = -24 + 2 * wave(t, .3); p.x = -.05
        p.near_foot, p.far_foot = (-.455, .05, -58), (-.42, .05, -58)
        floor = lambda x: tuple((spin(p.lean) @ np.array([x, -p.hip + .045, 1.0]))[:2])          # hands stay on the floor
        p.near, p.far = floor(.40), floor(.47); p.near_angle, p.far_angle = 72 + 40, 72 + 40
    elif action == "jump":
        s = .5 - .5 * math.cos(2 * math.pi * .9 * since)
        p.y = .09 * abs(math.sin(2 * math.pi * .9 * since)); p.hip -= .02
        p.near_foot, p.far_foot = (-.06 - .20 * s, 0, 0), (.06 + .20 * s, 0, 0)
        p.near = (-.20 - .34 * math.sin(math.pi * s) + .04 * s, .02 + .82 * s); p.far = (.25 + .34 * math.sin(math.pi * s) - .04 * s, .02 + .82 * s)
        p.near_hand = p.far_hand = "open"; p.near_side, p.far_side, p.over_face = -1, 1, True
    elif action == "breathe":
        s = .5 + .5 * wave(since, .16, -math.pi / 2)
        p.hip = .125; p.crossed = True; p.eyes = "shut"; p.lean = 0; p.turn = 2 - 3 * s
        p.near, p.far = (-.27, .055 + .012 * s), (.32, .055 + .012 * s); p.near_side, p.far_side = -1, 1
        p.near_hand = p.far_hand = "relaxed"; p.near_angle, p.far_angle, p.far_front = -35, 40, True
    elif action == "sleep":
        p = Pose(hip=0, turn=0, near=(.05, .0), far=(.12, .05), flat=True, eyes="shut", y=.405, x=0)
        p.lean = .5 * b
        p.before, p.after = [("set_bed", 0, .39)], [("set_quilt", 0, .39 + .006 * b)]
        p.near_foot, p.far_foot = (.0, 0, 0), (.02, 0, 0)
    if thing and p.thing is None and p.table_thing is None and action in ("stand", "talk", "point", "think", "tired", "walk"):
        p.near, p.near_hand, p.near_angle = (.10, .17 + .004 * b), "hold", 95                    # simply holds it
        p.thing, p.thing_first = (.15, .27 + .004 * b, .25, 0), True
        p.over_face = False
    return p


class Actor:
    """Somebody in the story. The same person looks the same in every scene."""

    def __init__(self, look="man", outfit="casual", colour="blue", seed=0):
        self.id, self.k = look if look in LOOKS else "man", LOOKS.get(look, LOOKS["man"])
        allowed = ("casual", "school", "aodai", "sport") if self.k.child else ("casual", "apron", "office", "farmer", "doctor", "aodai", "coat", "sport", "mandarin", "ancient", "dress" if self.k.female else "king")
        self.outfit = outfit if outfit in allowed else "aodai" if outfit in ("king", "mandarin", "ancient") else "casual"
        self.colour, self.seed = COLOURS.get(colour, COLOURS["blue"]), seed * 1.7
        cloth, skin = self.colour, self.k.skin
        long = {"office": cloth, "doctor": "#FBFAF6", "farmer": "#7A5238", "aodai": cloth, "coat": "#C39A6B", "king": "#EDB73A", "mandarin": "#27508C", "ancient": "#4B3A57"}.get(self.outfit)
        sleeve = "#FBFAF6" if self.outfit == "school" else cloth
        r = self.k.limb
        self.arm_wide = [(0, .058 * r), (.42, .054 * r), (.43, (.054 if long else .043) * r), (.92, (.043 if long else .034) * r), (1, .036 * r)]
        if self.outfit in ("king", "mandarin", "ancient"):                              # wide court sleeves
            q = {"king": .098, "mandarin": .092}.get(self.outfit, .064)
            self.arm_wide = [(0, .060 * r), (.45, .062 * r), (.90, q), (.92, q), (.93, .034 * r), (1, .034 * r)]
        self.arm_paint = [(.93, long), (2, skin)] if long else [(.40, sleeve), (2, skin)]
        shorts = self.k.child and self.outfit != "aodai"
        trousers = {"farmer": "#2C2A33", "doctor": "#4C6B8A", "school": "#2F4470", "office": "#363E54", "aodai": "#F4EFE4", "sport": "#2B3145", "king": "#8E1F2B", "mandarin": "#F1EBDD", "ancient": "#EDE6D6", "coat": "#33394C", "dress": skin}.get(self.outfit, "#3C4A68" if seed % 2 == 0 else "#5B5148")
        self.leg_wide = [(0, .092 * r), (.45, .074 * r), (.46, (.050 if shorts else .073) * r), (.95, (.044 if shorts else .060) * r), (1, .05 * r)]
        self.leg_paint = [(.44, trousers), (.88, skin), (2, "#FBFAF6")] if shorts else [(.95, trousers), (2, skin)]
        self.shoe = {"farmer": "sandal", "school": "dark", "office": "brown", "doctor": "dark", "sport": "red", "aodai": "sandal" if self.k.female else "dark", "king": "dark", "mandarin": "dark", "ancient": "sandal", "dress": "brown"}.get(self.outfit, "red" if shorts else "brown" if seed % 2 else "dark")
        self.hat = {"farmer": "hat", "king": "hat_crown", "mandarin": "hat_winged", "ancient": "hat_turban"}.get(self.outfit, "hat_turban" if self.outfit == "aodai" and self.id in ("uncle", "grandpa") else "")
        if self.outfit == "dress":
            self.leg_wide = [(0, .080 * r), (.5, .056 * r), (.95, .040 * r), (1, .040 * r)]
        if self.outfit == "aodai":                                                    # wide silk trousers
            self.leg_wide = [(0, .080 * r), (.5, .078 * r), (.95, .092 * r), (.96, .04 * r), (1, .04 * r)]
        # Below the hip: (how far down the legs, half width at the top and at the hem, colour)
        w = self.k.wide
        self.skirt = {"aodai": (.84, w * .88, w * .80, cloth), "dress": (.52, w * .92, w * 1.42, cloth), "coat": (.60, w * .98, w * 1.12, "#C39A6B"), "king": (.91, w * .98, w * 1.32, "#EDB73A"),
                      "mandarin": (.89, w * .98, w * 1.26, "#27508C"), "ancient": (.68, w * .94, w * 1.06, "#4B3A57")}.get(self.outfit)

    def tall(self):
        return (.665 + .515) * self.k.body + .45 * self.k.head

    def face(self, feeling, t, talking, shut=""):
        """(eyes, mouth) at this moment."""
        eyes, mouth, speech, *_ = FEELINGS[feeling]
        blink = (t + self.seed) % 3.7
        if eyes in ("open", "wide", "half") and blink < .20:
            eyes = "shut" if .05 < blink < .14 else "half"
        if shut:                                                                    # asleep, or breathing with closed eyes
            return shut, "smile" if feeling != "worried" else "wavy"
        if talking:
            beat = int(t * 7.5)
            if (beat * 7 + int(self.seed * 3)) % 9 < 7:                            # words, with short breaks
                mouth = speech[(beat * 5 + beat // 3 + int(self.seed)) % len(speech)]
        return shut or eyes, mouth

    def draw(self, frame, base, action, feeling, t, since, talking=False, thing=None, scarf=""):
        """base takes metres (x right, y up, floor at 0, facing right) to the frame's pixels. thing: a picture to hold."""
        k, f = self.k, FEELINGS[feeling]
        p = pose(action, t, since, self.seed, thing is not None)
        s = k.body
        if k.child and action in ("type", "write", "sit", "work"):                 # a child gets a higher seat, or a step to stand on
            up = .34
            if action == "work":
                p.y = up * s
            else:
                p.hip += up
                p.near_foot, p.far_foot = (.17, up * .8, 0), (.30, up * .8, 0)
                p.before = [("set_stool", 0, p.hip * s - .02)]
        here = base @ move(p.x, p.y)
        if p.flat:
            here = base @ move(-.12, p.y) @ spin(90)
        for name, x, z in p.before:
            self._put(frame, furniture(name), base @ move(p.x + x, z), 1.0)
        # From here on, one unit is one metre of an adult
        me = here @ move(0, p.hip * s) @ grow(s)
        upper = me @ spin(-p.lean)
        w = k.wide
        near_at, far_at = (-.80 * w, .432), (.74 * w, .432)
        arm = lambda at, to, side: bend(at, to, .245, .235, side)
        near, near_end, near_dir = arm(near_at, p.near, p.near_side)
        far, far_end, far_dir = arm(far_at, p.far, p.far_side)

        def draw_arm(line, end, way, angle, shape):
            limb(frame, upper, line, self.arm_wide, self.arm_paint)
            self._put(frame, part(self.id, f"hand_{shape}"), upper @ move(*end) @ spin(way + 90 if angle is None else angle), .92 * max(k.limb, .9))

        legs = {}

        def draw_leg(x, foot):
            fx, fz, turn = foot
            if p.crossed:                                                          # shins on the floor, one over the other
                way = 1 if x < 0 else -1
                u = np.linspace(0, 1, 9)[:, None]
                a, j, e = np.array([x, -.01]), np.array([x - way * .40, -.055]), np.array([x + way * .10, -.075 - .012 * way])
                line = (1 - u) ** 2 * a + 2 * u * (1 - u) * j + u ** 2 * e
                limb(frame, me, line, self.leg_wide, self.leg_paint)
                self._put(frame, furniture(f"shoe_{self.shoe}"), me @ move(*e) @ spin(-8 * way) @ grow(.8 * way, .8), 1.0)
                return
            ground = -p.hip if not p.flat else -.68
            _line, end, _ = bend((x, -.02), (fx, ground + .088 + fz), .295, .285, -1)
            legs[x] = _line
            limb(frame, me, _line, self.leg_wide, self.leg_paint)
            self._put(frame, furniture(f"shoe_{self.shoe}"), me @ move(*end) @ spin(turn), 1.0)

        def held():
            if p.thing and thing is not None:
                x, z, size, angle = p.thing
                self._thing(frame, thing, upper @ move(x, z), size, angle)
        if not p.far_front and not p.over_face:
            draw_arm(far, far_end, far_dir, p.far_angle, p.far_hand)
        draw_leg(.072, p.far_foot); draw_leg(-.072, p.near_foot)
        if self.skirt and len(legs) == 2:                                          # cloth that hangs between the two legs and moves with them
            down, top, wide, colour = self.skirt
            a, b_ = legs.values()
            mid, apart = (a + b_) / 2, np.hypot(*(a - b_).T) / 2
            along = np.r_[0, np.cumsum(np.hypot(*np.diff(mid, axis=0).T))]
            at = np.linspace(0, down * along[-1], 9)
            line = np.c_[np.interp(at, along, mid[:, 0]), np.interp(at, along, mid[:, 1])]
            half = np.maximum(np.linspace(top, wide, 9) ** 1.0, 0 if self.outfit == "aodai" and p.hip > .6 else np.interp(at, along, apart) + .062 * k.limb)
            line[0, 1] += .05
            border = {"king": "#2E7F8C", "mandarin": "#B8433C"}.get(self.outfit)
            limb(frame, me, line, list(zip(np.linspace(0, 1, 9), half)), [(.80, colour), (.825, "#F0CF7C"), (.95, border), (2, "#F0CF7C")] if border else [(2, colour)], hem=True)
            if self.outfit == "coat":                                               # open in front
                limb(frame, me, line + np.array([.012, 0]), [(0, .022), (1, .034)], [(2, "#2C3142")], hem=True)
        self._put(frame, part(self.id, f"torso_{self.outfit}", self.colour), upper, 1.0)
        # The head
        lift, slant, tilt = f[3], f[4], f[5]
        head = upper @ move(0, .515) @ spin(-(p.turn + tilt) + p.lean * .4) @ grow(k.head / s) @ move(0, .215)
        eyes, mouth = self.face(feeling, t, talking, p.eyes)
        for name in ("head", f"eyes_{eyes}", f"mouth_{mouth}"):
            self._put(frame, part(self.id, name), head, 1.0)
        for name, way in (("brow_far", -1), ("brow_near", 1)):
            x, z = brows(self.id)[name]
            self._put(frame, part(self.id, name), head @ move(x, z + lift) @ spin(way * slant) @ move(-x, -z), 1.0)
        for name, on in (("glasses", self.id == "uncle" and self.outfit not in ("king", "mandarin", "ancient")), (self.hat, self.hat and not p.flat), ("jewels", k.female and self.outfit in ("aodai", "dress", "coat"))):
            if on:
                self._put(frame, part(self.id, name), head, 1.0)
        if self.outfit in ("aodai", "coat", "king", "mandarin", "ancient"):
            self._put(frame, part(self.id, f"over_{self.outfit}", self.colour), upper, 1.0)
        if scarf and not k.child and not p.flat and self.outfit != "coat":
            self._put(frame, part(self.id, "over_scarf", COLOURS[scarf]), upper, 1.0)
        if p.thing_first:
            held()
        for name, x, z in p.after if action not in ("write", "sit", "work") else []:
            self._put(frame, furniture(name), base @ move(p.x + x * (s if name != "set_quilt" else 1), z), 1.0)
        if action in ("write", "sit", "work"):                                       # hands rest on top of the table
            for name, x, z in p.after:
                self._put(frame, furniture(name), base @ move(p.x + x, z), 1.0)
            if p.table_thing and thing is not None:
                x, z, size = p.table_thing
                self._thing(frame, thing, base @ move(p.x + x, z + size * .40), size, 0)
        if action != "type" and (p.far_front or p.over_face):
            draw_arm(far, far_end, far_dir, p.far_angle, p.far_hand)
        if not p.flat and action != "type":
            draw_arm(near, near_end, near_dir, p.near_angle, p.near_hand)
        if not p.thing_first:
            held()

    @staticmethod
    def _put(frame, q, m, size):
        under(frame, q.a, m @ grow(size / PX, -size / PX) @ move(-q.x, -q.y))

    @staticmethod
    def _thing(frame, a, m, size, angle):
        """Things are never mirrored, so writing on them stays readable."""
        x, y = (m @ np.array([0, 0, 1.0]))[:2]
        k = math.sqrt(abs(np.linalg.det(m[:2, :2]))) * size / a.shape[1]
        under(frame, a, move(x, y) @ grow(k, -k) @ spin(angle) @ grow(1, -1) @ move(-a.shape[1] / 2, -a.shape[0] / 2))


def shadow(frame, x, y, wide):
    """A soft shadow on the floor."""
    w, h = int(wide), int(wide * .20)
    if w < 4 or h < 4:
        return
    a = _shadow()
    under(frame, a, np.array([[w / a.shape[1], 0, x - w / 2], [0, h / a.shape[0], y - h / 2], [0, 0, 1]]))


@lru_cache(maxsize=1)
def _shadow():
    y, x = np.mgrid[-1:1:128j, -1:1:256j]
    a = np.zeros((128, 256, 4), np.uint8)
    a[..., 3] = 105 * np.clip(1 - np.hypot(x, y), 0, 1) ** .8
    a[..., :3] = (np.array((20, 18, 40)) * (a[..., 3:] / 255)).astype(np.uint8)
    return a
