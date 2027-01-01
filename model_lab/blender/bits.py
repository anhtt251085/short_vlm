"""Things the episodes use: furniture, small creatures, cables. Each is made standing at the origin, its front towards -Y."""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from stage import ball, box, cyl, holder, lathe, plate, tube  # noqa: F401
from kit import gradient, text


class Cable:
    """A cord whose points change in every picture: cable.lay([...])."""

    def __init__(self, r, colour, n=40):
        self.n = n
        self.o = tube([(0, 0, i * .01) for i in range(n)], r, colour, "shiny", smooth=False)

    def lay(self, pts):
        from rig import spline
        p = np.asarray(spline([np.array(q, float) for q in pts], self.n))[: self.n]
        self.o.data.splines[0].points.foreach_set("co", np.c_[p, np.ones(len(p))].ravel())
        self.o.data.update_tag()


def on(actor, bone, at, rot=(0, 0, 0), thing=None, scale=1.0):
    """Where a point at rest (in the actor's own space) is now that the bone has moved. Moves `thing` there if given."""
    m = actor.arm.matrix_basis @ actor.b[bone].matrix @ actor.rest[bone].inverted() @ Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[0]), 4, "X") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y")
    if thing:
        thing.rotation_mode = "QUATERNION"
        thing.location, thing.rotation_quaternion, thing.scale = m.to_translation(), m.to_quaternion(), (scale,) * 3
    return m.to_translation()


def put(thing, at, rot=(0, 0, 0), scale=1.0):
    thing.rotation_mode = "XYZ"
    thing.location, thing.rotation_euler, thing.scale = at, [math.radians(a) for a in rot], (scale,) * 3


def away(*things):
    for o in things:
        o.location = (0, 0, -9)


# ------------------------------------------------------------------ home and office

def table(w=1.0, d=.56, h=.30, colour="#B97A48"):
    return holder("table", [box((0, 0, h - .022), (w, d, .045), colour, "woodx", r=.018), *[cyl((x * (w / 2 - .08), y * (d / 2 - .07), (h - .045) / 2), .028, h - .045, "#7A4B2A", "wood") for x in (-1, 1) for y in (-1, 1)]])


def laptop():
    """Open, switched off. The glass is the last part, so an episode can light it."""
    grey, dark = "#B9C2CE", "#2A303C"
    keys = [box((-.255 + c * .0465, -.155 + r * .050, .030), (.038, .040, .010), dark, "matt", r=.004) for r in range(5) for c in range(12)]
    lid = [box((0, .215, .235), (.66, .022, .43), grey, "metal", r=.014, rot=(-14, 0, 0)), box((0, .203, .235), (.615, .012, .385), "#0B0E14", "shiny", r=.008, rot=(-14, 0, 0))]
    return holder("laptop", [box((0, 0, .013), (.66, .42, .026), grey, "metal", r=.012), *keys, *lid])


def plug():
    """The plug of a power cord, its two pins pointing up."""
    return holder("plug", [box((0, 0, 0), (.075, .055, .090), "#F2F4F7", "shiny", r=.016), cyl((0, 0, -.060), .018, .050, "#F2F4F7", "shiny"), *[box((s * .018, 0, .066), (.009, .020, .050), "#D8B25A", "metal", r=.002) for s in (-1, 1)]])


def chestpiece():
    """The round end of a stethoscope, flat side towards -Y."""
    return holder("chestpiece", [cyl((0, -.012, 0), .052, .020, "#DDE6F0", "metal", rot=(90, 0, 0)), cyl((0, -.024, 0), .044, .006, "#F4FAFF", "shiny", rot=(90, 0, 0)), cyl((0, .010, 0), .026, .030, "#9AA7B8", "metal", rot=(90, 0, 0))])


# ------------------------------------------------------------------ the padlock that guards the code

def padlock():
    """A small brass lock with a face, arms and legs. Returns it and its moving parts: shackle, pupils, brows, arms, legs."""
    brass, dark, steel = "#FFB92E", "#C77F12", "#D5DCE6"
    e = holder("padlock", [box((0, 0, .175), (.235, .120, .195), brass, "shiny", r=.050), box((0, -.004, .092), (.215, .114, .022), dark, "shiny", r=.010), ball((0, -.064, .122), (.017, .008, .017), "#2A1B10"), box((0, -.062, .105), (.013, .010, .026), "#2A1B10", r=.003)])
    parts = {"pupils": [], "brows": [], "arms": [], "legs": []}
    for s in (-1, 1):
        ball((s * .052, -.056, .198), (.043, .020, .046), "#FFFFFF", "shiny").parent = e
        p = holder("pupil", [ball((0, 0, 0), (.021, .010, .025), "#1B1B22", "shiny"), ball((.007, -.009, .010), (.006, .003, .007), "#FFFFFF", "glow")])
        p.parent, p.location = e, (s * .050, -.071, .196)
        b = holder("brow", [box((0, 0, 0), (.064, .014, .015), "#6B3F0C", "matt", r=.005)])
        b.parent, b.location = e, (s * .054, -.070, .252)
        a = holder("arm", [tube([(0, 0, 0), (s * .045, -.01, -.030), (s * .070, -.03, -.005)], .013, dark, "shiny"), ball((s * .074, -.034, .004), .024, "#FFF6E0", "shiny")])
        a.parent, a.location = e, (s * .112, -.020, .165)
        g = holder("leg", [cyl((0, 0, -.030), .015, .062, dark, "shiny"), ball((0, -.018, -.064), (.030, .042, .020), "#D9442F", "shiny")])
        g.parent, g.location = e, (s * .055, 0, .084)
        for k, o in (("pupils", p), ("brows", b), ("arms", a), ("legs", g)):
            parts[k].append(o)
    bow = [(math.cos(q) * .070 + .070, 0, .075 + math.sin(q) * .070) for q in np.linspace(math.pi, 0, 16)]
    u = holder("shackle", [tube([(0, 0, -.03), (0, 0, .02), (0, 0, .06), *bow, (.140, 0, .05), (.140, 0, -.005)], .019, steel, "metal", smooth=False)])
    u.parent, u.location = e, (-.070, 0, .268)
    parts["shackle"] = u
    return e, parts


def lock_face(parts, look=(0, 0), brow=0.0, open_=0.0, arms=0.0, walk=0.0, t=0.0):
    """look: pupils across and up, -1 to 1. brow above 0 is angry, below 0 worried. open_ 1 is unlocked. arms 1 is up."""
    for o in parts["pupils"]:
        o.location.x = math.copysign(.050, o.location.x) + .014 * look[0]; o.location.z = .196 + .016 * look[1]
    for s, o in zip((-1, 1), parts["brows"]):
        o.rotation_euler = (0, math.radians(s * 22 * brow), 0); o.location.z = .254 - .010 * max(0, brow)
    for s, o in zip((-1, 1), parts["arms"]):
        o.rotation_euler = (0, math.radians(-s * (95 * arms + 8 * math.sin(t * 6 + s))), 0)
    for s, o in zip((-1, 1), parts["legs"]):
        o.rotation_euler = (math.radians(34 * math.sin(t * 17 + (s > 0) * math.pi) * walk), 0, 0)
    u = parts["shackle"]
    u.rotation_euler, u.location.z = (0, 0, math.radians(-75 * max(0, open_ - .5) * 2)), .268 + .050 * min(1, open_ * 2)


def code_card():
    """A sign-in code as a glowing card. The code itself is never shown."""
    return holder("card", [box((0, 0, 0), (.36, .022, .150), "#173B6B", "shiny", r=.030), box((0, -.010, 0), (.338, .008, .128), "#2F8BFF", "lit", r=.024), *[ball((-.108 + i * .072, -.018, -.004), (.021, .008, .021), "#FFFFFF", "glow") for i in range(4)]])


_ = bpy, lathe, plate, gradient, text


# ------------------------------------------------------------------ the news

def desk():
    """A news desk made from a cardboard box, with a globe on the front. Stands in front of Otto."""
    parts = [box((0, 0, .19), (1.16, .30, .38), "#27408B", "matt", r=.014), box((0, 0, .390), (1.24, .38, .028), "#F2F4F7", "shiny", r=.010), box((0, -.156, .065), (1.16, .006, .030), "#E0382F", "matt", r=.002),
             cyl((0, -.158, .215), .100, .012, "#F4F7FB", "matt", rot=(90, 0, 0)), cyl((0, -.166, .215), .086, .008, "#3D8BFD", "matt", rot=(90, 0, 0))]
    parts += [tube([(.086 * math.cos(a) * k, -.172, .215 + .086 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)], .0035, "#F4F7FB", closed=True) for k in (.45, 1)]
    parts += [tube([(-.084, -.172, .215), (.084, -.172, .215)], .0035, "#F4F7FB"), box((.47, -.157, .30), (.16, .008, .05), "#D8D2C0", "matt", r=0, rot=(0, 24, 0)), box((-.46, .02, .412), (.20, .14, .012), "#FFFFFF", r=.002, rot=(0, 0, 8)), box((-.44, .01, .420), (.20, .14, .006), "#F4F4F4", r=.002, rot=(0, 0, -6))]
    return holder("desk", parts)


def cheese_moon():
    """A round cheese on a stick that plays the moon. Returns it, the whole one, and the one with a bite."""
    gold, rind = "#FFD24A", "#F2A922"
    holes = [(-.10, .09, .034), (.07, .13, .024), (.11, -.02, .038), (-.05, -.10, .030), (.03, .02, .018), (-.15, -.02, .020), (.09, -.13, .020)]

    def side(bites):
        out = []
        for a in np.linspace(0, 2 * math.pi, 120, endpoint=False):
            p = np.array((math.cos(a), math.sin(a))) * .235
            for bx, bz, r in bites:
                d = p - (bx, bz); n = np.linalg.norm(d)
                if n < r:
                    p = np.array((bx, bz)) + d / max(n, 1e-6) * r
            out.append(tuple(p))
        return out
    faces = []
    for bites in ((), ((-.20, .15, .085), (-.255, .035, .080), (-.13, .245, .070)), ((-.20, .15, .085), (-.255, .035, .080), (-.13, .245, .070), (-.20, -.09, .100), (-.06, .17, .110), (-.11, .04, .110), (.05, .25, .09))):
        keep = [h for h in holes if all(math.hypot(h[0] - bx, h[1] - bz) > r + h[2] * .7 for bx, bz, r in bites)]
        faces.append([plate(side(bites), .075, gold, "shiny", r=.014)] + [cyl((x, -.046, z), r, .012, rind, "matt", rot=(90, 0, 0), bevel=.003) for x, z, r in keep])
    e = holder("moon", [q for f in faces for q in f] + [cyl((0, .01, -.43), .012, .46, "#B98A4E", "wood")])
    return e, faces


def helmet():
    """A kitchen bowl that plays a space helmet."""
    return holder("helmet", [lathe((0, 0, 0), [(.300, 0), (.315, .004), (.318, .020), (.296, .075), (.235, .150), (.140, .200), (.01, .215)], "#DCE3EC", "metal", n=60), tube([(.318 * math.cos(a), .318 * math.sin(a), .010) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], .012, "#F0752E", "shiny", closed=True),
                             tube([(0, 0, .21), (0, 0, .31)], .006, "#9AA7B8", "metal"), ball((0, 0, .32), .022, "#E0382F", "shiny")])


# ------------------------------------------------------------------ parcels and bills

class Ribbon:
    """A strip of paper that can roll out: lay(points along its middle, direction of its width). Printed lines run across it."""

    def __init__(self, width=.16, n=64):
        from kit import paint
        self.n, self.w = n, width
        me = bpy.data.meshes.new("ribbon")
        me.from_pydata([(0, 0, 0)] * (n * 6), [], [(i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6) for i in range(n - 1) for j in range(5)])
        for m in (paint("#FFFDF4", "matt"), paint("#8A93A6", "matt"), paint("#E0382F", "matt")):
            me.materials.append(m)
        for i in range(n - 1):
            for j in range(5):
                line = i % 3 == 1 and 0 < j < (3 if i % 2 else 4)
                me.polygons[i * 5 + j].material_index = (2 if i < 4 else 1) if line else 0
        self.o = bpy.data.objects.new("ribbon", me)
        bpy.context.scene.collection.objects.link(self.o)
        self.o.modifiers.new("thick", "SOLIDIFY").thickness = .004

    def lay(self, pts, across=(1, 0, 0)):
        from rig import resample
        p = np.asarray(resample(np.array(pts, float), self.n))[: self.n]
        x = np.array((-.5, -.36, -.12, .12, .36, .5)) * self.w
        v = p[:, None] + x[None, :, None] * np.array(across, float)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); self.o.data.update()


def crate(w=.34, colour="#D2A06A", label=True):
    """A cardboard box that can open: returns it and its two lids. It stands on its bottom."""
    d, h, k = w * .72, w * .80, w * .035
    e = holder("crate", [box((0, 0, k), (w, d, k * 2), colour, r=.004), *[box((0, s * (d / 2 - k), h / 2), (w, k * 2, h), colour, r=.006) for s in (-1, 1)], *[box((s * (w / 2 - k), 0, h / 2), (k * 2, d, h), colour, r=.006) for s in (-1, 1)],
                         box((0, -d / 2 - .001, h * .80), (w * .17, .004, h * .40), "#F0DDB6", r=.001)])
    if label:                                                              # nobody's name on it
        q = holder("label", [box((0, 0, 0), (w * .46, .004, h * .40), "#FFFFFF", r=.002), box((-w * .03, -.003, h * .09), (w * .32, .003, h * .035), "#8A93A6", r=.001), box((-w * .07, -.003, 0), (w * .24, .003, h * .035), "#C8CEDA", r=.001),
                             text("?", (w * .125, -.005, -h * .115), h * .30, "#E0382F", depth=.002)])
        q.parent, q.location = e, (-w * .16, -d / 2 - .003, h * .36)
    lids = []
    for s in (-1, 1):
        o = holder("lid", [box((-s * w * .25, 0, 0), (w * .5, d, k), colour, r=.004), box((-s * w * .46, 0, k * .6), (w * .08, d, k * .3), "#F0DDB6", r=.001)])
        o.parent, o.location = e, (s * w * .5, 0, h)
        lids.append(o)
    return e, lids


def lids(pair, k):
    """k 0 is shut, 1 wide open."""
    for s, o in zip((-1, 1), pair):
        o.rotation_euler = (0, math.radians(s * 205 * k), 0)


def duck():
    """A rubber duck that looks to the left."""
    y = "#FFD21F"
    return holder("duck", [ball((0, 0, .050), (.078, .060, .050), y, "shiny"), ball((-.030, 0, .125), .047, y, "shiny"), ball((.070, 0, .078), (.026, .034, .022), y, "shiny"), ball((-.078, 0, .120), (.024, .022, .010), "#F0752E", "shiny"),
                           *[ball((-.056, s * .032, .140), (.010, .008, .011), "#1B1B22", "shiny") for s in (-1, 1)], *[ball((.010, s * .055, .055), (.040, .012, .026), "#F4C10F", "shiny") for s in (-1, 1)]])


def basket():
    """What the real delivery app says: an empty list. A glowing card."""
    return holder("app", [box((0, 0, 0), (.40, .022, .25), "#1F7A78", "shiny", r=.030), box((0, -.010, 0), (.380, .008, .23), "#FFFFFF", "soft", r=.022), box((0, -.016, .082), (.33, .004, .034), "#1F9E8F", "lit", r=.006),
                          text("0 parcels", (0, -.018, -.040), .070, "#1B2A4A", depth=.002)])
