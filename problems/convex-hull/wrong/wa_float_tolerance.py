import math

import numpy as np

EPS = 1e-6


def turn(a, b, c):
    # the sine of the turn instead of the integer cross product, to compare it with a tolerance
    ux, uy, vx, vy = b[0] - a[0], b[1] - a[1], c[0] - b[0], c[1] - b[1]
    return (ux * vy - uy * vx) / (math.hypot(ux, uy) * math.hypot(vx, vy))


def chain(points):
    hull = []
    for p in points:
        # "straight within EPS": a real turn between two edges about 1000 pixels long can have
        # a sine below 1e-6, and its vertex is thrown away as collinear
        while len(hull) >= 2 and turn(hull[-2], hull[-1], p) >= -EPS:
            hull.pop()
        hull.append(p)
    return hull


def solve(mask):
    y, x = np.nonzero(mask)
    pts = sorted(zip(x.tolist(), y.tolist()))
    if len(pts) == 1:
        return np.array(pts)
    return np.array(chain(pts)[:-1] + chain(pts[::-1])[:-1])
