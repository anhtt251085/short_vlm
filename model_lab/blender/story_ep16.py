"""Season 1, episode 16, "The Code Is Not for Otto": a small padlock jumps out of the phone and stops Pip from reading a code aloud.

How the trick comes out: a new creature does it, without a word. The code itself is never shown. Run it with show.py.
"""

import math

import bits
from mathutils import Vector
from stage import DEN, pop

PAUSES = {"a1": .95, "a2": .28, "b1": .42, "c1": .30, "d1": .40, "d2": .42, "e1": .45, "f1": .55, "f2": .28, "g1": .75, "g2": .30, "h1": .40, "i1": .50, "j1": .85, "j2": .55}
SMALL = .62                                                                # the padlock's size next to Pip
OUTSIDE = (2.6, .42, .285, -6)                                              # Miso waits here while only Pip is in the picture, so no half face at the edge
CUT = {}
MOVES = ("pip_phone",)                                                     # Pip drops it; `fallen` moves it then
HAND, RUG = Vector((-.315, -.423, .600)), Vector((-.06, -.44, .016))         # where the phone is let go, and where it stays


def fallen(t):
    """The phone t seconds after Pip let go: place and turn. It tumbles, hops once, and lies with its light up."""
    fall = .32
    if t < fall:
        k = t / fall
        return Vector((HAND.x + (RUG.x - HAND.x) * k * .8, HAND.y + (RUG.y - HAND.y) * k * .8, HAND.z + (RUG.z - HAND.z) * k * k)), (-12 - 78 * k, 0, 170 - 140 * k)
    k = min(1, (t - fall) / .22)
    return Vector((HAND.x + (RUG.x - HAND.x) * (.8 + .2 * k), HAND.y + (RUG.y - HAND.y) * (.8 + .2 * k), RUG.z + .07 * math.sin(math.pi * k))), (-90 + 14 * math.sin(math.pi * k), 0, 30)


def script(S, E):
    c = CUT
    c |= dict(BANK=S("a2", -.22), ASK=S("b1", -.24), GREED=S("c1", -.20), READ=S("d1", -.22), BITE=E("d1", .06), WHAT=S("e1", -.24), KEY=S("f1", -.34), NEVER=S("f2", -.12), SLY=S("g1", -.52), BEG=S("h1", -.24), NO=S("i1", -.30), OUT=S("j1", -.60), TOP=S("j2", -.38))
    c["OFF"], END = c["SLY"] + .12, E("j2", 2.1)
    G = type("G", (), c)
    return dict(
        end=END, wear="banker", light="night",
        shots=[
            (0, ("home", (-.14, -2.50, .92), (-.13, -2.32, .92), (-.13, 0, .84), (-.12, 0, .84), 50, 2.6)),          # something jumps out of the phone
            (G.BANK, ("den", (-.02, -2.70, .96), (-.03, -2.45, .96), (-.09, 0, .86), (-.09, 0, .87), 50, 2.2)),           # your bank, apparently
            (G.ASK, ("home", (-.16, -2.46, .84), (-.15, -2.30, .85), (-.135, 0, .83), (-.13, 0, .84), 50, 2.4)),
            (G.GREED, ("den", (.20, -1.90, .78), (.16, -1.55, .80), (.02, 0, .84), (.02, 0, .85), 46, 2.0)),
            (G.READ, ("home", (-.14, -2.55, .88), (-.04, -2.25, .88), (-.13, 0, .80), (-.02, 0, .80), 50, 2.8)),      # the jump
            (G.WHAT, ("den", (-.04, -2.60, .92), (-.04, -2.42, .92), (-.10, 0, .86), (-.10, 0, .86), 50, 2.0)),
            (G.KEY, ("home", (.34, -3.15, .98), (.36, -2.90, .98), (.30, .1, .80), (.32, .1, .82), 42, 4.5)),
            (G.NEVER, ("home", (.56, -1.50, .98), (.58, -1.32, .98), (.72, .2, .93), (.72, .2, .94), 50, 2.4)),
            (G.SLY, ("home", (.24, -2.50, .86), (.20, -2.28, .88), (-.045, 0, .80), (-.03, 0, .82), 50, 2.8)),            # thinking, at last
            (G.BEG, ("den", (.05, -2.30, 1.36), (.04, -2.05, 1.32), (.00, 0, .76), (.00, 0, .76), 46, 2.4)),
            (G.NO, ("home", (.34, -2.34, .52), (.30, -2.16, .56), (.00, 0, .80), (.00, 0, .82), 46, 3.0)),
            (G.OUT, ("den", (.04, -2.72, 1.00), (.03, -2.86, 1.48), (.00, 0, 1.00), (.00, 0, 1.085), 46, 3.0)),          # and who sits up there?
        ],
        pip=[
            (0, dict(at=(.10, -.05, 0), R="aside", L="down", mood="happy", to="us")), (.10, dict(mood="shock", to="screen", nod=8, hop=True, L="up")), (.62, dict(mood="happy", to=(-16, -14, -2), nod=2, tilt=-6, L="talk")), (S("a1", .5), dict(tilt=5)),
            (G.ASK, dict(mood="happy", to=(-18, -16, 0), tilt=-8, nod=4, L="down")), (S("b1", .5), dict(to=(-10, -14, -4), tilt=4)), (E("b1"), dict(tilt=-3)),
            (G.READ, dict(mood="joy", to="us", tilt=5, L="talk")), (S("d1", .55), dict(to=(-18, -15, 0), nod=3, tilt=-5, mood="calm")), (G.BITE - .06, dict(mood="shock", nod=-6, to=(-4, -4, 0))), (G.BITE + .24, dict(mood="scared", to=(0, 0, -14), L="up", R="up", nod=3, hop=True, shake=1.1)), (G.BITE + .241, dict(phone=0, snap=True)),
            (S("d2", .5), dict(tilt=11, hop=True)), (S("d2", .95), dict(tilt=-11)),
            (G.KEY, dict(mood="sad", to=(26, 16, 2), tilt=-4, nod=4, L="down", R="down", at=(-.14, .05, 14), phone=0)),
            (G.SLY, dict(mood="calm", to=(8, 6, -6), tilt=0, nod=0, at=(-.20, -.05, 0), L="aside", R="low", phone=1)), (S("g1"), dict(mood="doubt", to="us", tilt=6)), (E("g1", .05), dict(mood="sly", tilt=-7, nod=3)), (S("g2", .8), dict(mood="sly", tilt=4, nod=6)),
            (G.NO, dict(mood="brave", to="us", nod=5, tilt=0, L="aside", R="hip", phone=0)), (S("i1", -.02), dict(nod=-4, hop=True)), (E("i1", .05), dict(nod=8)),
        ],
        otto=[
            (0, dict(mood="sweet", to="us", front="chin", side="phone", back=0)), (G.BANK, dict(mood="sweet", tilt=-9, front="wave", nod=0)), (S("a2", .6), dict(tilt=8, front="give", nod=4)), (E("a2"), dict(mood="smug", tilt=-4)),
            (G.GREED, dict(mood="greedy", front="up", tilt=7, nod=-4, back=1)), (S("c1", .5), dict(front="point", tilt=-7, nod=4)), (E("c1"), dict(mood="greedy", nod=-2)),
            (G.WHAT, dict(mood="think", to="left", front="chin", back=0, tilt=10, nod=4)), (S("e1", .45), dict(mood="bossy", to="us", front="up", tilt=-5, nod=-3)), (E("e1"), dict(mood="think", to="left", nod=6)),
            (G.BEG, dict(mood="plead", to="up", front="hug", small=1, back=0, nod=-4, tilt=-8)), (S("h1", .7), dict(tilt=8)), (E("h1"), dict(tilt=3, nod=-7)),
            (G.OUT, dict(mood="shock", to="us", small=0, front="floor", tilt=0, nod=-4, hop=True)), (G.OUT + .42, dict(mood="sad", nod=10, tilt=-5, to="down")), (S("j1", .1), dict(to="us", nod=4)), (G.TOP + .18, dict(mood="sulk", to=(0, 0, 18), nod=-5, tilt=3)), (S("j2"), dict(nod=8, tilt=-4, to=(0, 0, 16))), (E("j2", .2), dict(mood="sad", to="down", nod=14)),
        ],
        miso=[
            (0, dict(mood="calm", to="pip", at=OUTSIDE)), (G.KEY, dict(mood="dry", to="pip", tilt=-5, at=(.72, .42, .285, -6))), (S("f1", .5), dict(tilt=5, nod=4)), (G.NEVER, dict(mood="calm", to=(-20, -8, 0), tilt=-4)), (S("f2", .2), dict(to="us", mood="kind")), (S("f2", .9), dict(tilt=5, nod=4)),
            (G.SLY, dict(mood="dry", to="pip", tilt=4, at=OUTSIDE)),
        ],
        tips=[(S("f1", -.1), E("f2", .2), "A sign-in code = the key to your account"), (E("j2", .45), END, "Nobody honest asks you for a code")],
        cues=[(0, "buzz"), (.42, "boing"), (.62, "pop"), (G.BANK, "cut"), (G.ASK, "cut"), (G.GREED, "cut"), (G.BITE, "boing"), (G.BITE + .24, "lock"), (G.WHAT, "cut"), (G.KEY, "cut"), (G.OFF, "pop"), (G.BEG, "cut"), (G.NO, "cut"), (S("i1", -.03), "lock"), (G.OUT, "beep"), (G.OUT + .9, "sad"), (G.TOP, "boing"), (E("j2", .4), "big")],
        moods=[(0, 1), (G.BANK, 0), (G.ASK, 2), (G.GREED, 0), (G.READ, 2), (G.WHAT, 0), (G.KEY, 1), (G.SLY, 2), (G.OUT, 1)],
        silent=[(0, .40)],
    )


def things():
    def home():
        e, p = bits.padlock()
        return dict(lock=e, lp=p, card=bits.code_card())

    def den():
        e, p = bits.padlock()
        return dict(lock2=e, lp2=p, card2=bits.code_card())
    return {"home": home, "den": den}


def act(t, c, show):
    th, x = show.th, show.x
    G = type("G", (), CUT)
    if show.place == "den":
        x = x["otto"]
        k = pop(t, G.TOP, .30)
        if k <= 0:
            return bits.away(th["lock2"], th["card2"])
        top = bits.on(x, "bulb", (.02, .10, 1.245), (0, 0, 0), th["lock2"], .74 * k)
        th["lock2"].location.z += .03 * abs(math.sin(t * 9))
        bits.lock_face(th["lp2"], (.2, -.6), .9, 0, 1, 0, t)
        bits.put(th["card2"], top + Vector((.01, -.05, .36 * k)), (0, 6 * math.sin(t * 5), 0), .84 * k)
        return
    x, lock, lp, card = x["pip"], th["lock"], th["lp"], th["card"]
    g = th["pip_phone"].location
    head = Vector((g[0] - .005, g[1] + .01, g[2] + .100))                  # standing on top of the phone
    beak = bits.on(x, "head", (0, -.350, .525))
    hand = x.arm.matrix_basis @ Vector(x.tip["L"][-1]) + Vector((-.005, -.045, .010))
    sway = .012 * math.sin(t * 3)
    if t >= G.NO:
        bits.away(th["pip_phone"])                                         # laid down, out of the picture
    if G.BITE + .241 <= t < G.SLY:
        at, turn = fallen(t - G.BITE - .241)
        bits.put(th["pip_phone"], at, turn, 1.2)
        th["shine"].location = at + Vector((0, -.05, .12))
    if t < G.BITE:
        k = pop(t, .55, .30)
        alarm = pop(t, G.ASK, .2)
        hopping = .05 * abs(math.sin(t * 9)) * (t > G.ASK)
        bits.put(lock, head + Vector((0, 0, hopping * .6 - .10 * (1 - k))), (0, 7 * math.sin(t * 5), 12 + 18 * alarm * math.sin(t * 14) * (t < G.GREED)), SMALL * max(k, .01))
        bits.lock_face(lp, (1.0, .2) if t > G.ASK else (0, .9), -.9 * alarm, 0, 1, .6 * alarm, t)
        q = pop(t, .36, .35)
        bits.put(card, head + Vector((sway - .03, .05, .33 + .02 * math.sin(t * 2.4) + hopping * .6 - .30 * (1 - q))), (0, 4 * math.sin(t * 2), 8), .95 * max(q, .01))
    elif t < G.KEY + 9 and t < G.OFF:
        k = min(1, (t - G.BITE) / .24)                                     # the leap, then it hangs on the beak
        at = Vector(head).lerp(beak, k) + Vector((0, -.10 * math.sin(math.pi * k), .22 * math.sin(math.pi * k)))
        bits.put(lock, at, (0, 200 * (1 - k) * k + 5 * math.sin(t * 21) * (k >= 1) * (t < G.WHAT), 0), SMALL * (1 + .12 * k))
        bits.lock_face(lp, (0, .6), .8, 1 - k, .25, 1 - k, t)
        bits.put(card, head + Vector((sway, .05, .33)), (0, 4 * math.sin(t * 2), 8), .95 * max(.01, 1 - max(0, t - G.BITE - .10) / .24)) if t < G.BITE + .34 else bits.away(card)
    else:
        k = min(1, (t - G.OFF) / .34)
        up = abs(math.sin((t - G.NO) * 9)) * .05 * (S_ := t > G.NO)
        at = Vector(beak).lerp(hand, k) + Vector((.10 * math.sin(math.pi * k), -.06 * math.sin(math.pi * k), .16 * math.sin(math.pi * k) + up * (t < G.NO + 1.1)))
        bits.put(lock, at, (0, 4 * math.sin(t * 4), -8), SMALL * 1.12)
        bits.lock_face(lp, (-.9, .7) if not S_ else (0, 0), .9 if S_ else .35, (1 - min(1, (t - G.NO) / .3)) if S_ else .9, 1 if S_ else .15, 0, t)
        bits.away(card)


_ = DEN
