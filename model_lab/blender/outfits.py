"""The wardrobe. Each function dresses the shared body in what people in that field really wear.

fox blazer lives in fox_model.build_torso; everything else is here:
  quarterzip  personal finance: the polished-but-relaxed knit
  hoodie      tech and AI: colour-block streamer hoodie with a code badge
  cardigan    learning: cable cardigan, Peter Pan collar, ribbon bow, pens in the pocket
  baba        history and culture: the southern áo bà ba (round neck, centre buttons, two big pockets)
  track       healthy habits: retro track jacket, stripes, whistle
  trench      fashion: belted double-breasted trench with a knotted satin scarf
  aodai       fashion, festive: brocade áo dài with a high collar and side fastening
A function returns how the sleeves look: paint(u, a) with u 0 shoulder to 1 wrist, a the angle from the outside.
"""

import math

import numpy as np

import fox_model as fm
import sdf

V = fm.V
TAU = 2 * math.pi


def step(x, w=0.008):
    return fm.smoothstep(-w, w, x)


def mix(c, d, w):
    return c + (d - c) * np.asarray(w)[..., None]


def cloth(fox, name, zs, opening, off, paint, mat="cloth", thick=0.045, n=260):
    """Garment wrapped round the torso. opening(z): half width of the front gap. off: distance from the body, or off(t, z)."""
    zs = np.asarray(zs, float)
    co, col = [], []
    for z in zs:
        t0 = fm.edge_angle(opening(z), z, 0.0) if opening else 0.0
        t = np.linspace(t0, TAU - t0, n)
        o = off(t, z) if callable(off) else off
        p = fm.torso(t, np.full(n, z), o, by_x=False)
        co.append(p); col.append(paint(p[:, 0], p[:, 2], np.where(t > math.pi, t - TAU, t)))
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(zs) - 1) for j in range(n - 1)]
    if opening is None:
        k = np.arange(len(zs) * n); k[n - 1::n] = np.arange(0, len(k), n)
        f = [tuple(k[list(q)]) for q in f]
    o = fox.mesh(name, np.concatenate(co), f, mat, color=np.concatenate(col))
    m = o.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = thick, 1
    return fox.tag("chest", o)


def plain(c):
    return lambda x, z, t: np.tile(c, (len(x), 1))


def collar(fox, name, prof, gap, colour, mat="cloth", thick=0.035, n=140, rib=0.0, tilt=0.035, stripe=None):
    """Ring round the neck. prof: (height, radius) from the inside edge outward. gap(z): half opening angle in front."""
    v, c = [], []
    for k, (z, r) in enumerate(prof):
        a = np.linspace(gap, TAU - gap, n)
        rr = r + rib * np.cos(a * 44)
        v.append(np.stack([rr * np.sin(a), 0.03 - rr * 0.95 * np.cos(a), z + tilt * (1 - np.cos(a)) / 2], -1))
        c.append(np.tile(stripe if stripe is not None and k in (len(prof) // 2,) else colour, (n, 1)))
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n - 1)]
    o = fox.mesh(name, np.concatenate(v), f, mat, color=np.concatenate(c))
    m = o.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = thick, 0
    return fox.tag("chest", o)


def sweep(fox, name, pts, radii, paint, flat=1.0, mat="cloth", k=90, n=26, closed_ends=True, bone="chest"):
    """Soft roll of fabric along a path. radii: (position 0..1, radius)."""
    p = fm.spline(pts, k)
    _, a, b = fm.frames(p)
    u, w = np.linspace(0, 1, k), np.linspace(0, TAU, n, endpoint=False)
    r = np.interp(u, *zip(*radii))
    v = p[:, None] + r[:, None, None] * (np.cos(w)[None, :, None] * a[:, None] + flat * np.sin(w)[None, :, None] * b[:, None])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    c = paint(np.repeat(u, n), np.tile(w, k))
    return fox.tag(bone, fox.mesh(name, v.reshape(-1, 3), f, mat, color=c))


def on_chest(x, z, off):
    return fm.torso(np.float64(x), np.float64(z), off)


def line(fox, name, pts, off, r, mat):
    """Seam, cord, or zip lying on the front of the body: pts are (x, z)."""
    return fox.tag("chest", fox.tube(name, [on_chest(x, z, off) for x, z in pts], r, mat))


def ribs(c, z, t, low, k=70):
    """Knitted rib at the hem."""
    return c * (1 - 0.22 * (z < low) * (np.cos(t * k) > 0.2))[:, None]


def sleeve(paint, cuff, wrist, mat="cloth"):
    return dict(paint=paint, cuff=cuff, wrist=wrist, mat=mat)


ZS = np.linspace(2.60, 5.36, 300)


def quarterzip(fox):
    J, K = fm.lin(fm.LOOK.jacket), fm.lin(fm.LOOK.knit)
    gap = lambda z: float(np.interp(z, [2.6, 4.46, 4.9, 5.36], [0, 0, 0.085, 0.20]))
    weave = lambda c, z, t: c * (0.94 + 0.08 * np.cos(t * 95) * np.cos(z * 60))[:, None]
    cloth(fox, "quarterzip", ZS, gap, 0.02, lambda x, z, t: ribs(weave(np.tile(J, (len(x), 1)), z, t), z, t, 2.80))
    cloth(fox, "tee", np.linspace(4.2, 5.36, 40), None, -0.07, plain(K), thick=0.02)
    collar(fox, "tee_neck", [(5.34, .40), (5.42, .385), (5.44, .36)], 0.0, K * 0.92, rib=0.004)
    collar(fox, "zip_collar", [(5.20, .50), (5.36, .475), (5.50, .490), (5.555, .535), (5.51, .590), (5.38, .640), (5.27, .672)], 0.44, J * 1.12, rib=0.005, tilt=0.06)
    zz = np.linspace(4.46, 5.24, 24)
    for s in (1, -1):
        line(fox, "zip", [(s * (gap(z) + 0.012), z) for z in zz], 0.075, 0.015, "gold")
    line(fox, "zip_pull", [(0, 4.47), (0.004, 4.37), (0.0, 4.30)], 0.095, 0.024, "gold")
    # A small embroidered coin: the đồng he is named after
    c = on_chest(0.46, 4.50, 0.075)
    fox.tag("chest", fm.disc(fox, "coin", c, (0.35, -1, 0.05), 0.085, "gold", 0.03))
    q = 0.030
    sq = [c + V(0.012, -0.036, 0) + V(x, 0, z) for x, z in ((-q, -q), (q, -q), (q, q), (-q, q))]
    fox.tag("chest", fox.tube("coin_hole", sq, 0.008, "dark", closed=True))
    return sleeve(lambda u, a: weave(np.tile(J, (len(u), 1)), u * 3, a), J * 0.88, "watch")


def hoodie(fox):
    J, K, C = fm.lin(fm.LOOK.jacket), fm.lin(fm.LOOK.knit), fm.lin(fm.LOOK.accent)
    edge = lambda x: 3.95 + 0.42 * x

    def paint(x, z, t):
        c = np.tile(J, (len(x), 1))
        c = mix(c, K, step(edge(x) - z))
        c = mix(c, C, step(0.030 - np.abs(z - edge(x))))
        return ribs(c, z, t, 2.80)
    puff = lambda t, z: 0.055 + 0.03 * math.exp(-((z - 2.95) / 0.16) ** 2) + 0.008 * np.sin(3 * t + z * 5)
    cloth(fox, "hoodie", ZS, None, puff, paint, thick=0.05)
    # Kangaroo pocket
    zz = np.linspace(2.92, 3.62, 16)
    w = np.interp(zz, [2.92, 3.20, 3.62], [0.62, 0.60, 0.36])
    fox.tag("chest", fm.patch(fox, "pocket", [(z, -q, q, 0.0) for z, q in zip(zz, w)], 0.135, "navy", 0.035, 26))
    # The hood: a thick fold lying behind the neck, meeting in a V in front
    ring = [(0.10, -0.60, 4.93), (0.34, -0.55, 5.13), (0.60, -0.22, 5.32), (0.64, 0.22, 5.42), (0.40, 0.56, 5.46), (0.0, 0.68, 5.46)]
    ring += [(-x, y, z) for x, y, z in ring[-2::-1]]
    sweep(fox, "hood", ring, [(0, .045), (.10, .085), (.25, .135), (.5, .22), (.75, .135), (.90, .085), (1, .045)],
          lambda u, w: mix(np.tile(J * 0.94, (len(u), 1)), C, step(np.cos(w - 1.2) - 0.985, 0.004) * 0), flat=0.85)
    collar(fox, "tee_neck", [(5.24, .43), (5.38, .41), (5.42, .37)], 0.0, K, rib=0.004)
    for s in (1, -1):
        line(fox, "cord", [(s * 0.17, 4.98), (s * 0.20, 4.80), (s * 0.185, 4.55), (s * 0.20, 4.36 - 0.05 * s)], 0.135, 0.020, "gloss")
        line(fox, "cord_tip", [(s * 0.20, 4.36 - 0.05 * s), (s * 0.202, 4.27 - 0.05 * s)], 0.135, 0.025, "p_case")
    # </> badge
    x0, z0, q = 0.50, 4.55, 0.055
    for nm, pts in (("lt", [(x0 - .09, z0 + q), (x0 - .145, z0), (x0 - .09, z0 - q)]), ("sl", [(x0 + .022, z0 + q * 1.2), (x0 - .022, z0 - q * 1.2)]),
                    ("gt", [(x0 + .09, z0 + q), (x0 + .145, z0), (x0 + .09, z0 - q)])):
        line(fox, "code_" + nm, pts, 0.118, 0.013, "gloss")

    def arm(u, a):
        c = mix(np.tile(J, (len(u), 1)), K, step(u - 0.46))
        return mix(c, C, step(0.013 - np.abs(u - 0.46), 0.004))
    return sleeve(arm, K * 0.9, "band")


def cardigan(fox):
    J, K = fm.lin(fm.LOOK.jacket), fm.lin(fm.LOOK.knit)
    gap = lambda z: float(np.interp(z, [2.6, 3.55, 4.0, 4.6, 5.1, 5.36], [0.045, 0.045, 0.10, 0.27, 0.40, 0.44]))

    def cable(c, z, t):
        lane = (t * 5.2) % 1 - 0.5
        rope = np.abs(lane - 0.16 * np.sin(z * 26))
        rope2 = np.abs(lane + 0.16 * np.sin(z * 26))
        return c * (1.0 - 0.30 * step(0.055 - np.minimum(rope, rope2), 0.03) - 0.18 * step(0.03 - np.abs(np.abs(lane) - 0.36), 0.02))[:, None]
    cloth(fox, "cardigan", ZS, gap, 0.03, lambda x, z, t: ribs(cable(np.tile(J, (len(x), 1)), z, t), z, t, 2.82), n=420)

    def dots(x, z, t):
        a, b = (t * 11) % 1 - 0.5, (z * 11 + 0.5 * (np.floor(t * 11) % 2)) % 1 - 0.5
        return mix(np.tile(K, (len(x), 1)), J, step(0.13 - np.hypot(a, b), 0.05) * 0.75)
    cloth(fox, "blouse", np.linspace(2.75, 5.38, 200), None, -0.06, dots, thick=0.02, n=420)
    for s in (1, -1):
        rows = [(z, s * gap(z), s * (gap(z) + 0.095), 0) for z in np.linspace(2.62, 5.22, 50)]
        fox.tag("chest", fm.patch(fox, "band", rows, 0.075, "accent2", 0.035))
        for z in (2.95, 3.40) if s < 0 else ():
            fox.tag("chest", fm.disc(fox, "button", on_chest(s * (gap(z) + 0.047), z, 0.10), (0, -1, 0), 0.042, "p_white", 0.03))
    # Peter Pan collar: two rounded flaps over the cardigan
    n = 70
    for s in (1, -1):
        v = []
        t = np.linspace(0.05, math.pi, n)
        fall = np.where(t < 0.62, 0.40 * np.sqrt(np.clip(1 - ((t - 0.62) / 0.60) ** 2, 0, 1)), 0.40 - 0.24 * fm.smoothstep(0.62, 1.9, t))
        for k in np.linspace(0, 1, 14):
            z = 5.42 - fall * k
            v.append(fm.torso(s * t, z, 0.105 - 0.03 * (1 - k), by_x=False))
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(13) for j in range(n - 1)]
        o = fox.mesh("peterpan", np.concatenate(v), f, "p_white")
        m = o.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = 0.035, 0
        fox.tag("chest", o)
    collar(fox, "neckband", [(5.36, .43), (5.47, .405), (5.49, .37)], 0.0, K)
    # Ribbon bow
    y = on_chest(0.0, 5.12, 0.17)[1]
    sat = lambda u, w: np.tile(fm.lin(fm.LOOK.accent), (len(u), 1)) * (0.93 + 0.10 * np.cos(3 * w))[:, None]
    for s in (1, -1):
        sweep(fox, "bow_loop", [(s * .02, y, 5.12), (s * .14, y - .05, 5.21), (s * .28, y - .02, 5.20), (s * .29, y + .02, 5.09), (s * .15, y, 5.06), (s * .02, y, 5.10)],
              [(0, .035), (.2, .062), (.5, .070), (.8, .062), (1, .035)], sat, 0.45, "satin")
        tail = [(s * .015, y - .02, 5.09), (s * .06, y - .03, 4.96), (s * .12, on_chest(.12, 4.80, .13)[1], 4.80), (s * .15, on_chest(.15, 4.66, .12)[1], 4.66)]
        sweep(fox, "bow_tail", tail, [(0, .035), (1, .062)], sat, 0.25, "satin")
    fox.tag("chest", fm.sculpt(fox, "bow_knot", lambda p: sdf.ellipsoid(p, (0, y - .05, 5.11), (.055, .05, .062)), (-.1, y - .15, 5.0), (.1, y + .05, 5.22), 0.012, "gloss"))
    # Pocket with a pencil and a pen
    fox.tag("chest", fm.patch(fox, "pocket", [(z, .46, .78, 0) for z in np.linspace(3.86, 4.22, 8)], 0.085, "accent2", 0.035))
    for x, mat, tip, h in ((0.56, "gloss", "dark", 4.46), (0.66, "p_blue", "p_blue", 4.40)):
        line(fox, "pen", [(x, 4.0), (x + .01, h)], 0.115, 0.024, mat)
        line(fox, "pen_tip", [(x + .01, h), (x + .012, h + .055)], 0.115, 0.016, tip)
    return sleeve(lambda u, a: cable(np.tile(J, (len(u), 1)), u * 2.0, a * 0.75), J * 0.86, "none")


def baba(fox):
    J = fm.lin(fm.LOOK.jacket)
    fold = lambda t, z: 0.03 + 0.05 * fm.smoothstep(3.2, 2.35, z) + 0.010 * np.sin(t * 7) * fm.smoothstep(3.6, 2.5, z)
    cloth(fox, "baba", np.linspace(2.36, 5.38, 90), None, fold, plain(J), mat="satin_soft", thick=0.035)
    line(fox, "placket", [(0.075, z) for z in np.linspace(2.40, 5.30, 60)], 0.066, 0.009, "seam")
    line(fox, "placket", [(-0.075, z) for z in np.linspace(2.40, 5.30, 60)], 0.066, 0.009, "seam")
    for z in (2.95, 3.35, 3.75, 4.15, 4.55):
        fox.tag("chest", fm.disc(fox, "button", on_chest(0, z, 0.072), (0, -1, 0), 0.038, "pin", 0.03))
    for s in (1, -1):
        rows = [(z, s * .20, s * .74, 0) for z in np.linspace(2.62, 3.26, 10)]
        fox.tag("chest", fm.patch(fox, "pocket", rows, 0.092, "navy", 0.03, 22))
        line(fox, "pocket_hem", [(s * x, 3.21) for x in np.linspace(.21, .73, 20)], 0.115, 0.009, "seam")
    collar(fox, "neckline", [(5.34, .465), (5.40, .43), (5.41, .40)], 0.0, J * 1.3)
    fm.build_scarf(fox)
    return sleeve(lambda u, a: np.tile(J, (len(u), 1)), J, "none", "satin_soft")


def track(fox):
    J, K, A, N = fm.lin(fm.LOOK.jacket), fm.lin(fm.LOOK.knit), fm.lin(fm.LOOK.accent), fm.lin("#11263A")
    gap = lambda z: float(np.interp(z, [2.6, 4.15, 4.7, 5.36], [0, 0, 0.13, 0.27]))

    def paint(x, z, t):
        e = 4.38 + 0.42 * np.abs(x)                       # chevron across the chest
        c = mix(np.tile(J, (len(x), 1)), N, step(z - e))
        c = mix(c, K, step(0.050 - np.abs(z - e + 0.02)))
        c = mix(c, A, step(0.022 - np.abs(z - e + 0.115)))
        c = mix(c, N, step(np.abs(t) - 1.32, 0.02) * step(1.82 - np.abs(t), 0.02) * step(4.1 - z))
        return ribs(c, z, t, 2.78)
    cloth(fox, "track_jacket", ZS, gap, 0.035, paint, mat="nylon")
    cloth(fox, "tee", np.linspace(4.0, 5.36, 40), None, -0.06, plain(K), thick=0.02)
    collar(fox, "tee_neck", [(5.34, .41), (5.42, .39), (5.44, .36)], 0.0, K * 0.92, rib=0.004)
    collar(fox, "stand_collar", [(5.18, .53), (5.30, .50), (5.42, .505), (5.54, .525), (5.60, .53)], 0.52, N, "nylon", stripe=K, tilt=0.05)
    for s in (1, -1):
        line(fox, "zip", [(s * (gap(z) + .008), z) for z in np.linspace(2.66, 5.18, 60)], 0.082, 0.011, "p_case")
    line(fox, "zip_pull", [(0, 4.16), (0.0, 4.02)], 0.105, 0.022, "p_case")
    for s in (1, -1):                                     # whistle on a cord
        line(fox, "lanyard", [(s * x, z) for x, z in ((.33, 5.24), (.27, 4.9), (.16, 4.4), (.04, 3.98))], 0.10, 0.017, "gloss")
    y = on_chest(0, 3.86, 0.17)[1]
    body = lambda p: sdf.union(np.maximum(np.hypot(p[..., 0] - .02, p[..., 2] - 3.82) - 0.105, np.abs(p[..., 1] - y) - 0.055),
                               np.max([np.abs(p[..., 0] + .10) - .11, np.abs(p[..., 2] - 3.885) - .038, np.abs(p[..., 1] - y) - .045], 0), 0.012)
    hole = lambda p: np.maximum(np.max([np.abs(p[..., 0] + .035) - .028, np.abs(p[..., 2] - 3.93) - .05], 0), np.abs(p[..., 1] - y) - .04)
    fox.tag("chest", fm.sculpt(fox, "whistle", lambda p: sdf.cut(body(p), hole(p), 0.008), (-.28, y - .12, 3.66), (.2, y + .12, 4.02), 0.009, "gold"))

    def arm(u, a):
        c = mix(np.tile(J, (len(u), 1)), N, step(0.10 - u))
        for k in (-0.40, 0.0, 0.40):
            c = mix(c, K, step(0.10 - np.abs(a - k), 0.02) * step(u - 0.10, 0.004))
        return c
    return sleeve(arm, N, "band", "nylon")


def trench(fox):
    J, K, A = fm.lin(fm.LOOK.jacket), fm.lin(fm.LOOK.knit), fm.lin(fm.LOOK.accent)
    gap = lambda z: float(np.interp(z, [1.5, 2.6, 2.9, 4.22, 4.7, 5.36], [0.16, 0.05, 0, 0, 0.17, 0.31]))
    flare = lambda t, z: 0.045 + 0.34 * fm.smoothstep(3.3, 1.4, z) + 0.035 * np.sin(t * 9) * fm.smoothstep(3.2, 1.9, z) - 0.045 * math.exp(-((z - 3.42) / 0.16) ** 2)
    cloth(fox, "trench", np.linspace(1.50, 5.36, 120), gap, flare, plain(J), mat="gabardine", thick=0.05)
    cloth(fox, "top", np.linspace(3.9, 5.30, 40), None, -0.06, plain(K), thick=0.02)
    off = 0.075
    # Wide notched lapels, storm flap
    for s in (1, -1):
        zz = np.linspace(4.18, 5.22, 40)
        ow = np.interp(zz, [4.18, 4.40, 4.78, 4.83, 4.86, 4.96, 5.22], [0.03, 0.24, 0.44, 0.45, 0.30, 0.36, 0.26])
        rows = [(z, s * (gap(z) - 0.015), s * (gap(z) - 0.015 + w), 0.02) for z, w in zip(zz, ow)]
        fox.tag("chest", fm.patch(fox, "lapel", rows, off + 0.03, "lapel", 0.035, 18))
        for z, o in ((4.02, .10), (3.68, .10), (3.02, .115)):
            fox.tag("chest", fm.disc(fox, "button", on_chest(s * 0.24, z, o), (0.2 * s, -1, 0), 0.058, "tortoise", 0.04))
    rows = [(z, -.96 + .08 * abs(z - 4.6), -.52 - .10 * (z - 4.4), 0) for z in np.linspace(4.36, 4.86, 12)]
    fox.tag("chest", fm.patch(fox, "storm_flap", rows, off + 0.012, "navy", 0.03))
    collar(fox, "coat_collar", [(5.24, .55), (5.42, .525), (5.53, .545), (5.50, .63), (5.34, .72), (5.22, .77)], 0.75, J * 0.95, "gabardine", tilt=0.08)
    # Belt, knotted to the side with a loose end
    cloth(fox, "belt", np.linspace(3.32, 3.52, 6), None, 0.075, plain(J * 0.72), mat="gabardine", thick=0.045)
    x0, y0 = 0.02, on_chest(0.02, 3.42, 0.15)[1]
    fox.tag("chest", fox.tube("buckle", [(x0 + a, y0, 3.42 + b) for a, b in ((-.10, -.13), (.10, -.13), (.10, .13), (-.10, .13))], 0.024, "tortoise", closed=True))
    end = [(0.13, 3.42), (0.24, 3.36), (0.30, 3.10), (0.28, 2.82)]
    sweep(fox, "belt_end", [on_chest(x, z, .15) for x, z in end], [(0, .085), (1, .085)], lambda u, w: np.tile(J * 0.72, (len(u), 1)), 0.22, "gabardine")
    satin_scarf(fox, A)
    return sleeve(lambda u, a: mix(np.tile(J, (len(u), 1)), J * 0.6, step(0.012 - np.abs(np.abs(u - 0.86) - 0.035), 0.004)), J * 0.9, "bangles", "gabardine")


def satin_scarf(fox, colour):
    """A small printed silk square, tied at the side of the neck."""
    cream, dark = fm.lin("#F8EBDD"), fm.lin("#4A1230")

    def silk(k):
        def paint(u, w):
            c = np.tile(colour, (len(u), 1))
            a, b = (u * 13 * k) % 1 - 0.5, (w / TAU * 5 + 0.5 * (np.floor(u * 13 * k) % 2)) % 1 - 0.5
            d = np.hypot(a, b)
            c = mix(c, cream, step(0.30 - d, 0.05))
            return mix(c, dark, step(0.13 - d, 0.05))
        return paint
    a = np.linspace(0.5, 0.5 + TAU, 14)
    ring = [(0.47 * math.sin(q), 0.03 - 0.47 * 0.95 * math.cos(q), 5.36 + 0.02 * math.sin(2 * q) + 0.05 * (1 - math.cos(q)) / 2) for q in a]
    sweep(fox, "silk", ring, [(0, .085), (.5, .10), (1, .085)], silk(1.6), 0.75, "satin", k=220, n=60)
    q = V(0.24, -0.44, 5.32)
    sweep(fox, "silk_knot", [q + V(-.07, -.03, .05), q + V(0, -.075, 0), q + V(.07, -.03, -.05)], [(0, .05), (.5, .09), (1, .05)], silk(0.2), 0.9, "satin", n=40)
    for s, end in ((1, (0.62, 4.94)), (-1, (0.14, 4.86))):
        e = on_chest(*end, 0.17)
        sweep(fox, "silk_tail", [q + V(.02 * s, -.05, -.02), (q + e) / 2 + V(.05 * s, -.07, .05), e], [(0, .045), (.55, .125), (.9, .10), (1, .01)], silk(0.45), 0.22, "satin", n=60)


def brocade(base, gold):
    """Woven motif: rounded clouds and small florets on a staggered grid. a: along the body, b: height."""
    def paint(a, b):
        q = 0.36
        row = np.floor(b / q)
        x, z = ((a / q + 0.5 * (row % 2)) % 1 - 0.5) * q, (b / q % 1 - 0.5) * q
        r, th = np.hypot(x, z), np.arctan2(z, x)
        big = (np.floor(a / q + 0.5 * (row % 2)) + row) % 2 < 1
        ring = lambda d, w=0.006: step(w - np.abs(d), 0.0035)
        flower = np.max([ring(r - 0.075 * (1 + 0.22 * np.cos(5 * th))), ring(r - 0.044 * (1 + 0.18 * np.cos(5 * th + math.pi)), 0.004), step(0.016 - r, 0.004)], 0)
        cloud = np.max([np.maximum(ring(np.hypot(x - cx, z - cz) - rr), ring(np.hypot(x - cx, z - cz) - rr * 0.45, 0.004)) for cx, cz, rr in ((-.055, -.01, .034), (0, .018, .044), (.055, -.01, .034))], 0)
        cloud = np.maximum(cloud, step(0.005 - np.abs(z + 0.048), 0.0035) * (np.abs(x) < 0.10))
        return mix(np.tile(base, (len(a), 1)), gold, np.where(big, flower, cloud) * 0.9)
    return paint


def aodai(fox):
    J, G = fm.lin(fm.LOOK.jacket), fm.lin("#D9A441")
    weave = brocade(J, G)
    slit = lambda t, z: 0.012 + 0.10 * fm.smoothstep(3.3, 1.5, z) * (0.35 + 0.65 * np.abs(np.cos(t))) + 0.012 * np.sin(t * 6) * fm.smoothstep(3.2, 2.0, z)
    cloth(fox, "aodai", np.linspace(1.50, 5.40, 420), None, slit, lambda x, z, t: weave(t * 0.72, z), mat="silk", thick=0.03, n=560)
    collar(fox, "high_collar", [(5.30, .435), (5.44, .415), (5.58, .425), (5.66, .435), (5.66, .41)], 0.13, J * 0.9, "silk", tilt=0.03)
    edge = [(0.435 * math.sin(a), 0.03 - 0.435 * .95 * math.cos(a), 5.665 + .015 * (1 - math.cos(a))) for a in np.linspace(.13, TAU - .13, 90)]
    fox.tag("chest", fox.tube("collar_edge", edge, 0.014, "gold"))
    # The traditional closure: from the throat across to the right shoulder seam, then down the side
    path = fm.spline([(-0.02, 5.30), (-0.14, 5.12), (-0.40, 4.95), (-0.66, 4.70), (-0.80, 4.35), (-0.78, 3.95), (-0.72, 3.5)], 80)
    line(fox, "closure", path, 0.050, 0.013, "gold")
    for k in (2, 20, 38, 54, 72):
        x, z = path[k]
        fox.tag("chest", fm.disc(fox, "knot_button", on_chest(x, z, 0.055), (x * .6, -1, 0), 0.042, "gold", 0.05))
    return sleeve(lambda u, a: weave(a * 0.27, u * 1.95), J * 0.9, "bangles", "silk")


def dress(fox):
    """Build the garment on the torso and the skin-tight extras at the wrists. Returns the sleeve recipe."""
    L = fm.LOOK
    m = fm.material
    fox.mat |= {
        "cloth": m("cloth", rough=0.88, attr="Col", sheen=0.35, fabric=0.10), "satin_soft": m("satin_soft", rough=0.52, attr="Col", sheen=0.3, coat=0.05),
        "satin": m("satin", rough=0.30, attr="Col", coat=0.25), "silk": m("silk", rough=0.38, attr="Col", sheen=0.3, coat=0.12),
        "nylon": m("nylon", rough=0.42, attr="Col", coat=0.12), "gabardine": m("gabardine", rough=0.72, attr="Col", sheen=0.15, fabric=0.05),
        "gold": m("gold", fm.lin("#E8B04A"), 0.24, metal=0.85, coat=0.3), "tortoise": m("tortoise", fm.lin("#4A2414"), 0.2, coat=0.7),
        "seam": m("seam", fm.lin(L.jacket) * 0.45, 0.8), "lapel": m("lapel", fm.lin(L.jacket) * 0.93, 0.70, sheen=0.15, fabric=0.05),
        "accent2": m("accent2", fm.lin(L.jacket) * 0.82, 0.9, sheen=0.3, fabric=0.12), "p_white": m("p_white", fm.lin("#FBF7EF"), 0.7, sheen=0.2),
        "p_blue": m("p_blue", fm.lin("#3B6FD6"), 0.35, coat=0.4),
    }
    return globals()[L.outfit](fox)
