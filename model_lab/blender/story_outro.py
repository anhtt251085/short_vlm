"""The ending of every video: Wub jumps on a giant SUBSCRIBE button, Oz swears it is no trick, and Wink has checked it.

In the last moment Wub jumps at the camera. That is where the opening begins, so a video that plays again has no seam.
"""

import math

import brand
import numpy as np

PAUSES = {"a1": .46, "b1": .16, "c1": .22}
LAND, LEAP = .40, 0.0
TOP = .46                                                                  # how high the button is before he lands on it
SHAPE = {}


def script(S, E):
    global LEAP
    LEAP = E("c1", .42)
    end = round((LEAP + .25) * 24) / 24
    wide = (0, -3.72, .92), (0, -3.56, .92), (0, 0, .70), (0, 0, .70)
    return dict(
        end=end, shots=[(0, ("studio", *wide, 50, 16)), ], cast={"studio": ("pip", "otto", "miso")}, captions=True, fresh=(1.28, 1.10),
        pip=[(0, dict(mood="joy", L="up", R="up", at=(0, -.10, 0), phone=0, to="us", snap=1)), (S("a1", .25), dict(L="high", R="high")), (S("a1", .70), dict(L="up", R="up")), (S("b1", .05), dict(to="left", mood="happy", L="low", R="low")),
             (S("c1", -.05), dict(to="right")), (E("c1", .05), dict(to="us", mood="joy")), (LEAP - .12, dict(L="low", R="low", speed=1.6)), (LEAP, dict(L="up", R="up", mood="shock", speed=2))],
        otto=[(0, dict(mood="proud", at=(-.47, .60, .02), to=(14, 10, -4), phone=0, front="floor", side="up", snap=1)), (S("b1", -.10), dict(mood="sweet", to="us", side="wave", tilt=-6, lean=3)), (E("b1", .05), dict(mood="smug", to=(20, 18, 0))),
              (E("c1", .05), dict(to="us", mood="proud", tilt=0))],
        miso=[(0, dict(mood="dry", at=(.50, .46, .285, -6), to=(-20, -10, 0), snap=1)), (S("b1", .25), dict(mood="bored", to=(-30, -14, 0))), (S("c1", -.16), dict(mood="kind", to="us", tilt=-5)), (E("c1", .02), dict(tilt=-9, nod=3))],
        tips=[(S("b1", -.05), end, "Little characters. Endless stories.")],
        cues=[(LAND - .02, "boing"), (LAND, "wub", 1.2), (LAND + .03, "tada", 1.3), (E("c1", .04), "ting", 1.5), (LEAP, "rush")],
        moods=[(0, 2)],
    )


def things():
    def studio():
        import kit
        from kit import box, lathe, text
        from stage import holder
        X = brand.STUDIO
        SHAPE["name"], SHAPE["paper"] = brand.Name(.118), brand.Confetti()
        SHAPE["stars"] = [brand.star(.085), brand.star(.045)]
        box((X, -.22, .06), (1.30, .66, .12), "#F4F6FF", "shiny", r=.05)
        kit.FONTS.insert(0, brand.FONT)
        word = text("SUBSCRIBE", (0, -.300, .235), .192, "#FFFFFF", "shiny", depth=.012); kit.FONTS.pop(0)
        word.data.bevel_depth, word.data.offset = .004, .004
        SHAPE["button"] = holder("button", [box((0, 0, .19), (1.20, .56, .34), "#F5222D", "shiny", r=.075), word])
        lathe((X + .50, .46, .04), [(.27, 0), (.32, .04), (.33, .14), (.30, .21), (.22, .242), (.02, .245)], "#7A3FC4", "velvet")
        return {}
    return {"studio": studio}


def press(t):
    """How far the button is down: it gives way, comes back up a little, and stays pressed."""
    d = t - LAND
    return 0 if d <= 0 else .060 * (1 - math.exp(-9 * d) * math.cos(21 * d))


def act(t, c, show):
    cam, pip, cat, X = show.cam, show.x["pip"], show.x["miso"], brand.STUDIO
    cam.data.dof.use_dof = False
    if "wink" not in cat.arm:
        brand.one_eye(cat, 1)
    at = E_C1(show)
    cat.arm["wink"] = max(brand.wink(t, at, .34), float(cat.arm["blink"])); cat.arm.update_tag()
    low = press(t)
    SHAPE["button"].location = (X, -.22, .085 - low)
    top = .085 + .36 - low
    px, py, pz = X, -.20, top
    squash, size, tip = 1.0, .70, 0.0
    if t < LAND:                                                           # he comes down from above the picture
        pz = top + 7.2 * (LAND - t) ** 2 + 1.1 * (LAND - t)
        squash = 1.10
    elif t < LEAP:
        d = t - LAND
        squash = 1 - .30 * math.exp(-8 * d) * math.cos(20 * d)
        hops = sum(max(0, math.sin(math.pi * (t - h) / .30)) * (h < t < h + .30) for h in show.S("a1", np.array((.28, .62, .96))))
        pz += .10 * hops
        squash -= .20 * max(0, 1 - (LEAP - t) / .13)                       # he bends his knees
    else:                                                                  # and jumps at the camera, where the opening begins
        d = (t - LEAP) / .25
        squash, size = 1.06, .70 + .19 * d
        py, pz, tip = -.20 - 1.28 * d, top + (.04 - top) * d + .42 * math.sin(math.pi * d) * (1 - .3 * d), -12 * d
    pip.place((px, py, pz), 0, size); pip.squash(squash)
    pip.arm.rotation_euler = (math.radians(tip), 0, 0)
    if t >= LEAP or t < LAND:
        pip.face(open=.85, lids=24)
    SHAPE["paper"].at(t, LAND + .02, (X, -.25, .55))
    eye = next(o for o in cat.arm.children_recursive if o.name.startswith("eyeball") and o.parent.get("side") == 1).matrix_world.to_translation()
    for i, (o, d) in enumerate(zip(SHAPE["stars"], ((.14, .12), (.225, .035)))):
        g = (t - at - .05 - .06 * i) / .42
        k = math.sin(math.pi * min(1, max(0, g))) ** .6 if 0 < g < 1 else 1e-4
        o.location, o.scale = (eye.x + d[0], eye.y - .12, eye.z + d[1]), (k,) * 3
        o.rotation_euler = (math.radians(90), 0, 0)
        o.rotation_euler.rotate_axis("Z", .9 * g)
    SHAPE["name"].show(cam, 4.15, .350, t, -9, -9, (at, at + .44), zoom=4.15 * 42 / 50 * max(.001, 1 - max(0, t - LEAP) / .16))


def E_C1(show):
    return show.E("c1", .03)
