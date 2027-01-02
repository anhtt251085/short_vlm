"""The opening of every video, a second and a half: Wub flies into the glass ("WUB!"), slides off it, and behind him sits Wink, who winks ("WINK").

Oz then carries the picture away (see brand.py), so the last pictures here are only seen around his edges.
"""

import math

import brand

PAUSES = {"a1": .17, "b1": .28}
HIT, WINK = .17, 0.0                                                       # when he meets the glass; the wink is set in `script`
GLASS = -1.66
SHAPE = {}


def script(S, E):
    global WINK
    WINK = S("b1", .02)
    end = round((E("b1") + .26) * 24) / 24
    shot = ("studio", (0, -2.9, .92), (0, -2.62, .96), (0, 0, .90), (0, 0, .94), 42, 16)
    return dict(
        end=end, shots=[(0, shot)], cast={"studio": ("pip", "miso")}, captions=False, fresh=(1.28, 1.10),
        pip=[(0, dict(mood="shock", L="up", R="up", at=(0, 0, 0), phone=0, to=(0, 0, 0), snap=1)), (S("a1", .22), dict(to=(0, 8, -8), mood="unsure"))],
        miso=[(0, dict(mood="bored", at=(0, .05, .30, 0), to="us", snap=1)), (WINK - .05, dict(mood="kind", tilt=-7, nod=3, speed=1.6))],
        cues=[(0, "rush"), (HIT, "wub", 1.5), (HIT, "splat"), (S("a1", .24), "slide"), (WINK, "ting", 1.5)],
        silent=[(0, end)], tips=[],
    )


def things():
    def studio():
        from kit import lathe
        import stage
        SHAPE["name"] = brand.Name(.118)
        SHAPE["stars"] = [brand.star(.085), brand.star(.045)]
        SHAPE["rings"] = [stage.tube([(a, 0, b) for a, b in stage.circle(.5, 72)], .012, "#FFFFFF", "glow", closed=True) for _ in range(2)]
        lathe((brand.STUDIO, .05, .04), [(.30, 0), (.36, .04), (.37, .14), (.33, .23), (.24, .262), (.02, .265)], "#7A3FC4", "velvet")
        return {}
    return {"studio": studio}


def act(t, c, show):
    cam, pip, cat, X = show.cam, show.x["pip"], show.x["miso"], brand.STUDIO
    cam.data.dof.use_dof = False
    k = min(1, max(0, (t - HIT - .30) / .42)); k = k * k * (3 - 2 * k)      # once the glass is free, straight in to Wink
    cam.location.y += .92 * k; cam.location.z += .17 * k
    for a, size in ((HIT, .030), (WINK, .006)):                            # the hit shakes the camera
        if t > a:
            cam.location.x += size * math.exp(-11 * (t - a)) * math.sin(70 * (t - a)); cam.location.z += size * math.exp(-11 * (t - a)) * math.cos(55 * (t - a))
    if "wink" not in cat.arm:
        brand.one_eye(cat, 1)
    cat.arm["wink"] = max(brand.wink(t, WINK), float(cat.arm["blink"])); cat.arm.update_tag()
    # the flight, the splat, and the slide down the glass
    f = min(1, t / HIT)
    after = max(0, t - HIT)
    squash = (1 - math.exp(-after * 34)) * (1 + .75 * math.exp(-after * 9) * math.cos(after * 30)) if after else 0   # flat, then it springs back a little
    fall = max(0, after - .20)
    down = .9 * fall + 9 * fall * fall
    y = .10 + (GLASS + .10 - .10) * (.62 + .38 * f)
    pip.place((X + .02 * math.sin(fall * 30), y + .24 * squash, .10 + .03 * f - down), 0, 1)
    pip.arm.rotation_euler = (math.radians(-16 * (1 - f) + 2), math.radians(10 * (1 - f) + 7 * fall * 4), 0)
    pip.arm.scale = (1 + .20 * squash, max(.25, 1 - .50 * squash), 1 - .10 * squash)
    pip.face(open=.9 if t < HIT else .75, round=0, lids=30, worry=14)
    # rings of air where he hit, sparkles where she winks
    for i, o in enumerate(SHAPE["rings"]):
        g = (t - HIT - .05 * i) / .28
        o.location = (X, GLASS + .05, .98) if 0 < g < 1 else (0, 0, -9)
        o.scale = (.5 + 1.1 * g, 1, .5 + 1.1 * g) if 0 < g < 1 else (1, 1, 1)
    eye = next(o for o in cat.arm.children_recursive if o.name.startswith("eyeball") and o.parent.get("side") == 1).matrix_world.to_translation()
    for i, (o, d) in enumerate(zip(SHAPE["stars"], ((.15, .13), (.235, .045)))):
        g = (t - WINK - .05 - .06 * i) / .40
        k = math.sin(math.pi * min(1, max(0, g))) ** .6 if 0 < g < 1 else 1e-4
        o.location, o.scale = (eye.x + d[0], eye.y - .12, eye.z + d[1]), (k,) * 3
        o.rotation_euler = (math.radians(90), 0, 0)
        o.rotation_euler.rotate_axis("Z", .9 * g)
    SHAPE["name"].show(cam, 1.0, .335, t, HIT + .02, WINK - .02, (WINK, WINK + .36))
