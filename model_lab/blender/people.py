"""The people in the stories: heads, faces, clothes, hands, and furniture, drawn as separate pictures.

The app joins the pictures and moves them (app/actors.py), so one set of pictures can act out any story.
Everyone is drawn turned a little to the right; the app mirrors them to look left.
Clothes that can change colour are drawn in one plain green, which the app replaces.

    python people.py --out ../../assets/people
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy  # before bmesh, which is part of it
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fox_model import lin  # noqa: E402
from kit import add, ball, box, cyl, lathe, light, plate, sheet, text, tube  # noqa: E402

SAMPLES = 24
EXTRA = False                   # only the special clothes and hats
PX = 640                        # pixels per metre
YAW = 28                        # how far everyone is turned to the right
CLOTH = "#4FB06A"               # the colour the app replaces
WHITE, INK = "#FBFAF6", "#2A1B18"

LOOKS = {
    "man": dict(skin="#E3AE86", hair="#241A18", style="short", size=1.0, wide=.205),
    "woman": dict(skin="#EDBE99", hair="#2B1B18", style="long", size=.95, wide=.168, female=True),
    "uncle": dict(skin="#D79E74", hair="#2A2320", style="side", size=1.0, wide=.22, glasses=True, belly=.03),
    "aunt": dict(skin="#E6B38B", hair="#33211B", style="wavy", size=.94, wide=.185, female=True, belly=.02),
    "grandpa": dict(skin="#D49C74", hair="#E4E0DA", style="bald", size=.95, wide=.195, beard=True, old=True),
    "grandma": dict(skin="#DDA981", hair="#D9D5D0", style="bun", size=.89, wide=.18, female=True, old=True, belly=.02),
    "boy": dict(skin="#E8B48B", hair="#231917", style="bowl", size=.70, wide=.165, child=True),
    "girl": dict(skin="#F0C19C", hair="#2B1B18", style="tails", size=.68, wide=.155, child=True, female=True),
}
ADULT, CHILD = ("casual", "apron", "office", "farmer", "doctor", "aodai", "coat", "sport", "mandarin", "ancient"), ("casual", "school", "aodai", "sport")
MEN, WOMEN = ("king",), ("dress",)
HATS = {"king": "crown", "mandarin": "winged", "ancient": "turban"}


def wardrobe(look):
    return CHILD if look.get("child") else ADULT + (WOMEN if look.get("female") else MEN)

EYES = ("open", "half", "shut", "glad", "wide")
MOUTHS = ("smile", "flat", "sad", "wavy", "laugh", "small", "wide", "round")


# ------------------------------------------------------------------ the head

def shape(p):
    """From a ball to a head: full cheeks, a soft chin, a flatter back."""
    x, y, z = p
    k = 1 + .17 * math.exp(-((z + .66) / .34) ** 2)
    return Vector((x * .188 * k, y * .182 * (1 + .03 * (z < 0)) * k, z * .205))


def skull(grow=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1)
    for v in bm.verts:
        v.co = shape(v.co) * grow
    return bm


class Head:
    def __init__(self, look):
        self.k = look
        bm = skull()
        self.tree = BVHTree.FromBMesh(bm)
        me = bpy.data.meshes.new("head"); bm.to_mesh(me); bm.free()
        skin = look["skin"]
        self.base = [add(me, skin, "soft_skin", name="head")]
        for s in (-1, 1):
            self.base.append(ball((s * .188, .012, -.01), (.026, .036, .05), skin, "soft_skin"))
        self.base.append(ball(self.on(0, -.035, .012), (.026, .026, .023), skin, "soft_skin"))
        self.base.append(cyl((0, .025, -.235), .062, .13, skin, "soft_skin"))
        for s in (-1, 1):                                                     # a little colour in the cheeks
            self.base.append(self.patch([(s * .115 + .032 * math.cos(a), -.062 + .021 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], "#E79F85", .0012, "blush"))
        if look.get("old"):
            for s in (-1, 1):
                self.base.append(self.line([(s * .072, -.045), (s * .098, -.075), (s * .1, -.105)], .0022, "#B27C5B"))
                self.base.append(self.line([(s * .135, .02), (s * .152, .03)], .0018, "#B27C5B"))
            self.base.append(self.line([(-.05, .128), (0, .133), (.05, .128)], .0018, "#B27C5B"))
        self.hair()

    def on(self, x, z, off=0.0):
        hit = self.tree.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
        p, n = hit[0], hit[1]
        return tuple(p + n * off) if p else (x, 0, z)

    def line(self, pts, r, colour, finish="matt", off=.001, taper=None):
        return tube([self.on(x, z, off) for x, z in pts], r, colour, finish, taper=taper)

    def patch(self, outline, colour, off, finish="matt", rings=6):
        """A flat shape laid onto the face."""
        c = np.mean(outline, 0)
        v, n = [self.on(*c, off)], len(outline)
        for r in range(1, rings + 1):
            v += [self.on(*(c + (np.array(p) - c) * r / rings), off) for p in outline]
        f = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
        f += [(1 + (r - 1) * n + j, 1 + r * n + j, 1 + r * n + (j + 1) % n, 1 + (r - 1) * n + (j + 1) % n) for r in range(1, rings) for j in range(n)]
        me = bpy.data.meshes.new("patch"); me.from_pydata(v, [], f)
        return add(me, colour, finish, name="patch")

    # -------------------------------------------------------------- hair

    def cap(self, line, thick=1.075):
        """Hair lying on the head: everything above line(direction), where direction is 0 in front and pi at the back."""
        bm = skull(thick)
        away = [v for v in bm.verts if v.co.z < line(abs(math.atan2(v.co.x, -v.co.y)))]
        bmesh.ops.delete(bm, geom=away, context="VERTS")
        me = bpy.data.meshes.new("cap"); bm.to_mesh(me); bm.free()
        o = add(me, self.k["hair"], "hair", name="cap")
        m = o.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = .022, -1
        self.base.append(o)

    def lock(self, pts, r, taper=(.55, 1, .85, .12)):
        self.base.append(tube(pts, r, self.k["hair"], "hair", taper=taper))

    def sweep(self, x0, x1, n, top, end, r=.03, drop=0.0):
        """A row of locks combed from the parting to the side."""
        for t in np.linspace(0, 1, n):
            x = x0 + (x1 - x0) * t
            a = self.on(x * .35 + x0 * .3, top, .02)
            m = self.on(x * .8, (top + end) / 2 + .02, .03)
            b = self.on(x, end - drop * t, .012)
            self.lock([a, m, b], r)

    def hair(self):
        style, front = self.k["style"], lambda lo, hi, at=1.05, soft=.35: (lambda a: hi + (lo - hi) * min(max((a - at) / soft, 0), 1))
        if style == "short":
            self.cap(front(-.03, .115))
            for i, x in enumerate(np.linspace(-.12, .115, 8)):                # a loose quiff, brushed up and over
                a = self.on(x, .118, .008)
                self.lock([a, (x + .012, a[1] - .022, .172 + .008 * (i % 2)), (x + .035, a[1] + .02, .212 + .006 * (i % 3)), (x + .045, a[1] + .085, .208)], .034, taper=(.9, 1.05, 1, .5))
        elif style == "side":
            self.cap(front(-.045, .135))
            for i, x in enumerate(np.linspace(-.12, .13, 8)):
                a = self.on(x, .135, .006)
                self.lock([a, (x + .03, a[1] + .012, .182), (x + .06, a[1] + .06, .2)], .027, taper=(.8, 1, .4))
        elif style == "long":
            self.cap(front(-.12, .12, 1.0))
            for s in (-1, 1):                                                 # parted in the middle, tucked behind the shoulders
                for i in range(6):
                    q = i / 5
                    self.lock([(s * .008, -.115 + .05 * q, .2 + .006 * i), (s * (.12 + .02 * q), -.135 + .08 * q, .125), (s * (.195 + .01 * q), -.05 + .08 * q, -.02), (s * (.185 - .01 * q), .0 + .075 * q, -.2), (s * (.17 - .02 * q), .02 + .06 * q, -.28 - .015 * (i % 2))], .036, taper=(.5, .9, 1, 1, .25))
            for x in np.linspace(-.14, .14, 8):
                self.lock([(x * .5, .1, .19), (x, .175, .06), (x * 1.05, .165, -.15), (x, .12, -.29)], .046, taper=(.5, 1, 1, .4))
        elif style == "wavy":
            self.cap(front(-.13, .118, 1.0))
            for i in range(9):
                q = i / 8
                self.lock([(-.05, -.13 + .04 * q, .195), (.06 + .07 * q, -.155 + .06 * q, .185 - .03 * q), (.15 + .03 * q, -.11 + .08 * q, .09 - .05 * q)], .032)
            for i in range(4):
                self.lock([(-.05, -.12 + .04 * i, .195), (-.14, -.115 + .04 * i, .14), (-.185, -.06 + .04 * i, .04)], .032)
            for a in np.linspace(.42 * math.pi, 1.58 * math.pi, 11):          # curls around the jaw and neck
                for z, r in ((.0, .052), (-.08, .058), (-.155, .052)):
                    self.base.append(ball((.185 * math.sin(a) * 1.04, -.17 * math.cos(a) + .02, z + .012 * math.sin(a * 7)), r, self.k["hair"], "hair"))
        elif style == "bald":
            self.cap(lambda a: .25 if a < 1.5 else .25 - .30 * min((a - 1.5) / .45, 1), 1.05)
            for s in (-1, 1):
                for z in (.045, .01, -.03):
                    self.base.append(ball((s * .183, .05, z), (.026, .05, .032), self.k["hair"], "hair"))
        elif style == "bun":
            self.cap(front(-.09, .125, 1.0, .5), 1.06)
            for s in (-1, 1):
                for i in range(6):
                    q = i / 5
                    self.lock([(s * .004, -.13 + .045 * q, .183 + .006 * i), (s * .1, -.13 + .06 * q, .158), (s * .188, -.03 + .04 * q, .04)], .024, taper=(.6, 1, .9, .5))
            self.base.append(ball((0, .13, .215), (.085, .08, .075), self.k["hair"], "hair"))
            self.base.append(tube([(-.13, .08, .25), (.13, .17, .235)], .007, "#B2413B", "shiny", smooth=False))
        elif style == "bowl":
            self.cap(front(-.045, .09, 1.05))
            for i, x in enumerate(np.linspace(-.145, .145, 10)):
                self.lock([(x * .35, -.02, .222), (x * .75, -.105, .185), self.on(x * .95, .125, .022), self.on(x, .072 + .008 * (i % 2), .012)], .034, taper=(.6, 1, .95, .35))
            self.lock([(0, .02, .21), (.01, .03, .26), (.05, .01, .275)], .016)
        elif style == "tails":
            self.cap(front(-.07, .1, 1.05))
            for i, x in enumerate(np.linspace(-.14, .14, 9)):
                self.lock([(x * .35, -.02, .222), (x * .75, -.105, .185), self.on(x * .95, .135, .02), self.on(x, .088 + .008 * (i % 2), .012)], .032, taper=(.6, 1, .95, .35))
            for s in (-1, 1):
                self.base.append(ball((s * .19, .05, .1), .03, "#F2607A", "shiny"))
                for d in (-.02, .015, .045):
                    self.lock([(s * .2, .05 + d, .1), (s * .275, .05 + d, .07), (s * .285, .045 + d, -.05), (s * .24, .04 + d, -.13)], .036, taper=(.6, 1, 1, .15))
        if self.k.get("beard"):
            for i, x in enumerate(np.linspace(-.045, .045, 7)):
                self.lock([self.on(x, -.158, .0), (x * .85, -.175, -.215), (x * .3, -.165, -.29 + abs(x) * .6)], .017, taper=(.8, 1, .8, .2))
            for s in (-1, 1):
                self.lock([self.on(s * .006, -.077, .008), self.on(s * .04, -.082, .01), self.on(s * .072, -.102, .006)], .011, taper=(.9, 1, .7, .15))

    # -------------------------------------------------------------- the face

    def eye(self, s, state):
        x, z = s * .074, .012
        out, lash = [], .0058 if self.k.get("female") else .0044
        if state in ("shut", "glad"):
            bow = -.016 if state == "shut" else .024
            pts = [(x + q * .036, z - .004 + bow * (1 - q * q)) for q in np.linspace(-1, 1, 9)]
            return [self.line(pts, lash, INK, off=.003, taper=(.5, 1, 1, .5))]
        up = {"open": .040, "half": .012, "wide": .047}[state]
        w, dn = (.0365, .037) if state != "wide" else (.039, .043)
        eye = [(x + w * math.cos(a), z + (up if math.sin(a) > 0 else dn) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        out.append(self.patch(eye, WHITE, .002, "eye"))
        inside = lambda cx, cz, r: [(min(max(cx + r * math.cos(a), x - w * .97), x + w * .97), min(cz + r * 1.08 * math.sin(a), z + up * math.sqrt(max(1 - ((cx + r * math.cos(a) - x) / w) ** 2, 0)) * .98)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        cx, cz = x + .004, z - .001
        out.append(self.patch(inside(cx, cz, .0255), "#4A2A1C", .003, "eye")); out.append(self.patch(inside(cx, cz, .0145), "#140C0A", .004, "eye"))
        if state != "half":
            out.append(self.patch([(cx - .0095 + .0066 * math.cos(a), cz + .0125 + .0066 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], "#FFFFFF", .0052, "glow"))
        out.append(self.patch([(cx + .009 + .003 * math.cos(a), cz - .011 + .003 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], "#FFFFFF", .0052, "glow"))
        top = [(x + w * 1.03 * math.cos(a), z + up * math.sin(a)) for a in np.linspace(math.pi, 0, 13)]
        out.append(self.line(top, lash, INK, off=.004, taper=(.4, 1, 1, .5)))
        if self.k.get("female"):
            for a in (.32, .62):
                a = a if s > 0 else math.pi - a
                p = (x + w * math.cos(a), z + up * math.sin(a))
                out.append(self.line([p, (p[0] + s * .012, p[1] + .009)], .003, INK, off=.005))
        return out

    def eyes(self, state):
        return self.eye(-1, state) + self.eye(1, state)

    def mouth(self, name):
        z, lip = -.098, "#8E3B33" if not self.k.get("female") else "#C2504F"
        w = {"smile": .046, "flat": .034, "sad": .036, "wavy": .04}.get(name)
        if w:
            bend = {"smile": .020, "flat": .002, "sad": -.016, "wavy": 0}[name]
            pts = [(q * w, z - bend * (1 - q * q) + (.0065 * math.sin(q * 6.5) if name == "wavy" else 0)) for q in np.linspace(-1, 1, 13)]
            return [self.line(pts, .0048, lip, off=.002, taper=(.4, 1, 1, .4))]
        w, up, dn = {"laugh": (.054, .010, .050), "small": (.026, .008, .015), "wide": (.040, .012, .030), "round": (.021, .020, .026)}[name]
        edge = [(w * math.cos(a), z + (up if math.sin(a) > 0 else dn) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        out = [self.patch(edge, "#6A1F22", .002, "matt"), self.line(edge + edge[:1], .0036, lip, off=.003)]
        if name in ("laugh", "wide"):
            t = [(w * .86 * math.cos(a), z + (up * .86 if math.sin(a) > 0 else dn * .24) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)]
            out.append(self.patch(t, "#FFFFFF", .0035, "eye"))
            out.append(self.patch([(w * .55 * math.cos(a), z - dn * .68 + dn * .25 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], "#E0706B", .0035))
        return out

    def brow(self, s):
        thick = .0062 if self.k.get("female") else .0092
        colour = self.k["hair"] if not self.k.get("old") else "#BDB7AF"
        return [self.line([(s * (.04 + .068 * q), .079 + .011 * math.sin(q * 2.4)) for q in np.linspace(0, 1, 7)], thick, colour, "hair", off=.004, taper=(.8, 1, .8, .25))]

    def glasses(self):
        out = []
        for s in (-1, 1):
            pts = [(s * .076 + .053 * math.cos(a), .008 + .046 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
            out.append(tube([(x, -.205 + .5 * x * x, z) for x, z in pts], .0052, "#2B2F3D", "shiny", closed=True))
            out.append(tube([(s * .129, -.197, .02), (s * .185, -.09, .02), (s * .195, .02, .01)], .005, "#2B2F3D", "shiny"))
        out.append(tube([(-.024, -.204, .016), (0, -.21, .021), (.024, -.204, .016)], .005, "#2B2F3D", "shiny"))
        return out

    def hat(self):
        """A nón lá with its strap."""
        out = [lathe((0, .01, .10), [(.0, .235), (.012, .232), (.35, .0), (.345, -.006), (.01, .222)], "#EFDDAE", "matt")]
        for i in range(1, 12):
            r = .35 * i / 11.5
            out.append(tube([(r * math.cos(a), .01 + r * math.sin(a), .1 + .235 * (1 - r / .35) + .0016) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], .0018, "#C9AE73", closed=True))
        return out


    def turban(self, colour="#2C2740", band=None):
        """Khăn vấn: a long cloth wound round the head."""
        out = []
        for i in range(4):
            k, z = 1.0 + .03 * i, .098 + .026 * i
            r = lambda a: (.196 * k * math.sin(a), -.186 * k * math.cos(a) + .012 * i, z + .020 * math.cos(a) * (1 - .3 * i))
            out.append(tube([r(a) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .021, band if band and i == 1 else colour, "cloth", closed=True))
        return out

    def winged(self):
        """Mũ cánh chuồn: the black hat of a court official, with two stiff wings."""
        o = "#1B1922"
        out = [lathe((0, .01, .085), [(.205, 0), (.212, .03), (.205, .09), (.178, .135), (.0, .15)], o, "shiny"), lathe((0, .06, .19), [(.125, 0), (.13, .07), (.105, .125), (0, .14)], o, "shiny")]
        out.append(tube([(.209 * math.sin(a), -.209 * math.cos(a) + .01, .098) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .009, "#E5B54A", "metal", closed=True))
        out.append(ball((0, -.196, .15), (.028, .012, .028), "#E5B54A", "metal")); out.append(ball((0, -.208, .15), (.012, .008, .012), "#C0392B", "shiny"))
        for s in (-1, 1):
            wing = [(s * (.19 + .27 * u), .20 + .03 * math.sin(u * math.pi) + .034 * math.sin(math.pi * min(u * 1.1, 1)) * w) for w, us in ((1, np.linspace(0, 1, 12)), (-1, np.linspace(1, 0, 12))) for u in us]
            out.append(plate(wing, .008, o, "shiny", at=(0, .07, 0), r=.002)); out.append(tube([(x, .07, z) for x, z in wing], .004, "#E5B54A", "metal", closed=True))
        return out

    def crown(self):
        """A king's gold hat with a phoenix-tail back, beads, and red stones."""
        g = "#E9B644"
        out = [lathe((0, .01, .08), [(.207, 0), (.214, .035), (.206, .10), (.17, .15), (0, .165)], g, "metal"), lathe((0, .065, .20), [(.12, 0), (.125, .08), (.09, .14), (0, .15)], g, "metal")]
        for z, q in ((.092, .212), (.150, .210)):
            out.append(tube([(q * math.sin(a), -q * math.cos(a) + .01, z) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .009, "#F6D275", "metal", closed=True))
        for i, a in enumerate(np.linspace(-1.2, 1.2, 7)):
            out.append(ball((.214 * math.sin(a), -.214 * math.cos(a) + .01, .121), .016 if i != 3 else .024, "#C0282B" if i % 2 else "#2E8C6A", "shiny"))
        for s in (-1, 1):
            out.append(tube([(s * .205, -.03, .09), (s * .213, -.05, -.05), (s * .20, -.05, -.17)], .006, "#C0282B", "cloth")); out.append(ball((s * .20, -.05, -.18), .013, "#F6D275", "metal"))
        for x, h, c in ((0, .17, "#F6D275"), (-.075, .125, g), (.075, .125, g), (-.135, .08, "#F6D275"), (.135, .08, "#F6D275")):       # flames of gold
            out.append(plate([(x + q * .040 * math.sin(math.pi * min(t * 1.25, 1)) ** .8 * (1 - .15 * t), .235 + h * t) for q, ts in ((1, np.linspace(0, 1, 12)), (-1, np.linspace(1, 0, 12))) for t in ts], .012, c, "metal", at=(0, -.03, 0), r=.004))
            out.append(ball((x, -.047, .262), .011, "#C0282B", "shiny"))
        return out

    def jewels(self):
        """Earrings that hang below the ears."""
        out = []
        for s in (-1,):
            out.append(ball((s * .206, -.030, -.055), .010, "#F0C766", "metal")); out.append(ball((s * .208, -.034, -.086), (.017, .017, .022), "#FFF4E6", "shiny"))
        return out


# ------------------------------------------------------------------ clothes: the hip is at the origin, the neck at .52

def torso(look, outfit):
    """Upper body. Arms and legs are drawn by the app; the shoulders here are round so the arms join well."""
    w, fem, belly = look["wide"], look.get("female"), look.get("belly", 0)
    kid = look.get("child")
    waist, hip, deep = (w * .74, w * .92, .115) if fem else (w * .86 + belly, w * .84 + belly * .7, .125)
    colour = {"doctor": WHITE, "school": WHITE, "farmer": "#7A5238", "king": "#EDB73A", "coat": WHITE, "ancient": "#4B3A57", "mandarin": "#27508C"}.get(outfit, CLOTH)

    def body(profile, colour, finish="cloth", grow=0.0, y=0.0, open_front=0.0):
        zs, rx, ry = (np.array(q, float) for q in zip(*profile))
        def fn(u, v):
            a = -math.pi / 2 + open_front + u * (2 * math.pi - 2 * open_front)
            z = zs[0] + (zs[-1] - zs[0]) * v
            x, d = np.interp(z, zs, rx) + grow, np.interp(z, zs, ry) + grow
            return np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .85 * x, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .85 * d + y, z
        return sheet(fn, 72, 44, colour, finish, thick=.008)
    from scipy.interpolate import PchipInterpolator as P
    zz = np.linspace(-.06, .53, 60)
    key = [-.06, 0, .14, .26, .36, .44, .485, .515, .53]
    rx = P(key, [hip * .99, hip, waist * 1.02, w * .90, w * .985, w * .95, w * .66, .078, .066])(zz)
    ry = P(key, [deep, deep + belly * .6, deep * .9 + belly * 1.5, deep * 1.02 + belly, deep * 1.04, deep * .92, deep * .74, .072, .062])(zz)
    base = list(zip(zz, rx, ry))
    hem = -.13 if outfit == "farmer" else -.06
    low = [(z, hip * (1.0 + .10 * (hem - z) / (hem + .061) if hem < -.07 else 1.0), deep) for z in (np.linspace(hem, -.065, 4) if hem < -.07 else [])]
    if outfit == "office":
        body(base, WHITE)
        body([(z, a, b) for z, a, b in base if z < .505], CLOTH, grow=.014, open_front=.32 if not fem else .26)
        for s in (-1, 1):                                                       # lapels
            sheet(lambda u, v, s=s: (s * (.030 + .052 * u * np.sin(v * 2.6) + .028 * v), -(deep * 1.04 + .026 - .055 * np.clip(v - .55, 0, 1)), .20 + .29 * v), 6, 18, CLOTH, "cloth", thick=.008)
        if not fem:
            plate([(-.012, .47), (.012, .47), (.022, .22), (0, .19), (-.022, .22)], .008, "#C0473F", "cloth", at=(0, -deep * 1.08 - .012, 0), r=.003)
            plate([(-.017, .48), (.017, .48), (.011, .452), (-.011, .452)], .014, "#C0473F", "cloth", at=(0, -deep * 1.02 - .008, 0), r=.004)
    else:
        body(low + base, colour)
    if outfit == "doctor":
        body([(z, a, b) for z, a, b in base if z > .2], "#5FA9C8", grow=-.004)
        sheet(lambda u, v: (.0 + (u - .5) * .075 * v, -(deep * 1.06 + .008 - .05 * np.clip(v - .5, 0, 1)), .30 + .205 * v), 8, 12, "#5FA9C8", "cloth", thick=.004)
        b = belly * 1.25
        tube([(-.07, -.03, .52), (-.082, -.112 - b * .4, .42), (-.05, -.144 - b, .30), (0, -.15 - b, .265), (.05, -.144 - b, .30), (.082, -.112 - b * .4, .42), (.07, -.03, .52)], .0072, "#35405C", "shiny")
        tube([(0, -.15 - b, .265), (.03, -.153 - b, .2)], .0072, "#35405C", "shiny"); ball((.034, -.158 - b, .185), (.02, .01, .02), "#C9D2DC", "metal")
    if outfit == "casual":
        tube([(.07 * math.cos(a), .068 * math.sin(a), .517 - .012 * math.sin(a) * -1) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .0085, CLOTH, "cloth", closed=True)
        if not fem and not kid:                                                 # a shirt front with buttons
            box((0, -deep * 1.03 - .009, .24), (.028, .01, .44), CLOTH, "cloth", r=.004)
            for z in np.linspace(.08, .42, 5):
                ball((0, -deep * 1.02 - .017 - belly * (1 if z < .3 else .4), z), (.006, .004, .006), WHITE, "shiny")
        if kid:
            star = [((.052 if i % 2 == 0 else .024) * math.sin(i * math.pi / 5), .27 + (.052 if i % 2 == 0 else .024) * math.cos(i * math.pi / 5)) for i in range(10)]
            plate(star, .006, "#FFD25A", "cloth", at=(0, -deep * 1.06 - .008, 0), r=.004)
    front = lambda z: -(float(np.interp(z, zz, ry)) + .008)
    ring = lambda r, z, c, k=1.0, fin="cloth": tube([(.070 * k * math.cos(a), .066 * k * math.sin(a), z + .010 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], r, c, fin, closed=True)
    over = []                                                                  # drawn in front of the neck
    if outfit == "aodai":                                                       # a stand-up collar, buttons to the armpit, a sprig of lotus
        for z in np.linspace(.512, .572, 6):
            over.append(ring(.0085, z, CLOTH, 1.02 - (z - .512) * 1.2))
        over.append(ball((-.018, -.073, .545), .008, "#F3D58A", "metal"))
        for t in np.linspace(.05, 1, 7):
            x = -w * .80 * t; z = .492 - .115 * t ** 1.6
            ball((x, front(z) * math.sqrt(max(1 - (x / (w * 1.05)) ** 2, .05)) - .004, z), (.0062, .005, .0062), "#F3D58A", "metal")
    if outfit == "aodai" and fem:
        f = lambda x, z: (x, front(z) * math.sqrt(max(1 - (x / (w * 1.1)) ** 2, .1)) - .003, z)
        tube([f(.06 * w / .17, .05), f(.09 * w / .17, .15), f(.055 * w / .17, .25), f(.075 * w / .17, .33)], .0022, "#F3D58A", "cloth")
        for x, z, k in ((.075, .335, 1.7), (.05, .22, 1.3), (.095, .13, 1.1)):
            x *= w / .17
            for a in (-60, -30, 0, 30, 60):
                q = math.radians(a); ball(f(x + .020 * k * math.sin(q), z + .018 * k * math.cos(q)), (.0085 * k, .004, .0135 * k), "#FFF3DC" if a % 60 else "#FBD9D6", "cloth")
    if outfit == "dress":                                                       # round neck, narrow belt, pearls
        ring(.007, .515, CLOTH, 1.02)
        body([(z, a, b) for z, a, b in base if .10 < z < .145], "#6B3F2A", "shiny", grow=.007); ball((0, front(.12) - .012, .122), (.017, .006, .017), "#F0C766", "metal")
        for a in np.linspace(-1.35, 1.35, 15):
            z = .487 - .045 * math.cos(a * 1.1); ball((.098 * math.sin(a), front(z) * .62 * math.cos(a) - .045 * math.cos(a) - .006, z), .0085, "#FFF8EC", "shiny")
    if outfit == "coat":                                                        # a long camel coat, open over a light knit, with a scarf
        camel = "#C39A6B"
        body([(z, a, b) for z, a, b in low + base if z < .505], camel, grow=.018, open_front=.36)
        for s in (-1, 1):
            sheet(lambda u, v, s=s: (s * (.046 + .060 * u * np.sin(v * 2.7) + .022 * v), -(deep * 1.04 + .030 - .055 * np.clip(v - .55, 0, 1)), .14 + .34 * v), 6, 18, "#B58A5B", "cloth", thick=.009)
            for z in (.0, .10):
                ball((s * .075, front(z) - .026, z), (.009, .005, .009), "#5B3A24", "shiny")
        for z, k in ((.510, 1.55), (.540, 1.44), (.570, 1.30)):
            over.append(ring(.030, z, CLOTH, k))
        sheet(lambda u, v: (.035 + (u - .5) * .075 + .02 * v, -(.112 + .062 * np.sin(np.clip(v * 1.5, 0, 1.57)) + .004 * np.sin(u * 18)), .49 - .27 * v), 14, 16, CLOTH, "cloth", thick=.012)
    if outfit == "sport":                                                       # a fitted top with light stripes and a zip
        for s in (-1, 1):
            sheet(lambda u, v, s=s: (s * np.interp(.0 + .40 * v, zz, rx) * np.cos(.20 + .16 * u) * 1.02, -np.interp(.40 * v, zz, ry) * np.sin(.20 + .16 * u) * 1.05 - .006, .40 * v), 5, 24, WHITE, "cloth", thick=.004)
        ring(.010, .520, WHITE, 1.0); tube([(0, front(.47) + .022, .505), (0, front(.40) - .003, .40)], .0045, WHITE, "shiny"); ball((0, front(.40) - .007, .392), (.006, .004, .010), "#C9D2DC", "metal")
    if outfit in ("king", "mandarin", "ancient"):                               # a court robe: crossed collar, wide belt, embroidered panel
        gold = "#F6D98A" if outfit == "king" else "#E5B54A"
        ring(.016, .518, "#FBFAF6", 1.03)
        if outfit != "ancient":
            for z in (.05, .075, .10):
                tube([(np.interp(z, zz, rx) * 1.02 * math.cos(a), np.interp(z, zz, ry) * 1.05 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .0155, "#8E1F2B" if outfit == "king" else "#3A1A22", "cloth", closed=True)
            for x in (-.06, 0, .06):
                box((x, front(.075) - .018, .075), (.036, .012, .042), gold, "metal", r=.006); ball((x, front(.075) - .026, .075), (.009, .005, .011), "#C0282B", "shiny")
        if outfit == "king":                                                    # a dragon curled in a circle, with clouds
            c = (0, .285); at = lambda x, z: (x, front(z) * math.sqrt(max(1 - (x / (w * 1.12)) ** 2, .1)) - .006, z)
            tube([at(.088 * math.cos(a), c[1] + .088 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .0062, "#C0282B", "cloth", closed=True)
            tube([at((.066 - .0065 * a) * math.cos(a + 2.2), c[1] + (.066 - .0065 * a) * math.sin(a + 2.2)) for a in np.linspace(0, 7.6, 50)], .0105, "#C0282B", "cloth", taper=(.3, 1, 1, .9))
            ball(at(.012, c[1]), (.016, .007, .015), "#C0282B", "cloth"); ball(at(.034, c[1] + .052), .009, "#FFF3C9", "shiny")
            for s in (-1, 1):
                for i in range(3):
                    ball(at(s * (.115 + .014 * i) * w / .2, .19 + .012 * (i == 1)), (.012, .005, .009), "#2E8C8A", "cloth")
        if outfit == "mandarin":                                                # a square badge with a crane and the sun
            at = lambda x, z: (x, front(z) * math.sqrt(max(1 - (x / (w * 1.15)) ** 2, .1)) - .005, z)
            sheet(lambda u, v: ((u - .5) * .168, -(np.interp(.205 + .168 * v, zz, ry)) * np.sqrt(1 - ((u - .5) * .168 / (w * 1.15)) ** 2) - .011, .205 + .168 * v), 16, 16, "#7E2230", "cloth", thick=.004)
            tube([at(x, z) for x, z in ((-.084, .205), (.084, .205), (.084, .373), (-.084, .373))], .0055, gold, "metal", closed=True, smooth=False)
            tube([at(-.035, .245), at(-.012, .275), at(.012, .31), at(.03, .335)], .009, WHITE, "cloth", taper=(.4, 1.3, .7, .5)); ball(at(.052, .345), .013, "#E98B3A", "shiny")
            for a in (20, 45, 70):
                q = math.radians(a); tube([at(-.01, .278), at(-.01 - .055 * math.cos(q), .278 + .055 * math.sin(q))], .0062, WHITE, "cloth", taper=(1, .3))
        if outfit == "ancient":
            for t in np.linspace(.05, 1, 5):
                x = -w * .78 * t; z = .490 - .13 * t ** 1.5; ball((x, front(z) * math.sqrt(max(1 - (x / (w * 1.05)) ** 2, .05)) - .004, z), (.0075, .006, .0075), gold, "metal")
    if outfit in ("aodai", "king", "mandarin", "ancient"):                      # the cloth closes around the neck
        over.append(body([(z, min(a, .088), b) for z, a, b in base if z > .40], colour, grow=.003))
    if outfit in ("king", "mandarin", "ancient"):
        over.append(ring(.014, .530, "#FBFAF6", 1.0))
    if outfit == "farmer":
        for z in np.linspace(-.05, .42, 6):
            ball((0, -deep * 1.02 - .014 - belly * (1.4 if z < .3 else .4), z), (.0075, .005, .0075), "#E7D2A8", "shiny")
    if outfit == "school":
        for s in (-1, 1):
            tube([(s * .012, .06, .525), (s * .062, .0, .517), (s * .04, -.085, .47), (0, -.112, .435)], .017, "#D8322F", "cloth", taper=(.7, 1, 1, .8))
            tube([(0, -.118, .435), (s * .022, -.135, .37), (s * .034, -.138, .31)], .016, "#D8322F", "cloth", taper=(.7, 1, 1.1))
        ball((0, -.122, .432), (.019, .014, .017), "#D8322F", "cloth")
    if outfit == "apron":
        bib = lambda u, v: (np.sin((u - .5) * 2.0) * (w * (1.02 - .42 * np.clip((v - .52) / .3, 0, 1)) + .012), -np.cos((u - .5) * 2.0) * (np.interp(-.10 + .52 * v, zz, ry) + .019) + .0, -.10 + .52 * v)
        sheet(bib, 26, 34, "#38506B", "cloth", thick=.008)
        for s in (-1, 1):
            tube([(s * w * .50, -deep * 1.0, .415), (s * .085, -.06, .505), (s * .05, .05, .53)], .009, "#38506B", "cloth")
        sheet(lambda u, v: ((u - .5) * .15, -(np.interp(.03 + .10 * v, zz, ry) + .036) + .10 * (u - .5) ** 2 * 2, .03 + .10 * v), 14, 8, "#2E435B", "cloth", thick=.008)
        ball((0, -deep * 1.04 - .026, .30), (.026, .006, .026), "#F2B84B", "shiny")
    return over


HANDS = ("relaxed", "open", "fist", "point", "hold", "thumb")


def hand(skin, name):
    """A right-side hand hanging down from the wrist at the origin, thumb towards the front (+x)."""
    S = "soft_skin"
    ball((0, 0, -.045), (.040, .026, .048), skin, S)
    ball((0, 0, -.008), (.029, .025, .03), skin, S)
    def finger(x, pts, r=.0135):
        tube([(x, 0, -.07)] + pts, r, skin, S, taper=(1.05, 1, .95, .82)); ball(pts[-1], r * .84, skin, S)
    xs = (-.027, -.009, .009, .026)
    if name == "relaxed":
        for i, x in enumerate(xs):
            finger(x, [(x * .95 + .004, -.012, -.1), (x * .8 + .01, -.024, -.126 - .004 * (i in (1, 2)))])
        finger(.03, [(.045, -.012, -.06), (.045, -.022, -.09)], .0145)
    elif name == "open":
        for i, x in enumerate(xs):
            finger(x, [(x * 1.35, -.004, -.108), (x * 1.65, -.008, -.138 - .008 * (i in (1, 2)))])
        tube([(.025, 0, -.035), (.055, -.006, -.05), (.073, -.012, -.074)], .0145, skin, S, taper=(1, 1, .85)); ball((.073, -.012, -.074), .012, skin, S)
    elif name in ("fist", "thumb", "point"):
        for i, x in enumerate(xs):
            if name == "point" and i == 3:
                finger(x, [(x + .001, -.004, -.11), (x + .002, -.004, -.152)])
                continue
            tube([(x, .004, -.07), (x, -.012, -.093), (x, -.032, -.082), (x, -.034, -.058)], .0145, skin, S); ball((x, -.034, -.058), .0145, skin, S)
        if name == "thumb":
            tube([(.026, -.008, -.04), (.052, -.014, -.036), (.074, -.014, -.034), (.1, -.012, -.034)], .0155, skin, S, taper=(1, 1, .95)); ball((.1, -.012, -.034), .0145, skin, S)
        else:
            tube([(.03, -.01, -.035), (.036, -.034, -.06), (.01, -.048, -.072)], .0145, skin, S); ball((.01, -.048, -.072), .0142, skin, S)
    elif name == "hold":                                                        # around something in front of the palm
        for i, x in enumerate(xs):
            tube([(x, .002, -.07), (x * .95, -.014, -.104), (x * .9, -.046, -.112), (x * .9, -.066, -.098)], .0135, skin, S); ball((x * .9, -.066, -.098), .0125, skin, S)
        tube([(.028, -.005, -.036), (.05, -.03, -.05), (.046, -.058, -.06)], .0145, skin, S); ball((.046, -.058, -.06), .0135, skin, S)


def shoe(colour, sole):
    """Seen from the side with the toe to the right; the ankle is at the origin."""
    ball((.045, 0, -.052), (.088, .046, .036), colour, "shiny"); ball((-.005, 0, -.035), (.05, .042, .045), colour, "shiny")
    box((.032, 0, -.083), (.175, .088, .022), sole, r=.01)


def desk():
    """A desk with an open laptop, seen from the front; the middle of the edge is at the origin."""
    box((0, 0, -.02), (.95, .5, .04), "#C98F5B", "shiny", r=.012)
    for s in (-1, 1):
        box((s * .43, -.1, -.38), (.045, .045, .7), "#7A5238", r=.008)
    box((0, .1, -.17), (.84, .02, .24), "#B27A48", r=.004)
    box((-.02, -.02, .008), (.34, .24, .016), "#AEB7C4", "metal", r=.006)
    box((.0, -.13, .115), (.34, .012, .22), "#AEB7C4", "metal", r=.008, rot=(12, 0, 0)); ball((0, -.142, .115), (.016, .004, .018), "#F4F6FA", "shiny")


def table():
    box((0, 0, -.02), (.8, .5, .04), "#D9A56C", "shiny", r=.014)
    box((0, 0, -.38), (.07, .07, .7), "#7A5238", r=.012); box((0, 0, -.725), (.42, .3, .03), "#7A5238", r=.012)


def stool():
    cyl((0, 0, -.03), .17, .055, "#E4574C", "shiny", bevel=.02)
    for s in (-1, 1):
        for d in (-1, 1):
            tube([(s * .1, d * .06, -.05), (s * .15, d * .1, -.44)], .015, "#D9CDBB", "shiny", smooth=False)


def counter():
    box((0, 0, -.025), (1.0, .5, .05), "#F0E2CC", "shiny", r=.014)
    box((0, .02, -.44), (.92, .44, .8), "#8A5638", r=.015)
    for x in np.linspace(-.36, .36, 5):
        box((x, -.205, -.44), (.15, .012, .66), "#9C6644", r=.006)


def bed():
    """A mattress for someone lying down, the pillow at the left."""
    box((0, 0, -.08), (1.75, .7, .16), "#F6F1E7", "cloth", r=.05); box((0, .02, -.24), (1.82, .74, .16), "#8A5638", r=.02)
    for s in (-1, 1):
        box((s * .82, -.2, -.38), (.07, .07, .16), "#6B4129", r=.01)
    ball((-.6, -.02, .045), (.22, .24, .075), "#FFFFFF", "cloth")


def quilt():
    def cover(x0, x1, colour, lift):                                             # hangs over the side, then rises over the sleeper
        def fn(u, v):
            a = np.clip(v / .35, 0, 1), np.clip((v - .35) / .65, 0, 1)
            high = .17 * (1 - .3 * u) + lift
            return x0 + (x1 - x0) * u, -.38 - lift - .010 * np.sin(u * (x1 - x0) * 22) * (1 - a[1]) + .72 * a[1], -.17 + (.17 + high * .55) * a[0] + high * .45 * np.sin(np.pi * np.minimum(a[1] * 1.1, 1)) + .006 * np.sin(u * 15 + v * 9)
        sheet(fn, 70, 50, colour, "cloth", thick=.02)
    cover(-.26, .86, "#6C8FD6", 0); cover(-.34, -.18, "#F4F7FF", .012)


FURNITURE = {f.__name__: f for f in (desk, table, stool, counter, bed, quilt)}


# ------------------------------------------------------------------ taking the pictures

def finishes():
    import kit
    kit.FINISH.update(soft_skin=dict(rough=.55, sheen=.12, soft=.12), hair=dict(rough=.42, coat=.25), cloth=dict(rough=.85, sheen=.25, fabric=.05), eye=dict(rough=.25, coat=.6), blush=dict(rough=.7))


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"]
    b.inputs[0].default_value, b.inputs[1].default_value = (*lin("#EEF2FF"), 1), .62
    light((-1.6, -3.2, 2.6), 120, "#FFF3E2", 1.8, aim=(0, 0, 0)); light((2.2, -2.2, .8), 26, "#DCE6FF", 2.0, aim=(0, 0, 0)); light((.8, 2.0, 2.2), 60, "#FFE9CC", 1.0, aim=(0, 0, .1))
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"
    r = sc.render
    r.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CYCLES", "CPU", SAMPLES, True, 4
    r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode = True, "PNG", "RGBA"
    sc.view_settings.view_transform = "Standard"
    return sc


def parts():
    return {o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT")}


def turn_all(objects, yaw):
    hub = bpy.data.objects.new("hub", None); bpy.context.scene.collection.objects.link(hub)
    for o in objects:
        o.parent = hub
    hub.rotation_euler[2] = math.radians(yaw)
    bpy.context.view_layer.update()


def shoot(f, wide, high, at, pitch=0.0):
    """Picture of `wide` by `high` metres around `at` (x, z). Returns its size in pixels."""
    from PIL import Image
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    cam.location = (at[0], -5 * math.cos(pitch), at[1] + 5 * math.sin(pitch)); cam.rotation_euler = (math.pi / 2 - pitch, 0, 0)
    cam.data.sensor_fit, cam.data.ortho_scale = "HORIZONTAL", wide
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(wide * PX), round(high * PX), 100
    r.filepath = str(f.with_suffix(".png"))
    bpy.ops.render.render(write_still=True)
    Image.open(r.filepath).save(f.with_suffix(".webp"), quality=90, method=6)
    Path(r.filepath).unlink()


def show(objects, visible, cut=()):
    """Only some parts are drawn; `cut` parts hide what is behind them without being drawn."""
    for o in objects:
        o.hide_render, o.is_holdout = o not in visible and o not in cut, o in cut


def heads(name, out):
    look = LOOKS[name]
    sc = fresh(); finishes()
    h = Head(look)
    sets = {"head": h.base}
    for e in EYES:
        sets[f"eyes_{e}"] = h.eyes(e)
    for m in MOUTHS:
        sets[f"mouth_{m}"] = h.mouth(m)
    sets["brow_far"], sets["brow_near"] = h.brow(1), h.brow(-1)
    if look.get("glasses"):
        sets["glasses"] = h.glasses()
    if not look.get("child"):
        sets["hat"] = h.hat()
        sets["hat_turban"], sets["hat_winged"] = h.turban(), h.winged()
        if not look.get("female"):
            sets["hat_crown"] = h.crown()
    if look.get("female"):
        sets["jewels"] = h.jewels()
    every = [o for q in sets.values() for o in q]
    turn_all(every, YAW)
    d = out / name; d.mkdir(parents=True, exist_ok=True)
    where = {}
    for s, key in ((1, "brow_far"), (-1, "brow_near")):
        p = bpy.data.objects["hub"].matrix_world @ Vector(h.on(s * .072, .087, .004))
        where[key] = [round(p.x, 4), round(p.z, 4)]
    for key, objects in sets.items():
        show(every, objects, () if key.startswith(("head", "hat", "glasses", "jewels")) else h.base)
        if EXTRA and not key.startswith(("hat_", "jewels")):
            continue
        shoot(d / key, *((1.06, 1.12, (0, .04)) if key.startswith("hat_") else (.86, .92, (0, -.06))))
    (d / "where.json").write_text(json.dumps(where))
    print("head", name, flush=True)


def bodies(name, out):
    look = LOOKS[name]
    for outfit in wardrobe(look):
        if EXTRA and outfit not in ("aodai", "coat", "sport", "mandarin", "ancient", "king", "dress"):
            continue
        fresh(); finishes()
        over = torso(look, outfit)
        every = parts()
        turn_all(every, YAW)
        shoot(out / name / f"torso_{outfit}", .72, .78, (0, .2))
        if over:
            show(every, over)
            shoot(out / name / f"over_{outfit}", .72, .78, (0, .2))
    for h in () if EXTRA else HANDS:
        fresh(); finishes()
        hand(look["skin"], h)
        shoot(out / name / f"hand_{h}", .3, .3, (0, -.06))
    print("body", name, flush=True)


def furniture(out):
    for name, fn in FURNITURE.items():
        fresh(); finishes(); fn()
        shoot(out / f"set_{name}", 2.0, 1.4, (0, -.35), pitch=math.radians(14))
    for name, c in (("dark", "#3B3F52"), ("brown", "#6B4129"), ("red", "#D9534A"), ("sandal", "#A97645")):
        fresh(); finishes(); shoe(c, "#F4F1EA" if name in ("red", "dark") else "#4A3222")
        shoot(out / f"shoe_{name}", .3, .2, (.03, -.04))
    print("furniture", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--only", nargs="+", default=[*LOOKS, "furniture"], choices=[*LOOKS, "furniture"])
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--part", nargs="+", default=["head", "body"], choices=["head", "body"])
    p.add_argument("--extra", action="store_true", help="only the special clothes, hats, and jewels")
    a = p.parse_args()
    global SAMPLES, EXTRA
    SAMPLES, EXTRA = a.samples, a.extra
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for name in a.only:
        if name == "furniture":
            furniture(out)
            continue
        if "head" in a.part:
            heads(name, out)
        if "body" in a.part:
            bodies(name, out)


if __name__ == "__main__":
    main()
