"""Where the episodes play: each set is built once, far to the side of the others. Also the light for day and night."""

import math

import numpy as np

import brand
import stage
from kit import box, circle, cyl, lathe, light, plate, tube
from stage import ball

DOOR = 60.0


def door():
    """In front of Pip's house on a snowy morning: a round-topped door, a lit window, and a low wall where a cat can sit."""
    X, trim, wood = DOOR, "#FFF6E4", "#9A6238"
    for i in range(17):                                                    # boards
        box((X, 1.02 - .006 * (i % 2), .10 + i * .20), (6, .06, .192), "#E8A63C", "woodx", r=.010)
    box((X, 0, -.05), (9, 9, .08), "#DCE9F7", "matt", r=0)
    for i in range(12):                                                    # the visitor's round footprints
        cyl((X + .75 + i * .10 + .13 * (i % 2), -.98 - i * .19, -.008), .055, .006, "#A9C2E0", "matt", bevel=.002)
    for i in range(10):                                                    # the porch
        box((X - 1.80 + i * .40, .10, -.012), (.388, 1.75, .05), wood, "woody", r=.008)
    # the door
    d = X - .58
    arch = lambda w, h: [(-w, 0), (-w, h), *[(-w * math.cos(a), h + w * math.sin(a)) for a in np.linspace(.15, math.pi - .15, 16)], (w, h), (w, 0)]  # noqa: E731
    plate(arch(.50, 1.18), .05, trim, "matt", (d, .965, .0), r=.014); plate(arch(.41, 1.17), .05, "#1F7A78", "matt", (d, .935, .0), r=.012)
    for x in (-.2, 0, .2):
        box((d + x, .905, .62), (.012, .006, 1.10), "#155C5B", r=0)
    cyl((d, .905, 1.22), .135, .03, trim, rot=(90, 0, 0)); g = cyl((d, .888, 1.22), .105, .01, "#FFFFFF", rot=(90, 0, 0), bevel=0); g.data.materials[0] = stage.gradient("#FFD08A", "#FFE9B8")
    box((d, .880, 1.22), (.21, .012, .014), trim, r=.003); box((d, .880, 1.22), (.014, .012, .21), trim, r=.003); ball((d + .30, .880, .68), .035, "#E9B23E", "metal")
    lathe((d, .10, .013), [(.34, 0), (.34, .012), (.32, .020), (.01, .020)], "#C2553F", "fabric"); tube([(x, y, .032) for x, y in circle(.27, 40, d, .10)], .010, "#FFF6E4", "fabric", closed=True)
    for s in (-1, 1):                                                      # a lamp and the house number
        cyl((d + s * .66, .93, 1.42), .035, .05, "#2B2F3A", rot=(90, 0, 0)) if s > 0 else None
    lathe((d + .66, .86, 1.30), [(.03, .17), (.075, .13), (.065, 0), (.02, -.02)], "#FFD9A0", "lamp"); light((d + .66, .70, 1.34), 6, "#FFC27E", .10)
    # the window
    w = X + .78
    box((w, .965, 1.42), (.86, .05, .80), trim, r=.014); g = box((w, .935, 1.42), (.74, .02, .68), "#FFFFFF", r=0); g.data.materials[0] = stage.gradient("#FFB765", "#FFE3A6")
    box((w, .915, 1.42), (.74, .02, .028), trim, r=.006); box((w, .915, 1.42), (.028, .02, .68), trim, r=.006)
    for s in (-1, 1):
        box((w + s * .54, .955, 1.42), (.20, .04, .80), "#1F7A78", r=.010)
    box((w, .88, .97), (.92, .18, .05), trim, r=.010); ball((w - .1, .87, 1.000), (.40, .09, .035), "#FFFFFF", "soft"); ball((w + .25, .87, .998), (.24, .08, .030), "#FFFFFF", "soft")
    # the low wall with snow on it
    r = np.random.default_rng(5)
    for j in range(3):
        for i in range(7):
            box((X + .02 + i * .20 - .10 * (j % 2), .55, .055 + j * .105), (.190, .26, .097), ["#B5654A", "#A85A42", "#C27355"][int(r.integers(3))], "stone", r=.012)
    box((X + .57, .55, .345), (1.36, .32, .05), "#D9CDBB", "stone", r=.012)
    for x, a in ((X + .74, .16), (X + 1.02, .20), (X + 1.18, .12)):
        ball((x, .55, .365), (a, .13, .035), "#FFFFFF", "soft")
    for x, y, a, h in ((X - 1.55, .62, .50, .22), (X - 1.25, .78, .36, .16), (X + 1.75, .45, .60, .28), (X + 1.5, .1, .35, .12), (X - 1.9, .0, .45, .14)):
        ball((x, y, 0), (a, a * .6, h), "#FFFFFF", "soft")
    lathe((X - 1.24, .70, .0), [(.13, 0), (.17, .22), (.18, .24), (.16, .25), (.01, .25)], "#C2553F", "matt")                # a small fir tree in a pot
    for z, a in ((.24, .24), (.42, .20), (.60, .15), (.76, .10)):
        lathe((X - 1.24, .70, z), [(a, 0), (a * .55, .16), (.01, .28)], "#3E8E5E", "leafy", n=18)
    return {"normal": [light((X - 1.9, -2.6, 2.7), 92, "#FFE9CF", 1.3, aim=(X, 0, .8)), light((X + 2.4, -2.4, 1.6), 24, "#BFD8FF", 1.6, aim=(X, 0, .8)),
                       light((X + 1.7, .55, 2.5), 62, "#FFC27E", .6, aim=(X, 0, .8)), light((X - 1.7, .55, 2.3), 40, "#9DB8FF", .6, aim=(X, 0, .9))],
            "spot": light((X + .6, -1.8, 2.8), 0, "#FFE2B8", .35, aim=(X + .08, .5, .85))}


SETS = {"home": (0.0, stage.home), "den": (stage.DEN, stage.den), "door": (DOOR, door), "studio": (brand.STUDIO, brand.studio)}
# key, fill, and two rims: power and colour, in the order the sets make them
LIGHT = {
    "day": {"home": [(92, "#FFE6C8"), (24, "#BFD8FF"), (62, "#FFC27E"), (40, "#9DB8FF")], "door": [(84, "#FFE6C8"), (24, "#BFD8FF"), (62, "#FFC27E"), (44, "#9DB8FF")],
            "sky": {"home": ("#8FA6C8", .28), "den": ("#6B6FA8", .22), "door": ("#8FB0DC", .24)}},
    "night": {"home": [(50, "#FFD8AE"), (30, "#86A9FF"), (78, "#FFAE62"), (58, "#7C9BFF")], "door": [(46, "#FFD8AE"), (30, "#86A9FF"), (74, "#FFAE62"), (60, "#7C9BFF")],
              "sky": {"home": ("#6E86C4", .20), "den": ("#6B6FA8", .22), "door": ("#5D78C0", .20)}},
}
