import numpy as np


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def chain(points):
    hull = []
    for p in points:
        # the textbook rule, "keep left turns" (positive cross product): counter-clockwise
        # when y points up, which is clockwise on screen
        while len(hull) >= 2 and turn(hull[-2], hull[-1], p) <= 0:
            hull.pop()
        hull.append(p)
    return hull


def solve(mask):
    y, x = np.nonzero(mask)
    pts = sorted(zip(x.tolist(), y.tolist()))
    if len(pts) == 1:
        return np.array(pts)
    return np.array(chain(pts)[:-1] + chain(pts[::-1])[:-1])
