import numpy as np


def turn(a, b, c):
    """Cross product of a->b and b->c. With y pointing down it is negative for a counter-clockwise
    turn on screen, positive for a clockwise one, zero when the three points are on one line."""
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def chain(points):
    """One sweep of Andrew's monotone chain over sorted points: the half of the hull they walk
    along while turning counter-clockwise on screen."""
    hull = []
    for p in points:
        while len(hull) >= 2 and turn(hull[-2], hull[-1], p) >= 0:
            hull.pop()  # the last point is inside the hull, or on the edge towards p
        hull.append(p)
    return hull


def solve(mask):
    y, x = np.nonzero(mask)
    pts = sorted(zip(x.tolist(), y.tolist()))  # by x, ties by y
    if len(pts) == 1:
        return np.array(pts)
    bottom = chain(pts)  # left to right along the bottom
    top = chain(pts[::-1])  # and back along the top
    return np.array(bottom[:-1] + top[:-1])  # each chain ends where the other starts
