"""Season 1, episode 10, "The Invoice That Grew Legs": a very polite bill walks over Pip's desk and waits for its money. Pip really nearly pays.

How the trick comes out: a drop of sweat falls on the wing above the button, and then Pip simply calls the number Pip already had. The bill has
a secret on its back, so it never turns round until it has to run. Run it with show.py.
"""

import math

import bits
import bpy
import numpy as np
import rig
from kit import paint, text
from mathutils import Euler, Matrix, Vector
from stage import DEN, ball, box, cyl, hold, holder, key, lathe, plate, pop, tube
from wardrobe import front

PAUSES = {"a1": 1.85, "a2": .30, "b1": .42, "c1": .35, "d1": 1.55, "e1": .55, "f1": 1.75, "g1": 2.90, "h1": 2.00, "i1": 1.85}
DESK, TOP = (.10, -.50), .340                                              # its middle, and how high it is
BUTTON = Vector((.04, -.45, TOP))                                          # where the pay button stands
PIP = (-.19, .10)
STAND = (.325, -.47)                                                       # where the bill waits
CRATE = (.28, -.50)                                                        # its place at home, next to Otto
SIZE = 1.1                                                                 # the bill next to Pip
CUT, BEATS = {}, []


def script(S, E):
    M = lambda k, f: S(k) * (1 - f) + E(k) * f  # noqa: E731               a moment inside a line
    CUT.update(BOW=S("a1", -.95), OTTO=S("a1", -.20), NEW=S("a2", -.20), PAYING=S("b1", -.22), TODAY=S("c1", -.20), HOVER=M("c1", .46), DROP=E("c1", .34), SWEAT=S("d1", -.38), CALL=S("e1", -.24), NOTE=M("e1", .50), PEEL=E("e1", .42),
               HELLO=S("f1", -.62), SNEAK=E("f1", .14), NO=S("g1", -.22), CAUGHT=E("g1", .12), ALMOST=S("h1", -.24), HOME=S("i1", -1.48), PROUD=S("i1", -.12), TRICK=E("i1", .12))
    c = CUT
    c.update(WET=c["DROP"] + .34, LOOK=c["SNEAK"] + 1.15, AWAY=c["SNEAK"] + 1.95, TURN=c["CAUGHT"] + .62, JUMP=c["CAUGHT"] + 1.42, STICK=M("h1", .74), SIT=c["HOME"] + .80, PAYME=E("i1", .42))
    G, END = type("G", (), c), E("i1", 2.5)
    BEATS[:] = [(0, dict(feel="polite", yaw=-34, look=(-.9, .3), L="side", R="side", sweat=0)), (G.BOW, dict(yaw=-14, bow=52, lean=8, R="belly", L="back")), (G.BOW + .55, dict(bow=0, lean=0)),
                (G.NEW, dict(yaw=-6, L="up", R="up", look=(0, .1), feel="eager", tilt=-5)), (M("a2", .30), dict(tilt=6)), (M("a2", .62), dict(tilt=-6, look=(-.9, .4))),
                (G.HOVER, dict(feel="nervous", yaw=-32, tilt=-7, lean=12, L="rub", R="rub", look=(-.9, -.5), sweat=.8, tremble=.6)), (G.DROP, dict(tilt=-12)), (G.WET, dict(feel="shock", tilt=-4, lean=-8, L="wipe", R="side", look=(-.9, -.2))),
                (G.SWEAT, dict(feel="nervous", yaw=-24, tilt=7, lean=-16, L="wipe", R="bite", look=(-.9, .9), sweat=1, tremble=1)), (M("d1", .40), dict(look=(.9, .2), L="bite")), (M("d1", .72), dict(look=(-.9, .9), tilt=4)), (E("d1"), dict(look=(.2, .9), tilt=9)),
                (G.HELLO, dict(feel="worried", yaw=-26, tilt=0, lean=0, L="bite", R="bite", look=(-.9, .7), sweat=.7, tremble=.4)), (M("f1", .62), dict(feel="shock", lean=-10, L="up", R="up", tremble=1)), (E("f1", .02), dict(feel="worried", L="bite", R="bite", lean=0)),
                (G.SNEAK, dict(feel="sly", yaw=26, look=(-1, .6), L="creep", R="creep", lean=6, sweat=.6, tremble=0)), (G.LOOK, dict(feel="paper", yaw=0, L="stiff", R="stiff", lean=0, tilt=0, snap=True)), (G.AWAY, dict(feel="sly", yaw=26, look=(-1, .6), L="creep", R="creep", lean=6)),
                (G.CAUGHT, dict(feel="nervous", yaw=-10, look=(-.7, .7), L="wave", R="side", lean=0, tilt=5, sweat=1, tremble=.5)), (G.TURN, dict(yaw=180, L="wave", R="wave", feel="shock", tilt=0)),
                (G.HOME, dict(feel="joy", yaw=-40, look=(-.9, .7), L="up", R="up", sweat=0, tremble=0, tilt=0)), (G.SIT, dict(yaw=-12, L="side", R="side", tilt=-6)), (M("i1", .22), dict(tilt=-11, feel="purr")), (M("i1", .60), dict(tilt=-5)),
                (G.PAYME, dict(yaw=-22, R="up", L="up", feel="polite", look=(-1, .5), tilt=5)), (G.PAYME + .5, dict(tilt=-5)), (G.PAYME + 1.0, dict(tilt=5)), (G.PAYME + 1.5, dict(tilt=-3, look=(-.1, 0)))]
    return dict(
        end=END, wear="boss",
        shots=[
            (0, ("home", (.10, -3.10, .70), (.03, -2.88, .72), (.01, 0, .69), (-.02, 0, .70), 41, 3.0)),              # a bill goes for a walk
            (G.OTTO, ("den", (-.06, -2.85, .96), (-.08, -2.55, .96), (-.11, 0, .74), (-.11, 0, .76), 50, 2.2)),
            (G.NEW, ("home", (.10, -3.02, .60), (.09, -2.88, .62), (.01, 0, .76), (.01, 0, .78), 41, 2.8)),          # the new one, please
            (G.PAYING, ("home", (.98, -2.25, .96), (.90, -2.10, .94), (-.20, 0, .76), (-.17, 0, .74), 46, 2.8)),
            (G.TODAY, ("den", (.20, -2.05, .62), (.14, -1.80, .66), (.02, 0, .70), (.02, 0, .72), 46, 2.0)),
            (G.HOVER, ("home", (-.80, -1.62, .78), (-.72, -1.48, .76), (.15, -.45, .58), (.14, -.45, .57), 50, 3.4)),     # so close
            (G.SWEAT, ("home", (.06, -3.36, .78), (.05, -3.24, .78), (.04, 0, .72), (.045, 0, .72), 44, 2.8)),
            (G.CALL, ("home", (.58, -1.52, .98), (.60, -1.36, .98), (.72, .2, .93), (.72, .2, .94), 50, 2.4)),
            (G.NOTE, ("home", (-.06, -2.00, 1.02), (-.08, -1.80, 1.02), (-.13, 0, .88), (-.12, 0, .88), 50, 2.4)),          # it was there all the time
            (G.HELLO, ("home", (.00, -3.00, .82), (.00, -2.85, .82), (-.02, 0, .71), (-.02, 0, .72), 46, 2.8)),
            (G.SNEAK, ("home", (.03, -3.05, .52), (.10, -2.98, .54), (-.02, 0, .69), (.04, 0, .69), 42, 3.4)),
            (G.NO, ("home", (-.24, -2.25, .86), (-.22, -2.05, .88), (-.21, 0, .84), (-.20, 0, .85), 50, 2.2)),
            (G.CAUGHT, ("home", (.60, -2.10, 1.06), (.60, -1.92, 1.04), (.60, 0, .66), (.60, 0, .67), 50, 3.4)),          # what is on its back
            (G.ALMOST, ("home", (.00, -2.50, .84), (.00, -2.25, .84), (-.03, 0, .76), (-.03, 0, .76), 50, 2.6)),
            (G.HOME, ("den", (.13, -3.25, .92), (.13, -3.08, .92), (.11, 0, .64), (.11, 0, .65), 46, 3.4)),
            (G.PROUD, ("den", (-.44, -2.25, .84), (-.42, -2.05, .86), (-.17, 0, .76), (-.17, 0, .78), 46, 2.2)),         # a proud father
            (G.TRICK, ("den", (.11, -3.10, .94), (.11, -2.95, .96), (.09, 0, .68), (.09, 0, .70), 46, 3.4)),           # and what he trained it to do
        ],
        pip=[
            (0, dict(at=(*PIP, 0), R="ear", L="low", mood="sad", to=(-10, -12, -14), nod=9, tilt=-5)), (.9, dict(tilt=3, nod=12)), (G.NEW, dict(mood="sad", to=(0, -6, -12), nod=8, tilt=-7)), (S("a2", .8), dict(tilt=-2, nod=14)),
            (G.PAYING, dict(mood="sad", to=(6, 8, 0), nod=4, tilt=-6, at=(*PIP, 14))), (S("b1", .5), dict(tilt=6, nod=8, to=(6, 4, -14))), (E("b1"), dict(nod=11, tilt=3)), (G.TODAY, dict(at=(*PIP, 0))),
            (G.HOVER, dict(mood="sad", to=(10, 10, -14), nod=8, tilt=-4, at=(-.27, .13, 0))), (G.WET, dict(mood="shock", nod=2, hop=True)),
            (G.SWEAT, dict(mood="doubt", to=(28, 16, -10), nod=10, tilt=8, L="chest", lean=6, at=(-.21, .10, 10))), (S("d1", .5), dict(tilt=14, nod=14)), (E("d1", .05), dict(mood="unsure", tilt=6, nod=8)),
            (G.NOTE, dict(mood="unsure", to=(0, 0, 0), nod=2, tilt=-4, L="down", R="down", phone=0, lean=0, at=(*PIP, 0))), (M("e1", .78), dict(mood="shock", to=(5, 9, 24), nod=-5, tilt=3)), (G.PEEL - .06, dict(L="look")), (G.PEEL, dict(nod=3, to=(6, 6, 8))), (G.PEEL + .30, dict(mood="happy", to=(4, 4, -10), nod=6)),
            (G.HELLO, dict(mood="calm", to=(-4, -6, -8), nod=5, L="look", R="ear", phone=1, tilt=-6)), (S("f1", -.05), dict(mood="happy", to="us", nod=0, tilt=-4)), (M("f1", .5), dict(tilt=5, nod=4)), (E("f1"), dict(mood="unsure", tilt=-5)),
            (G.SNEAK, dict(mood="calm", to=(-14, -12, 6), nod=3, tilt=-6, L="chest")), (G.SNEAK + .6, dict(nod=8)), (G.LOOK - .12, dict(mood="doubt", to=(26, 16, -12), nod=4, tilt=5)), (G.AWAY, dict(mood="calm", to=(-14, -12, 6), tilt=-5, nod=2)), (G.AWAY + .5, dict(nod=7, mood="unsure")),
            (G.NO, dict(mood="shock", to="us", nod=-5, tilt=0, L="look", hop=True)), (M("g1", .40), dict(mood="shock", nod=3, tilt=-5)), (E("g1", -.15), dict(mood="doubt", to=(30, 20, -8), nod=5, tilt=4)),
            (G.ALMOST, dict(mood="brave", to="us", nod=3, tilt=-4, L="look", R="hip", phone=0)), (M("h1", .55), dict(tilt=5, nod=7)), (G.STICK - .25, dict(to=(12, 10, -14), nod=10)), (G.STICK + .25, dict(mood="happy", to="us", nod=0, tilt=-4, L="hip")),
        ],
        otto=[
            (0, dict(mood="bossy", to="us", front="chin", side="phone")), (G.OTTO, dict(mood="bossy", front="chin", tilt=-5, nod=2)), (S("a1", .35), dict(front="up", nod=-4, tilt=4)), (S("a1", 1.1), dict(mood="sweet", front="give", tilt=-6, nod=4)),
            (G.TODAY, dict(mood="greedy", front="up", back=1, nod=-5, tilt=6, hop=True)), (M("c1", .30), dict(mood="bossy", front="chin", back=0, nod=5, tilt=-4)),
            (G.HOME, dict(mood="sweet", at=(-.25, 0, 6), phone=0, side="hug", front="give", to=(26, 20, -8), tilt=6, nod=0)), (G.SIT + .1, dict(mood="plead", tilt=4, nod=5)), (S("i1", .7), dict(mood="plead", to=(8, 0, 2), tilt=-5, nod=2)), (E("i1", -.2), dict(mood="sweet", to=(24, 20, -8), tilt=8, nod=5)),
            (G.PAYME + .45, dict(mood="shock", nod=-5, tilt=-2, front="chin", hop=True)), (G.PAYME + 1.15, dict(mood="sulk", to=(0, 0, 2), nod=5, tilt=3)),
        ],
        miso=[
            (0, dict(mood="bored", to="pip", at=(2.60, .90, 0, -6))), (G.CALL, dict(mood="dry", to=(-26, -12, -2), tilt=-5, at=(.72, .42, .285, -6))), (S("e1", .1), dict(to="us", tilt=5, nod=3, mood="calm")), (M("e1", .40), dict(to=(-24, -12, 6), mood="dry")),
            (G.HELLO, dict(at=(2.60, .90, 0, -6))), (G.CAUGHT, dict(mood="dry", to=(-10, -8, -12), nod=8, tilt=-4, at=(.78, .46, .285, -10))), (G.TURN + .25, dict(mood="wide", nod=10, tilt=4)), (G.ALMOST, dict(at=(2.60, .90, 0, -6))),
        ],
        tips=[(G.SWEAT + .08, E("d1", .28), "Clue: the bank details changed"), (E("i1", .45), END, "New bank details? Call the old number")],
        cues=[(0, "tap"), (.72, "tap"), (G.BOW, "pop"), (G.OTTO, "cut"), (G.NEW, "pop"), (G.PAYING, "cut"), (G.TODAY, "cut"), (G.WET, "pop"), (G.WET + .1, "shock"), (G.SWEAT + .05, "whine"), (G.CALL, "cut"), (G.NOTE, "tick"), (E("e1", .10), "beep"), (G.PEEL, "pop"), (S("f1", -.95), "ring"),
              (G.SNEAK + .15, "tap"), (G.LOOK, "pop"), (G.AWAY + .1, "tap"), (S("g1", .02), "shock"), (G.TURN, "boing"), (G.JUMP, "pop"), (G.STICK, "lock"), (G.HOME + .05, "tap"), (G.SIT - .28, "boing"), (G.PROUD, "cut"), (S("i1", .1), "purr"), (G.PAYME, "pop"), (G.PAYME + .45, "shock"), (E("i1", 1.6), "big")],
        moods=[(0, 2), (G.OTTO, 0), (G.PAYING, 1), (G.TODAY, 0), (G.CALL, 1), (G.SNEAK, 0), (G.NO, 1), (G.ALMOST, 2), (G.HOME, 1)],
        silent=[(E("c1", .05), S("d1", -.05)), (E("f1"), S("g1", .02))],
    )


# ------------------------------------------------------------------ the bill

CREAM, INK, RED, SKY = "#FFF0BE", "#232A3E", "#E0382F", "#3FAEFF"
HAND = dict(side=(.205, -.02, .16), up=(.155, -.03, .60), belly=(.03, -.110, .19), rub=(.032, -.110, .225), bite=(.088, -.075, .250), wave=(.255, -.05, .46), wipe=(.085, -.085, .46), creep=(.155, -.13, .33), stiff=(.150, .0, .15), back=(.10, .09, .22))
FEEL = {k: dict(zip(("brow", "smile", "teeth", "open", "wide", "shut"), v)) for k, v in dict(
    polite=(-.25, 1, 0, 0, 1, 0), eager=(-.5, .6, 0, .8, 1.06, 0), sly=(.7, 1, 0, 0, .92, 0), nervous=(-1, 0, 1, 0, 1.08, 0), worried=(-1, -.8, 0, 0, 1, 0), shock=(-.8, 0, 0, 1, 1.2, 0), paper=(0, 0, 0, 0, 1, 1), joy=(-.5, .5, 0, 1, 1.05, 0), purr=(-.4, 1, 0, 0, 1, 1)).items()}
REST = dict(FEEL["polite"], yaw=0, tilt=0, lean=0, bow=0, look=(0, 0), L=HAND["side"], R=HAND["side"], sweat=0, tremble=0)


def feel(name, t):
    """One thing about the bill at time t: every beat moves it there, a little too far and back, as in show.py. At a cut it is there at once."""
    v = np.asarray(REST[name], float)
    for t0, b in BEATS:
        if t < t0 - 1e-6:
            break
        b = {**FEEL.get(b.get("feel"), {}), **b}
        if name in b:
            w, dt = 8.5 if name != "yaw" else 7.0, t - t0
            k = 1.0 if b.get("snap") or any(abs(t0 - c) < .02 for c in (0, *(CUT[n] for n in SHOTS))) else 1 - math.exp(-w * dt) * (math.cos(w * dt) + math.sin(w * dt))
            v = v * (1 - k) + np.asarray(HAND[b[name]] if name in "LR" else b[name], float) * k
    return v if v.ndim else float(v)


SHOTS = ("OTTO", "NEW", "PAYING", "TODAY", "HOVER", "SWEAT", "CALL", "NOTE", "HELLO", "SNEAK", "NO", "CAUGHT", "ALMOST", "HOME", "PROUD", "TRICK")


class Bill:
    """A sheet of paper that can bow, with a face, purple arms like somebody we know, and brown shoes. Its secret is on the back."""
    W, H, HIP, N = .290, .350, .100, 30
    neat = False

    def __init__(self):
        n, m = 13, self.N + 1
        me = bpy.data.meshes.new("bill")
        me.from_pydata([(0, 0, 0)] * (n * m), [], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)])
        for c in (CREAM, RED, "#A9A083", "#F2DFA4", "#F2DFA4", "#F2DFA4"):
            me.materials.append(paint(c, "ember"))
        for i in range(m - 1):
            for j in range(n - 1):
                me.polygons[i * (n - 1) + j].material_index = 1 if i >= 23 else 2 if (i == 2 and 1 <= j < 8) or (i == 4 and 1 <= j < 5) or (i == 2 and j == 10) else 0
        self.paper, self.n = bpy.data.objects.new("bill", me), n
        bpy.context.scene.collection.objects.link(self.paper)
        s = self.paper.modifiers.new("thick", "SOLIDIFY"); s.thickness, s.offset, s.material_offset = .009, -1, 3
        self.e = holder("bill", [self.paper])
        self.title = self.part([text("BILL", (0, 0, 0), .090, "#FFFFFF", "soft", depth=.002)])
        self.eyes = [self.part([ball((0, 0, 0), (.051, .006, .056), INK), ball((0, -.004, 0), (.045, .014, .050), "#FFFFFF", "shiny")]) for _ in (0, 1)]
        self.pupils = [self.part([ball((0, 0, 0), (.022, .008, .027), "#15151C", "shiny"), ball((.007, -.007, .011), (.007, .003, .008), "#FFFFFF", "glow")]) for _ in (0, 1)]
        self.brows = [self.part([box((0, 0, 0), (.066, .014, .015), INK, "matt", r=.005)]) for _ in (0, 1)]
        self.line = bits.Cable(.0062, "#6B1F1A", 16)
        self.smile = self.part([self.line.o])
        self.teeth = self.part([box((0, 0, 0), (.130, .008, .058), "#6B1F1A", r=.018), box((0, -.005, 0), (.116, .008, .044), "#FFFFFF", "shiny", r=.014), box((0, -.010, 0), (.112, .002, .004), "#8C7B78", r=0), *[box((x, -.010, 0), (.004, .002, .040), "#8C7B78", r=0) for x in (-.033, 0, .033)]])
        self.oh = self.part([ball((0, 0, 0), (.034, .008, .034), "#4A1210"), ball((0, -.004, -.016), (.021, .006, .013), "#F0646A")])
        bow = lambda s: [plate([(0, 0), (s * .058, .031), (s * .058, -.031)], .010, RED, "fabric", r=.003), plate([(s * .030, .0165), (s * .042, .023), (s * .042, -.023), (s * .030, -.0165)], .013, "#F5B52E", "fabric", r=.003)]  # noqa: E731
        self.tie = self.part([*bow(-1), *bow(1), ball((0, -.006, 0), (.014, .011, .015), "#F5B52E", "fabric")])         # the same cloth as Otto's tie
        purple, legs = "#7A3FC4", [(-.066, -.085), (-.040, -.100), (-.014, -.105), (.014, -.105), (.040, -.100), (.066, -.085)]
        self.stamp = self.part([ball((0, 0, .030), (.082, .008, .090), purple), *[tube([(x * .55, 0, -.030), (x * .9, 0, -.068), (x * 1.25, 0, z), (x * 1.25 + math.copysign(.016, x), 0, z + .014)], .0125, purple) for x, z in legs],
                                *[q for s in (-1, 1) for q in (ball((s * .034, .007, .028), (.022, .005, .025), "#FFD65C"), ball((s * .034, .011, .026), (.008, .004, .016), "#15151C"))], tube([(-.032, .010, -.020), (0, .011, -.032), (.032, .010, -.020)], .0045, "#15151C")])
        self.limbs = [bits.Cable(.0125, "#7A4FD0", 14) for _ in range(2)] + [bits.Cable(.0095, INK, 14) for _ in range(2)]                                                  # two arms, two legs
        self.gloves = [self.part([ball((0, 0, 0), (.029, .024, .027), "#7A4FD0", "shiny"), ball((s * -.020, -.008, .016), (.011, .011, .015), "#9A78E0", "shiny")]) for s in (-1, 1)]
        self.shoes = [self.part([ball((0, -.018, .018), (.033, .050, .022), "#8A4B2A", "shiny"), box((0, -.018, .005), (.058, .092, .009), "#F4F4F4", r=.004), ball((0, .004, .034), (.022, .026, .016), "#E9D9B8")]) for _ in (0, 1)]
        for c in self.limbs:
            c.o.parent = self.e
        self.drops = [lathe((0, 0, 0), [(.001, .046), (.008, .028), (.017, .008), (.019, -.004), (.014, -.017), (.001, -.023)], SKY, "soft", n=16) for _ in range(9)]
        self.puddle = ball((0, 0, 0), (.15, .10, .006), SKY, "shiny")

    def part(self, objects):
        h = holder("part", objects); h.parent = self.e; h.rotation_mode = "XYZ"
        return h

    def at(self, u, v, out=0.0):
        """A point of the paper: u across (-1 to 1), v from the bottom (0) to the top (1)."""
        a, y, z = (np.interp(v, self.v, q) for q in (self.a, self.y, self.z))
        return Vector((u * self.W / 2, y - .020 * u * u - math.cos(a) * out, z - math.sin(a) * out)), a

    def stick(self, h, u, v, out=.006, size=(1, 1, 1), turn=0.0):
        p, a = self.at(u, v, out)
        h.location, h.rotation_euler, h.scale = p, (a, math.radians(turn), 0), size

    def held(self):
        """Where a card is that it holds with both gloves."""
        return self.world @ ((self.gloves[0].location + self.gloves[1].location) / 2 + Vector((0, -.022, .012)))

    def hide(self):
        bits.away(self.e, self.puddle, *self.drops)

    def act(self, t, at, size=1.0, speed=0.0, says=0.0, wet=0.0, tap=0.0):
        """Everything for this picture: at is where it stands, speed how fast it walks, says its mouth, wet the puddle."""
        f = {k: feel(k, t) for k in REST}
        ph, walk = t * 17, min(1.0, speed / .16)
        shiver = f["tremble"] * math.sin(t * 44)
        # the sheet: it was folded in three, and it bends at the waist
        self.v = v = np.linspace(0, 1, self.N + 1)
        s = np.clip((v - .12) / .5, 0, 1)
        self.a = a = np.radians(f["lean"] + 2 * math.sin(t * 2.1)) + math.radians(f["bow"]) * s * s * (3 - 2 * s) + .09 * np.sign(np.sin(v * 3 * math.pi + .01)) + (.05 * walk + .02) * np.sin(v * 5 - t * 11)
        hip = self.HIP + .012 * abs(math.sin(ph)) * walk
        self.y, self.z = -np.r_[0, np.cumsum(np.sin(a[:-1]))] * self.H / self.N, hip + np.r_[0, np.cumsum(np.cos(a[:-1]))] * self.H / self.N
        u = np.linspace(-1, 1, self.n)
        co = np.stack([np.tile(u * self.W / 2, (self.N + 1, 1)), self.y[:, None] - .020 * u[None] ** 2, np.repeat(self.z[:, None], self.n, 1)], -1)
        self.paper.data.vertices.foreach_set("co", co.astype(np.float32).ravel()); self.paper.data.update()
        bits.put(self.e, Vector(at) + Vector((shiver * .004, 0, 0)), (0, f["tilt"] + 5 * math.sin(ph) * walk + 1.5 * math.sin(t * 1.7), f["yaw"]), size)
        self.stick(self.title, 0, .882, .004)
        self.stick(self.stamp, 0, .52, -.014); self.stick(self.tie, 0, .215, .008)
        # the face
        shut, wide = f["shut"], f["wide"]
        if any(abs(t - q) < .09 for q in np.arange(1.3, 60, 2.7)) and f["wide"] < 1.15:
            shut = 1.0
        talk = max(f["open"] * (.75 + .25 * math.sin(t * 9)), says)
        for s, e, p, b in zip((-1, 1), self.eyes, self.pupils, self.brows):
            self.stick(e, s * .385, .615, .007, (wide, 1, wide * max(.10, 1 - .92 * shut)))
            self.stick(p, s * .365 + .135 * f["look"][0], .612 + .052 * f["look"][1], .021, (.001,) * 3 if shut > .6 else (1, 1, 1))
            self.stick(b, s * .385, .775 + .014 * (wide - 1) * 5 - .02 * max(0, f["brow"]), .014, turn=-s * 22 * f["brow"])
        q = np.linspace(-1, 1, 9)
        self.line.lay([(x * .052, 0, .020 * f["smile"] * (x * x - .5) + .004 * f["tremble"] * math.sin(x * 9 + t * 30)) for x in q])
        flat = max(0.0, 1 - f["teeth"] - min(1, talk * 2.5))
        self.stick(self.smile, 0, .385, .007, (max(flat, .001),) * 3)
        self.stick(self.teeth, 0, .385, .005, (max(.001, f["teeth"] * (1 + .03 * shiver)),) * 3); self.stick(self.oh, 0, .385, .006, (max(.001, min(1, talk * 2.5)) * (.8 + .2 * talk), 1, max(.001, talk)))
        # arms and legs
        for s, side, c, g in zip((-1, 1), "RL", self.limbs, self.gloves):
            h = Vector((s * f[side][0], f[side][1], f[side][2] + hip - self.HIP)) + Vector((.010 * math.sin(t * 7 + s), 0, .010 * math.sin(t * 5 + 2 * s)))
            if np.allclose(f[side], HAND["wave"], atol=.03):
                h.x += .035 * math.sin(t * 15)
            sh, _ = self.at(s * .98, .40, -.004)
            mid = (sh + h) / 2 + Vector((s * .045, .0, -.040 if h.z < .40 else .0))
            c.lay([tuple(sh), tuple(mid), tuple(h)])
            g.location, g.rotation_euler = h, (0, math.radians(s * (-20 + 260 * max(0, h.z - .2))), 0)
        for s, c, g in zip((-1, 1), self.limbs[2:], self.shoes):
            w = ph + (s > 0) * math.pi
            foot = Vector((s * .062, -.050 * math.cos(w) * walk, .050 * max(0, math.sin(w)) * walk))
            nose = 40 * tap * (s > 0) * max(0, math.sin(t * 13))
            hipp, _ = self.at(s * .42, .01, -.004)
            c.lay([tuple(hipp), tuple((hipp + foot) / 2 + Vector((s * .012, -.018, .02))), (foot.x, foot.y, foot.z + .03)])
            g.location, g.rotation_euler = foot, (math.radians(-nose - 20 * math.sin(w) * walk), 0, math.radians(s * 14))
        # sweat: four drops run down the paper, five fly
        m = self.world = Matrix.LocRotScale(self.e.location, Euler(self.e.rotation_euler), Vector((size,) * 3))
        for i, d in enumerate(self.drops):
            bits.away(d)
            if i < 4:
                k = (t * (.42 + .05 * i) + i * .31) % 1
                p, _ = self.at((-.86, .84, .70, -.68)[i], .98 - .62 * k * k, .012)
                big = min(1, 2.2 * f["sweat"] - .3 * i) * min(1, k * 6, (1 - k) * 6) * 1.05
            else:
                n, k = divmod(t * 1.5 + i * .2, 1)
                s = 1 if self.neat else (-1, 1)[int(n + i) % 2]
                p, _ = self.at(s * .9, .96, 0)
                p = p + Vector((s * (.03 + (.14 if s > 0 else .03) * k), -.03, .22 * k - .46 * k * k))
                big = (f["sweat"] > .9) * min(1, k * 8, (1 - k) * 5) * .9
            if big > .05:
                bits.put(d, m @ p, (0, 0, 0), big * size)
        bits.put(self.puddle, (at[0], at[1] - .01, at[2] + .003), (0, 0, 0), max(wet, .01)) if wet > .02 else bits.away(self.puddle)


def sign(word):
    """The card the bill holds up: a little bank, and one word."""
    white = "#FFFFFF"
    return holder("sign", [box((0, 0, 0), (.33, .014, .135), "#1F9E5A", "lit", r=.018), text(word, (.060, -.009, 0), .082, white, "soft", depth=.002), plate([(-.046, 0), (0, .030), (.046, 0)], .006, white, "soft", (-.108, -.009, .016), r=.001),
                          *[box((-.108 + x, -.010, -.008), (.011, .006, .036), white, "soft", r=.001) for x in (-.030, 0, .030)], box((-.108, -.010, -.036), (.092, .006, .012), white, "soft", r=.001)])


def pay_button():
    """A big green button that says what it does."""
    top = lathe((0, 0, .100), [(.088, -.01), (.088, .022), (.078, .042), (.048, .056), (.001, .061)], "#2FCF6B", "lit")
    return holder("pay", [box((0, 0, .045), (.250, .190, .090), "#F4F7FB", "shiny", r=.018), lathe((0, 0, .088), [(.102, 0), (.102, .008), (.092, .012), (.01, .012)], INK, "shiny"), text("PAY", (0, -.097, .045), .078, "#14804A", depth=.003), top])


def old_number():
    """A sticky note with a telephone on it. It has been on Pip's head since this morning."""
    return holder("note", [box((0, 0, 0), (.118, .004, .118), "#FF7FB0", "soft", r=.001), tube([(-.036, -.006, .004), (-.032, -.006, .026), (0, -.006, .036), (.032, -.006, .026), (.036, -.006, .004)], .0085, INK), *[ball((s * .036, -.006, .004), (.015, .007, .012), INK) for s in (-1, 1)],
                           *[ball((-.036 + i * .018, -.004, -.032), (.0062, .003, .0062), INK) for i in range(5)]])


def things():
    def home():
        desk = bits.table(1.50, .50, TOP, "#C98A50"); bits.put(desk, (*DESK, 0))
        lap = bits.laptop(); bits.put(lap, (-.43, -.47, TOP), (0, 0, 152), .58)
        r, pile = np.random.default_rng(4), []
        for i in range(11):                                                # Pip's morning
            pile.append(box((-.52 + r.uniform(-.014, .014), -.64 + r.uniform(-.01, .01), TOP + .006 + i * .012), (.21, .15, .010), ("#FFFFFF", "#F1F4F9", "#FFE9B8")[i % 3], r=.002, rot=(0, 0, r.uniform(-9, 9))))
        for x, y, a in ((.70, -.38, 14), (-.20, -.66, -12)):
            pile.append(box((x, y, TOP + .003), (.17, .12, .004), "#FFFFFF", r=.001, rot=(0, 0, a)))
        pay = pay_button(); bits.put(pay, BUTTON)
        return dict(desk=desk, lap=lap, pay=pay, bill=Bill(), sign=sign("NEW"), note=old_number(), drop=lathe((0, 0, 0), [(.001, .046), (.008, .028), (.017, .008), (.019, -.004), (.014, -.017), (.001, -.023)], SKY, "soft", n=16), splash=[ball((0, 0, 0), .009, SKY, "soft") for _ in range(6)])

    def den():
        e, _ = bits.crate(.50, label=False); bits.put(e, (DEN + CRATE[0], CRATE[1], .012), (0, 0, -5))
        bowl = holder("bowl", [text("BILL", (0, -.094, .038), .054, "#FFFFFF", "soft", depth=.004), lathe((0, 0, 0), [(.085, 0), (.100, .010), (.082, .070), (.072, .070), (.060, .030), (.01, .030)], RED, "shiny"), *[cyl((.030 * math.cos(i * 2.4), .030 * math.sin(i * 2.4), .060 + .006 * i), .030, .010, "#FFB81C", "shiny", rot=(24 * math.cos(i), 24 * math.sin(i), 0), bevel=.003) for i in range(6)]])
        return dict(crate=e, bowl=bowl, bill2=Bill(), ask=sign("PAY"), tears=[lathe((0, 0, 0), [(.001, .046), (.008, .028), (.017, .008), (.019, -.004), (.014, -.017), (.001, -.023)], SKY, "soft", n=16) for _ in (0, 1)])
    return {"home": home, "den": den}


# ------------------------------------------------------------------ what moves

def arc(t, a, n, p, q, high):
    """A jump from p to q that takes n seconds from a."""
    k = min(1.0, max(0.0, (t - a) / n))
    return Vector(p).lerp(Vector(q), k) + Vector((0, 0, high * 4 * k * (1 - k)))


def wing(show, k, tip, out=.06, up=.045):
    """Bring Pip's left wing to a point in the room. k 0 leaves it where the beats have it."""
    x = show.x["pip"]
    tip = np.array(x.arm.matrix_basis.inverted() @ Vector(tip))
    base = show.a["pip"].get("L", show.t)
    a = np.array((.262, -.015, .625))
    path = base * (1 - k) + np.array([a, a * .5 + tip * .5 + (out, 0, up), tip]) * k
    x.tip["L"] = x.reach("wing.L", path, under=np.array((-1, .2, 0)) * (1 - k) + np.array((-.3, .1, -1)) * k)


def act(t, c, show):
    G, th, show.t = type("G", (), CUT), show.th, t
    if show.place == "den":
        return at_ottos(t, G, th, show)
    x, b = show.x["pip"], th["bill"]
    says = show.sp.mouth("otto", t)[0]
    # where the bill stands: it walks in, sneaks away in two runs, and jumps off the table
    edge = (.60, -.50, TOP)
    road = [(0, (.53, -.50, TOP)), (G.BOW, (*STAND, TOP)), (G.SWEAT - .02, (*STAND, TOP)), (G.SWEAT - .01, (.385, -.47, TOP)), (G.CALL, (.385, -.47, TOP)), (G.CALL + .01, (*STAND, TOP)), (G.SNEAK, (*STAND, TOP)), (G.LOOK, (.375, -.49, TOP)), (G.AWAY, (.375, -.49, TOP)), (G.NO, (.445, -.50, TOP)), (G.NO + .01, edge)]
    at = lambda q: Vector(key(road, q)) if q < G.CAUGHT else arc(q, G.JUMP, .42, edge, (1.15, -.35, -.10), .16)  # noqa: E731
    speed = (at(t + .04) - at(t - .04)).length / .08 if t < G.JUMP else .5
    b.neat = G.SWEAT <= t < G.CALL                                         # its drops fly away from Pip, so nobody takes them for Pip's
    if G.LOOK <= t < G.AWAY or abs(t - G.SWEAT) < .06:
        speed = 0
    if t > G.ALMOST or G.CALL <= t < G.HELLO or G.PAYING <= t < G.TODAY:                              # out of the way when others have the word
        b.hide()
    else:
        b.act(t, at(t), SIZE, speed, says if t < G.SWEAT else 0, wet=key([(G.HOVER, 0), (G.SWEAT, .45), (G.CALL, 1), (G.HELLO, 1), (G.SNEAK, .9), (G.NO, .01)], t)[()] if G.HOVER < t < G.NO else 0)
    # the card with the news
    if G.NEW <= t < G.PAYING:
        bits.put(th["sign"], b.held(), (0, 5 * math.sin(t * 5), -6), pop(t, G.NEW - .12, .3))
    else:
        bits.away(th["sign"])
    # Pip is tired until something wet falls on a wing
    tired = float(key([(0, 1), (G.WET, 1), (G.WET + .08, 0)], t))
    x.face(lids=x.arm["lids"] * (1 - tired) - 15 * tired, worry=x.arm["worry"] * (1 - tired) + 5 * tired)
    # the telephone is held close, so it stays in the picture
    near = show.a["pip"].share("R", "ear", t)
    if near > .01:
        a = np.array((-.262, -.015, .625))
        x.tip["R"] = x.reach("wing.R", show.a["pip"].get("R", t) * (1 - near) + np.array([a, (-.375, -.12, .655), (-.345, -.20, .815)]) * near, under=(1, 0, 0))
        hold(th["pip_phone"], x, x.tip["R"][-1] + np.array((.012, -.055, .045)), (0, 12, 158))
    # the wing and the button
    dome = BUTTON + Vector((0, 0, .170))
    lift = key([(G.PAYING + .5, .19), (G.PAYING + 1.7, .06), (G.TODAY, .07), (G.HOVER, .11), (G.DROP, .018), (G.WET, .012), (G.WET + .12, .11), (G.WET + .5, .10)], t)[()]
    near = float(key([(G.PAYING + .25, 0), (G.PAYING + .9, 1), (G.SWEAT - .01, 1), (G.SWEAT, 0)], t)) if t < G.SWEAT else 0
    stuck = pop(t, G.STICK - .35, .35) * (1 - pop(t, G.STICK + .25, .35))
    grab = float(key([(G.PEEL - .55, 0), (G.PEEL - .04, 1), (G.PEEL + .06, 1), (G.PEEL + .50, 0)], t))
    head = bits.on(x, "head", (.075, -.262, 1.075), (-24, -9, 8), th["note"])
    if near > 0:
        wing(show, near, dome + Vector((.02, .03, lift)), .06, .045 if t >= G.HOVER else .06)
    elif grab > .01:
        wing(show, grab, head + Vector((.05, -.03, -.02)), .12)
    elif stuck > .01:
        wing(show, stuck, dome + Vector((.03, .02, .06)))
    # the note: on the head, in the wing, on the button
    hand = x.arm.matrix_basis @ Vector(x.tip["L"][-1]) + Vector((-.01, -.030, .050))
    if t >= G.STICK:
        bits.put(th["note"], dome + Vector((0, -.055, .035)), (-16, 5, -3), 1.25)
    elif t >= G.PEEL:
        bits.put(th["note"], hand, (-8, 8 + 4 * math.sin(t * 3), -10), 1.15)
    # the drop that saves the money
    w = x.arm.matrix_basis @ Vector(x.tip["L"][-1]) + Vector((0, -.02, .02))
    k = (t - G.DROP) / (G.WET - G.DROP)
    if 0 <= k < 1:
        p = b.world @ b.at(-.9, .93, .01)[0]
        bits.put(th["drop"], p.lerp(w, k * k) + Vector((-.02, -.03, 0)), (0, 0, 0), 1.6)
    else:
        bits.away(th["drop"])
    k = (t - G.WET) / .34
    for i, o in enumerate(th["splash"]):
        q = i * math.tau / 6
        bits.put(o, w + Vector((math.cos(q) * .11 * k, math.sin(q) * .05 * k - .03, (.34 + .16 * math.sin(i * 2.6)) * k - .50 * k * k)), (0, 0, 0), 1.7 * (1 - .5 * k)) if 0 <= k < 1 else bits.away(o)


def at_ottos(t, G, th, show):
    """It comes running home, is stroked, and then does what it was trained to do."""
    x, b = show.x["otto"], th["bill2"]
    if t < G.HOME:
        b.hide(); bits.away(th["crate"], th["bowl"], th["ask"], *th["tears"])
        return
    X, z = DEN + CRATE[0], .012 + .405
    bits.put(th["crate"], (X, CRATE[1], .012), (0, 0, -5)); bits.put(th["bowl"], (X - .150, CRATE[1] - .07, z))
    spot = (X + .085, CRATE[1] + .02, z)
    hop = G.SIT - .36
    at = Vector(key([(G.HOME - .1, (X + .62, -.62, .012)), (hop, (X + .26, -.72, .012))], t)) if t < hop else arc(t, hop, .36, (X + .26, -.72, .012), spot, .16)
    b.act(t, at, SIZE, .5 if t < G.SIT - .05 else 0, tap=float(t > G.PAYME + .3))
    if t > G.PAYME:                                                        # and now it is Otto's turn
        bits.put(th["ask"], b.held(), (0, 5 * math.sin(t * 5), -4), 1.1 * pop(t, G.PAYME, .3))
    else:
        bits.away(th["ask"])
    # a tentacle strokes its head
    pet = pop(t, G.SIT + .05, .35) * (1 - pop(t, G.PAYME - .12, .3))
    if pet > .01:
        p = np.array(x.arm.matrix_basis.inverted() @ (b.world @ (b.at(.15 + .25 * math.sin(t * 5), 1.0)[0] + Vector((0, 0, .030)))))
        path = rig.spline([np.array(q, float) for q in ((.12, -.05, .44), (.40, -.16, .44), (p[0] - .13, p[1] + .08, p[2] + .08), (p[0] - .05, p[1] + .02, p[2] + .045), p + (.06, 0, -.005))], 24)
        x.tip["arm1"] = x.reach("arm1", show.a["otto"].get("front", t) * (1 - pet) + path * pet, under=((0, 0, -1), (0, -.2, -1)))
    for s, o in zip((-1, 1), th["tears"]):
        k = ((t - G.SIT) * .8 + .4 * (s > 0)) % 1
        if G.SIT + .2 < t < G.PAYME + .5:
            bits.on(x, "head", (s * .140, front(s * .140, .615 - .11 * k) - .012, .615 - .11 * k), (0, 0, 0), o, 1.5 * min(1, k * 5, (1 - k) * 6))
        else:
            bits.away(o)
