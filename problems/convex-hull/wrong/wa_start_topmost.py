import numpy as np


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def chain(points):
    hull = []
    for p in points:
        while len(hull) >= 2 and turn(hull[-2], hull[-1], p) >= 0:
            hull.pop()
        hull.append(p)
    return hull


def solve(mask):
    # np.nonzero lists pixels row by row, that is sorted by y then x, and they are used as they
    # come: the sweep runs top to bottom, and the hull (right, and counter-clockwise) starts at
    # the topmost pixel instead of the leftmost
    y, x = np.nonzero(mask)
    pts = list(zip(x.tolist(), y.tolist()))
    if len(pts) == 1:
        return np.array(pts)
    return np.array(chain(pts)[:-1] + chain(pts[::-1])[:-1])
