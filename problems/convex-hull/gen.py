from math import atan2, gcd

import numpy as np

MAX_PIXELS = 200_000
SIDE = 2048


def dots(h, w, pts):
    m = np.zeros((h, w), bool)
    for x, y in pts:
        m[y, x] = True
    return m


def disc(h, w, cx, cy, r, r_in=0.0):
    y, x = np.mgrid[0:h, 0:w]
    d2 = (x - cx) ** 2 + (y - cy) ** 2
    return (d2 <= r * r) & (d2 >= r_in * r_in)


def star(h, w, cx, cy, r_out, r_in, tips, phase):
    y, x = np.mgrid[0:h, 0:w]
    dx, dy = x - cx, y - cy
    a = np.pi / tips
    t = (np.arctan2(dy, dx) - phase) % (2 * a)
    phi = np.minimum(t, 2 * a - t)  # angle to the nearest tip
    edge = r_out * r_in * np.sin(a) / (r_in * np.sin(a - phi) + r_out * np.sin(phi))
    return np.hypot(dx, dy) <= edge


def box(h, w, cx, cy, a, b, theta):
    y, x = np.mgrid[0:h, 0:w]
    dx, dy = x - cx, y - cy
    u = dx * np.cos(theta) + dy * np.sin(theta)
    v = -dx * np.sin(theta) + dy * np.cos(theta)
    return (np.abs(u) <= a) & (np.abs(v) <= b)


def blobs(rng, h, w, density, smooth):
    noise = rng.normal(0, 1, (h, w))
    for _ in range(smooth):
        noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5
    return noise > np.quantile(noise, 1 - density)


def speckle(rng, h, w, n, inside=None):
    """n random pixels, all of them where `inside` is true."""
    flat = np.arange(h * w) if inside is None else np.flatnonzero(inside)
    m = np.zeros(h * w, bool)
    m[rng.choice(flat, n, replace=False)] = True
    return m.reshape(h, w)


def many_corners(reach):
    """The convex polygon whose edges are all the primitive vectors (dx, dy) of length at most
    `reach`, in order of angle: as many vertices as fit, none of them on an edge of the others."""
    vecs = [(dx, dy) for dx in range(-reach, reach + 1) for dy in range(-reach, reach + 1)
            if gcd(abs(dx), abs(dy)) == 1 and dx * dx + dy * dy <= reach * reach]
    vecs.sort(key=lambda v: atan2(v[1], v[0]))
    pts = np.cumsum(vecs, axis=0)
    return pts - pts.min(0)


def tests():
    rng = np.random.default_rng(57)
    # the statement's example, then a star and a disc: the samples
    t = [
        {"mask": np.array([[0, 1, 1, 0, 0], [1, 1, 1, 1, 0], [0, 1, 1, 1, 1], [0, 0, 1, 0, 0]], bool)},
        {"mask": star(64, 64, 31, 33, 29, 11, 5, 0.3)},
        {"mask": disc(48, 48, 23, 24, 14)},
    ]

    # degenerate hulls: a point, a segment
    t += [
        {"mask": np.ones((1, 1), bool)},
        {"mask": dots(5, 7, [(4, 3)])},
        {"mask": dots(4, 6, [(1, 3), (4, 0)])},
        {"mask": np.ones((1, 9), bool)},
        {"mask": np.ones((7, 1), bool)},
        {"mask": np.eye(6, dtype=bool)},
        {"mask": np.eye(8, dtype=bool)[::-1]},
        {"mask": dots(6, 12, [(1, 0), (3, 1), (5, 2), (11, 5)])},
        {"mask": dots(9, 4, [(3, 0), (2, 3), (1, 6)])},
    ]

    # edges full of collinear pixels, ties for the leftmost pixel
    t += [
        {"mask": np.ones((4, 6), bool)},
        {"mask": np.ones((2, 2), bool)},
        {"mask": np.tri(7, dtype=bool)},
        {"mask": np.tri(7, dtype=bool)[::-1, ::-1]},
        {"mask": dots(5, 5, [(0, 2), (2, 0), (4, 2), (2, 4), (1, 1), (3, 3), (2, 2)])},
        {"mask": dots(7, 7, [(0, 1), (0, 5), (3, 0), (3, 6), (6, 1), (6, 3), (6, 5), (3, 3)])},
        {"mask": box(40, 50, 24, 19, 16, 9, 0.5)},
    ]

    # turns that are real but tiny: long edges whose cross product is 1
    wide = dots(3, SIDE, [(0, 0), (1023, 1), (2047, 2)])
    lens = dots(3, SIDE, [(0, 0), (1023, 1), (1024, 1), (2047, 2)])
    diag = dots(SIDE, SIDE, [(0, 0), (1023, 1022), (2047, 2045), (1022, 1023), (2045, 2047)])
    t += [
        {"mask": wide},
        {"mask": wide[:, ::-1]},
        {"mask": lens},
        {"mask": lens[::-1]},
        {"mask": np.ascontiguousarray(wide.T)},
        {"mask": np.ascontiguousarray(lens.T)},
        {"mask": dots(5, SIDE, [(0, 4), (700, 2), (1500, 1), (2047, 1), (3, 0), (1200, 0), (2040, 0)])},
        {"mask": diag},
        {"mask": diag[:, ::-1]},
    ]

    # random pixels: small grids are full of collinear triples
    for h, w, p in [(2, 2, 0.6), (3, 3, 0.7), (2, 9, 0.5), (5, 4, 0.4), (6, 6, 0.3), (8, 8, 0.8), (12, 10, 0.15), (16, 16, 0.5)]:
        m = rng.random((h, w)) < p
        m[rng.integers(h), rng.integers(w)] = True
        t.append({"mask": m})

    # shapes
    t += [
        {"mask": blobs(rng, 60, 80, 0.3, 3)},
        {"mask": star(200, 240, 118.3, 97.6, 90, 30, 7, 1.1)},
        {"mask": box(300, 300, 150, 140, 120, 40, -0.9)},
        {"mask": blobs(rng, 256, 200, 0.4, 4)},
        {"mask": disc(160, 160, 80.4, 79.7, 60, 55)},
    ]

    # large: the round ones have hundreds of hull vertices
    y, x = np.mgrid[0:SIDE, 0:SIDE]
    polygon = many_corners(17)
    centre = polygon.mean(0)
    core = (x - centre[0]) ** 2 + (y - centre[1]) ** 2 <= 900**2
    t += [
        {"mask": disc(SIDE, SIDE, 1023.5, 1023.5, 1020, 990)},
        {"mask": disc(640, 640, 322, 316, 250)},
        {"mask": star(1000, 1000, 498, 503, 400, 160, 5, 0.2)},
        {"mask": speckle(rng, SIDE, SIDE, MAX_PIXELS)},
        {"mask": dots(SIDE, SIDE, polygon) | speckle(rng, SIDE, SIDE, MAX_PIXELS - len(polygon), core)},
    ]
    return t
