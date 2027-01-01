"""Season 1, episode 18, "Breaking News: The Moon Is Cheese": everybody says so, and everybody is the same octopus.

How the trick comes out: Miso asks who says so, and Pip counts. Run it with show.py.
"""

import math

import numpy as np

import bits
import rig
import stage
from stage import DEN, hold

PAUSES = {"a1": .35, "a2": .30, "b1": .40, "c1": .40, "d1": .35, "e1": .40, "e2": .22, "e3": .22, "f1": .55, "f2": .55, "g1": .70, "h1": .55, "h2": .95}
MOVES = ("otto_phone",)
CUT = {}
ALL = {"banker": (), "courier": ("cap",), "boss": ("moustache",)}


def script(S, E):
    CUT.update(JOY=S("b1", -.24), WHO=S("c1", -.22), ALL=S("d1", -.20), THREE=S("e1", -.28), COUNT=S("f1", -.38), ONE=S("f2", -.30), PHEW=S("g1", -.32), EAT=S("h1", -.45), BITE=E("h1", .34), GONE=E("h2", .40), LAST=E("h2", 1.15))
    G, END = type("G", (), CUT), E("h2", 3.7)
    return dict(
        end=END, wear="boss", light="night",
        shots=[
            (0, ("den", (.12, -3.05, .94), (.14, -2.85, .96), (.14, 0, .88), (.22, 0, .90), 42, 3.2)),               # the news
            (G.JOY, ("home", (.66, -2.34, .84), (.62, -2.10, .86), (-.08, 0, .84), (-.07, 0, .86), 46, 2.4)),
            (G.WHO, ("home", (.70, -1.55, .98), (.70, -1.40, .98), (.72, .2, .93), (.72, .2, .94), 50, 2.4)),
            (G.ALL, ("home", (.18, -2.24, .78), (.16, -2.04, .80), (-.18, 0, .84), (-.18, 0, .85), 42, 2.4)),
            (G.THREE, ("den", (.46, -1.55, .92), (.42, -1.42, .92), (.05, 0, .79), (.05, 0, .79), 52, 3.0, dict(wear="courier", act="delivery", says=("e1",))),                           # three people say so
             ("den", (-.50, -1.55, .84), (-.46, -1.42, .84), (.03, 0, .76), (.03, 0, .76), 54, 3.0, dict(wear="banker", act="slicer", says=("e2",))),
             ("den", (.02, -1.62, .88), (.02, -1.48, .88), (.00, 0, .74), (.00, 0, .74), 54, 3.0, dict(wear="boss", act="chief", says=("e3",)))),
            (G.COUNT, ("home", (.34, -3.15, .98), (.34, -2.90, .98), (.29, .1, .84), (.30, .1, .85), 36, 4.5)),
            (G.ONE, ("den", (.04, -2.15, .94), (.04, -2.75, .98), (.00, 0, .90), (.00, 0, .88), 50, 2.6, dict(wear=ALL, act="caught", says=()))),     # and they are all at home
            (G.PHEW, ("home", (.24, -2.24, .84), (.20, -2.02, .86), (-.11, 0, .84), (-.11, 0, .85), 44, 2.4)),
            (G.EAT, ("den", (.18, -3.05, .92), (.20, -2.70, .96), (.20, 0, .88), (.22, 0, .90), 42, 3.0)),
        ],
        otto=[
            (0, dict(mood="bossy", to="us", front="floor", side="mic", phone=0, nod=4)), (S("a1", .05), dict(mood="shock", hop=True, nod=-5, tilt=4)), (S("a1", .7), dict(mood="bossy", tilt=-5, nod=3)), (S("a2", -.05), dict(front="give", to=(14, 16, 8), mood="proud", tilt=6)),
            (S("a2", .75), dict(mood="greedy", to="us", nod=-5, tilt=-5, back=1)), (E("a2"), dict(mood="proud", tilt=4, nod=4)),
            (G.EAT, dict(mood="bossy", front="give", side="mic", back=0, to="us", tilt=-3, nod=2)), (E("h1", -.02), dict(mood="sneaky", to=(16, 20, 4), tilt=8)), (G.BITE - .20, dict(mood="greedy", to=(12, 10, -6), nod=4, tilt=6)), (G.BITE + .30, dict(mood="smug", to="us", nod=2, tilt=0)),
            (S("h2", .2), dict(mood="bossy", tilt=-5)), (E("h2"), dict(mood="sneaky", to=(14, 16, 4), tilt=5)), (G.GONE - .20, dict(mood="greedy", to=(12, 10, -6), nod=4)), (G.LAST + .30, dict(mood="proud", to="us", nod=0, tilt=0)), (G.LAST + 1.0, dict(mood="calm", to=(14, 18, 8), tilt=5)), (G.LAST + 1.7, dict(mood="sweet", to="us", nod=5, tilt=-6)),
        ],
        more=dict(
            delivery=[(0, dict(mood="proud", to=(18, 4, 0), front="up", side="floor", phone=0, tilt=-6)), (S("e1", -.02), dict(hop=True, mood="greedy", tilt=6)), (E("e1", .05), dict(mood="smug", tilt=-4)), (S("e3", .5), dict(mood="calm", to=(18, -14, -8)))],
            slicer=[(0, dict(mood="sweet", to=(-18, -4, 0), front="chin", side="floor", phone=0, tilt=6)), (S("e2", -.02), dict(hop=True, mood="sweet", tilt=-8, front="wave")), (E("e2", .05), dict(mood="smug", tilt=5, front="chin"))],
            chief=[(0, dict(mood="bossy", to="us", front="floor", side="mic", phone=0, tilt=0, nod=3)), (S("e3", -.02), dict(hop=True, mood="bossy", nod=-4, front="point")), (E("e3", .05), dict(mood="proud", nod=4))],
            caught=[(0, dict(mood="smug", to="us", front="floor", side="floor", phone=0, back=0)), (G.ONE, dict(mood="smug", nod=0, tilt=3)), (S("f2", .15), dict(mood="shock", nod=-4, to=(0, 0, 0), hop=True, speed=1.3)), (S("f2", .85), dict(mood="panic", to=(-10, -22, 0), tilt=-5)), (E("f2", .15), dict(to=(8, 22, 0), tilt=5, mood="sulk"))],
        ),
        pip=[
            (0, dict(at=(-.04, -.05, 0), R="look", L="down", mood="calm", to="screen")), (G.JOY, dict(mood="joy", to="screen", nod=8, L="chest")), (S("b1", -.04), dict(to=(24, 16, 2), nod=-6, hop=True, L="up", tilt=5)), (S("b1", .75), dict(hop=True, tilt=-5)), (E("b1"), dict(mood="happy", to="us", tilt=4)),
            (G.ALL, dict(mood="joy", to="us", L="up", nod=-5, tilt=-5, R="high", screen=1, hop=True)), (E("d1"), dict(mood="happy", tilt=4, nod=2)),
            (G.THREE + .5, dict(at=(-.14, 0, 8), snap=True)), (G.ONE + .5, dict(at=(-.04, -.05, 0), snap=True)),                # he changes place while nobody sees it
            (G.COUNT, dict(mood="unsure", to="screen", R="look", screen=0, L="chest", nod=6, tilt=5)), (S("f1", .5), dict(mood="doubt", tilt=-5)), (E("f1"), dict(mood="shock", to=(26, 16, 4), nod=-3)),
            (G.PHEW, dict(mood="worried", to="screen", R="low", L="chest", nod=6, tilt=0)), (S("g1"), dict(mood="shock", to="us", nod=-3, tilt=-5)), (S("g1", .8), dict(tilt=5, L="beak")), (E("g1", .05), dict(mood="sly", nod=6, L="down", phone=0, R="hip")),
        ],
        miso=[
            (0, dict(mood="dry", to="pip")), (G.WHO, dict(mood="calm", to="pip", tilt=-5)), (S("c1", .1), dict(mood="dry", to=(-26, -10, 0), tilt=5, nod=3)), (E("c1", .1), dict(tilt=-3, nod=0)),
            (G.COUNT, dict(mood="calm", to="pip", tilt=4)), (S("f1", -.05), dict(mood="dry", to=(-14, -4, 0), tilt=-5)), (E("f1", .05), dict(to="us", tilt=3)), (G.PHEW, dict(mood="kind", to="pip")),
        ],
        tips=[(.25, E("a2", .15), "BREAKING: the moon is cheese!"), (G.LAST + .35, END, "Many posts can be one source. Check first.")],
        cues=[(0, "news"), (S("a2", -.05), "pop"), (G.JOY, "joy"), (G.WHO, "cut"), (G.ALL, "cut"), (G.THREE, "pop"), (S("e2", -.1), "pop"), (S("e3", -.1), "pop"), (G.COUNT, "cut"), (S("f2", .12), "shock"), (G.PHEW, "cut"), (G.EAT, "news"), (G.BITE, "chomp"), (G.GONE, "chomp"), (G.LAST, "chomp"), (G.LAST + .35, "big")],
        moods=[(0, 1), (G.JOY, 2), (G.WHO, 1), (G.THREE, 2), (G.COUNT, 1), (G.PHEW, 2)],
        silent=[(E("f1"), E("f2"))],
    )


EAT = [(.12, -.05, .44), (.36, -.16, .32), (.52, -.30, .28), (.60, -.41, .30), (.60, -.45, .36)]      # the arm that brings the cheese to the mouth


def show_path(p, n):
    return rig.resample(rig.spline([np.array(q, float) for q in p], 24), n - 1)


def things():
    def den():
        e, faces = bits.cheese_moon()
        d = bits.desk(); bits.put(d, (DEN + .02, -.74, 0))
        return dict(moon=e, faces=faces, desk=d, mic=stage.mic(), helmet=bits.helmet())
    return {"den": den}


def act(t, c, show):
    if show.place != "den":
        return
    G, th, x = type("G", (), CUT), show.th, show.x["otto"]
    news = not show.opt.get("act")                                         # at the news desk, or dressed up as somebody else
    for o in (th["desk"], *th["desk"].children):
        o.hide_render = not news
    chief = show.opt.get("act") == "chief"
    if news or chief:
        hold(th["mic"], x, x.tip["arm6"][-1] + (.01, -.03, .05), (-12, 24, 0))
    else:
        bits.away(th["mic"])
    if not news:
        return bits.away(th["helmet"], th["moon"])
    bits.on(x, "bulb", (0, .125, 1.035), (-12, 0, 0), th["helmet"], .97)
    eaten = sum(t >= b for b in (G.BITE, G.GONE, G.LAST))                   # whole, one bite, half, and then only the stick
    for i, f in enumerate(th["faces"]):
        for o in f:
            o.hide_render = i != eaten
    k = [max(0, 1 - abs(t - b) / .36) for b in (G.BITE, G.GONE, G.LAST)]
    k = max(q * q * (3 - 2 * q) for q in k)                                # 1 when the cheese is at the mouth
    if k > 0:
        x.tip["arm1"] = x.reach("arm1", np.asarray(x.tip["arm1"]) * (1 - k) + show_path(EAT, len(x.tip["arm1"])) * k, under=((0, 0, -1), (0, -1, 0)))
    talking = show.talk("otto", t)
    last = max([b for b in (G.BITE, G.GONE, G.LAST) if b <= t], default=-9)
    wide = .95 * max(0, *[1 - (b - t) / .36 for b in (G.BITE, G.GONE, G.LAST) if 0 < b - t < .36], 0)       # the mouth opens for the bite, shuts on it, and chews
    chew = .16 * max(0, math.sin((t - last) * 17)) * max(0, min(1, (1.1 - (t - last)) * 3)) * (1 - talking)
    if max(wide, chew) > .01:
        x.face(open=max(wide, chew), round=.3, wide=0)
    shown = show.a["otto"].share("front", "give", t)
    turn = math.radians(6 * math.sin(t * 3) * (1 - k) - 57 * k)
    hold(th["moon"], x, x.tip["arm1"][-1] + (-.06 * (1 - k) + .42 * math.sin(turn), -.05, .42 * math.cos(turn) - .6 * (1 - shown)), (0, math.degrees(turn), (-6 + 8 * math.sin(t * 2)) * (1 - k)))
