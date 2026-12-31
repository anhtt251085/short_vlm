"""Signed distance shapes: smooth organic volumes blended with numpy, meshed with marching cubes."""

import numpy as np
from skimage import measure


def ellipsoid(p, c, r):
    q = p - np.asarray(c, np.float32)
    r = np.asarray(r, np.float32)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def cone(p, a, b, ra, rb):
    """Capsule from a to b whose radius goes from ra to rb."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    ab = b - a
    t = np.clip(((p - a) @ ab) / float(ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[..., None] * ab), axis=-1) - (ra + (rb - ra) * t)


def box(p, c, h, r=0.05):
    q = np.abs(p - np.asarray(c, np.float32)) - (np.asarray(h, np.float32) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(axis=-1), 0) - r


def union(d1, d2, k):
    h = np.clip(0.5 + 0.5 * (d2 - d1) / k, 0, 1)
    return d2 + (d1 - d2) * h - k * h * (1 - h)


def cut(d1, d2, k):
    """Smoothly remove shape d2 from d1."""
    return -union(-d1, d2, k)


def mesh(fn, lo, hi, step):
    lo, hi = np.asarray(lo, np.float32), np.asarray(hi, np.float32)
    axes = [np.arange(lo[i], hi[i] + step, step, dtype=np.float32) for i in range(3)]
    d = np.stack([fn(np.stack(np.meshgrid([x], axes[1], axes[2], indexing="ij"), -1)[0]) for x in axes[0]])
    v, f, _, _ = measure.marching_cubes(d, 0.0, spacing=(step,) * 3)
    return v + lo, f.copy()


def normals(fn, p, e=0.01):
    p = np.asarray(p, np.float32)
    g = np.stack([fn(p + d) - fn(p - d) for d in np.eye(3, dtype=np.float32) * e], -1)
    return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)


def front(fn, x, z, y0=-1.6, steps=60):
    """Walk from the front (-Y) until the surface is hit. Returns the y value."""
    y = y0
    for _ in range(steps):
        d = float(fn(np.array([[x, y, z]], np.float32))[0])
        y += d * 0.8
        if abs(d) < 1e-3:
            break
    return y


def front_many(fn, x, z, y0=-1.75, steps=50):
    """`front` for many (x, z) pairs at once."""
    x, z = np.asarray(x, np.float32), np.asarray(z, np.float32)
    y = np.full(x.shape, y0, np.float32)
    for _ in range(steps):
        y = y + 0.8 * fn(np.stack([x, y, z], -1))
    return y
