"""Season 1, episode 6, "The Computer Doctor": Otto diagnoses Pip's computer by telephone. The noise it hears is a sleeping cat.

How the trick comes out: a sound and a slow reveal; nobody stops time. Run it with show.py.
"""

import math

import numpy as np

import bits
from mathutils import Vector
from stage import DEN, hold

PAUSES = {"a1": .35, "a2": .18, "b1": .40, "c1": .35, "c2": .20, "d1": .55, "e1": .75, "e2": .22, "f1": .45, "f2": .80, "g1": .95, "g2": .30, "h1": .40, "i1": .80, "j1": 1.75}
MOVES = ("otto_phone",)
CAT = (.64, -.04, .345, -4)                                                # Miso sleeps on the keys


def script(S, E):
    ASLEEP, HELP, PLUG, NOISE, NOT, CAT_, HELLO, BYE, LOST = S("b1", -.22), S("c1", -.22), S("d1", -.42), S("e1", -.60), S("f1", -.22), S("f2", -.34), S("g1", -.62), S("h1", -.20), E("h1", .28)
    END = E("j1", 2.0)
    return dict(
        end=END, wear="doctor", cast={"home": ("pip", "miso"), "den": ("otto",)},
        shots=[
            (0, ("den", (.08, -2.35, .94), (.06, -2.00, .94), (.02, 0, .86), (.02, 0, .87), 50, 2.2)),              # the doctor is in
            (ASLEEP, ("home", (-.34, -2.42, .88), (-.31, -2.28, .89), (-.27, 0, .83), (-.26, 0, .83), 50, 2.2)),
            (HELP, ("den", (.24, -1.95, .74), (.20, -1.68, .78), (.03, 0, .84), (.03, 0, .85), 46, 2.0)),           # very close, very helpful
            (PLUG, ("home", (-.26, -2.80, .84), (-.25, -2.62, .86), (-.23, 0, .80), (-.22, 0, .81), 50, 2.8)),        # the plug
            (NOISE, ("den", (0, -2.15, 0.84), (0.02, -1.78, 0.86), (-0.01, 0, 0.75), (0, 0, 0.77), 50, 2.0)),
            (NOT, ("home", (-.36, -2.25, .90), (-.34, -2.12, .90), (-.32, 0, .84), (-.31, 0, .84), 50, 2.2)),
            (CAT_, ("home", (.08, -2.95, .96), (.27, -3.12, .98), (.08, 0, .84), (.25, 0, .82), 42, 4.0)),         # and the camera finds the engine
            (HELLO, ("home", (.56, -1.95, .98), (.58, -1.72, 1.00), (.62, 0, .99), (.62, 0, 1.01), 50, 2.6)),
            (BYE, ("home", (-.36, -2.20, .84), (-.34, -2.05, .86), (-.32, 0, .84), (-.31, 0, .84), 50, 2.2)),
            (LOST, ("den", (.06, -2.36, .90), (.03, -1.98, .87), (.00, 0, .74), (.00, 0, .74), 50, 2.2)),            # time of death
        ],
        otto=[
            (0, dict(mood="bossy", to="us", front="up", side="mic", back=0, phone=0, tilt=-4)), (S("a1", .1), dict(hop=True)), (S("a2"), dict(mood="shock", nod=-6, front="point", back=1)), (S("a2", .8), dict(mood="sad", tilt=8, nod=6, front="chin")),
            (HELP, dict(mood="sneaky", front="give", back=0, tilt=-7, nod=4, to=(6, 0, 0))), (S("c2"), dict(mood="greedy", tilt=7, nod=-2)), (E("c2"), dict(mood="sneaky", nod=5)),
            (NOISE, dict(mood="think", front="mic", to=(-8, -12, -8), tilt=10, nod=8, back=0)), (S("e1"), dict(mood="shock", nod=-4, tilt=6, to=(0, 0, 0))), (S("e1", .5), dict(mood="think", to=(-8, -12, -8), nod=8)),
            (S("e2"), dict(mood="panic", nod=-10, tilt=-4, to="us", hop=True, shake=1.2, back=1)),
            (LOST, dict(mood="panic", front="mic", back=0, to=(-6, -10, -10), nod=10, tilt=6)), (S("i1"), dict(mood="panic", to="us", nod=-8, tilt=-8, shake=1.0, back=1)), (E("i1", .25), dict(mood="think", to=(-8, -12, -10), nod=12, tilt=8, back=0)),
            (S("j1", -.45), dict(mood="sad", to="down", nod=14, tilt=0, front="hug", small=.5)), (S("j1", .1), dict(to="us", nod=4, tilt=-6)), (E("j1", .3), dict(to="down", nod=18, tilt=-3, small=1, speed=.6)),
        ],
        pip=[
            (0, dict(at=(-.24, -.05, 0), R="ear", L="down", mood="calm")),
            (ASLEEP, dict(mood="unsure", to="phone", tilt=-5)), (S("b1", -.1), dict(mood="shock", nod=-5)), (S("b1", .55), dict(mood="calm", to=(26, 16, -6), tilt=6, nod=3, L="shoo")),
            (PLUG, dict(mood="doubt", to=(18, 12, -4), tilt=-6, L="up", nod=2)), (S("d1", .3), dict(to="us", mood="doubt", tilt=7)), (S("d1", 1.0), dict(to=(18, 12, 2), tilt=3)), (E("d1", .15), dict(mood="sly", to="phone")),
            (NOT, dict(mood="doubt", to="us", L="down", tilt=-4)), (S("f1", .6), dict(tilt=5, nod=3)), (E("f1", .1), dict(to=(26, 18, 0), mood="calm")),
            (CAT_, dict(to=(34, 20, 4), L="out", tilt=-5)), (S("f2", .7), dict(mood="sly", to=(20, 4, 0), tilt=6)),
            (BYE, dict(mood="happy", to="us", tilt=-5, L="hip")), (S("h1", .35), dict(mood="brave", nod=8)), (E("h1"), dict(mood="happy", nod=0, tilt=5, hop=True)),
        ],
        miso=[
            (0, dict(mood="asleep", to=(4, 0, 0), nod=17, tilt=7, at=CAT)), (HELLO, dict(mood="asleep", nod=15, tilt=6)), (HELLO + .30, dict(mood="bored", nod=4, tilt=3, to=(-6, -6, 0), speed=.7)), (S("g1", .2), dict(mood="dry", to="us", nod=0, tilt=-3)),
            (S("g2"), dict(tilt=5, nod=3)), (E("g2", .05), dict(mood="bored", nod=8)), (E("g2", .30), dict(mood="asleep", nod=17, tilt=7, speed=.8)),
        ],
        tips=[(E("g1", -.4), E("g2", .25), "Real tech support never calls you first"), (E("j1", .55), END, "Surprise call? Hang up. Call them yourself.")],
        cues=[(0, "open"), (S("a2"), "shock"), (ASLEEP, "cut"), (HELP, "cut"), (PLUG, "pop"), (NOISE, "purr"), (NOISE + 1.25, "purr"), (S("e2", -.1), "purr"), (S("e2"), "shock"), (NOT, "cut"), (NOT + .2, "purr"), (CAT_ - .1, "purr"), (CAT_ + 1.1, "purr"), (HELLO - .15, "purr"),
              (S("g1", -.1), "pop"), (E("g2", .3), "purr"), (E("h1", .04), "beep"), (LOST + .05, "pulse"), (LOST + .55, "pulse"), (E("i1", .15), "pulse"), (E("i1", .75), "pulse"), (E("i1", 1.15), "flat"), (E("i1", 1.40), "flat"), (S("j1", -.05), "sad"), (E("j1", .5), "big")],
        moods=[(0, 0), (PLUG, 2), (NOISE, 0), (NOT, 2), (HELLO, 1), (LOST, 0), (S("j1"), 1)],
        silent=[(NOISE, S("e2", -.1)), (CAT_ - .1, S("g1", -.1)), (E("h1"), S("j1", -.05))],
    )


def things():
    def home():
        t, l = bits.table(1.04, .60, .300), bits.laptop()
        bits.put(t, (.66, -.02, 0), (0, 0, -3)); bits.put(l, (.66, -.02, .300), (0, 0, -4), 1.18)
        return dict(table=t, laptop=l, plug=bits.plug(), cord=bits.Cable(.011, "#F2F4F7"))

    def den():
        return dict(chest=bits.chestpiece(), tubes=bits.Cable(.0125, "#2F6BD8"))
    return {"home": home, "den": den}


def act(t, c, show):
    th, x = show.th, show.x
    if show.place == "home":
        x = x["pip"]
        up = show.a["pip"].share("L", "up", t)
        tip = np_mid(x.tip["L"])
        if up > .02:
            hold(th["plug"], x, tip + (.000, -.060, .075), (0, 8 + 5 * math.sin(t * 7) * up, 10))
        else:
            bits.put(th["plug"], (.02, -.42, .05), (90, 0, 30))
        p = th["plug"].matrix_basis @ Vector((0, 0, -.085))
        th["cord"].lay([tuple(p), (p[0] + .01, p[1] - .02, p[2] - .16), (.02 + .10, -.40, .30 * up + .038), (.20, -.44, .038), (.56, -.42, .038), (.74, -.38, .16), (.84, -.24, .316), (.88, -.12, .318)])
        return
    x = x["otto"]
    p = x.tip["arm6"][-1]                                                  # the phone is the patient
    hold(th["otto_phone"], x, p + (-.060, -.050, .030), (-8, -8, 14))
    listen = show.a["otto"].share("front", "mic", t)
    q = x.tip["arm1"]
    low = show.a["otto"].share("front", "hug", t) + show.a["otto"].share("front", "chin", t)
    at = q[-1] + np.array((-.020, -.030, .050)) + np.array((.015, -.020, -.120)) * low      # on the chest, never over the mouth
    on_phone = p + (-.050, -.090, .020)
    at = at * (1 - listen) + on_phone * listen
    hold(th["chest"], x, at, (0, 0, 180 * listen), )
    w = lambda v: tuple(x.arm.matrix_basis @ Vector(v))  # noqa: E731
    neck = bits.on(x, "head", (0, -.300, .385))
    th["tubes"].lay([tuple(neck), (neck[0] + .05, neck[1] - .05, neck[2] - .10), w(at + (.10, -.02, -.12)), w(at + (.03, .03, -.03)), w(at)])


def np_mid(p):
    return p[-1] * .55 + p[-2] * .45


_ = DEN
