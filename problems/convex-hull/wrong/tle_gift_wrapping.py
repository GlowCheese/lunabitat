import numpy as np


def solve(mask):
    # Jarvis march: from each hull vertex, scan every pixel for the next one. Right, but
    # O(N * K): too slow for a large round shape, whose hull has hundreds of vertices.
    y, x = np.nonzero(mask)
    pts = list(zip(x.tolist(), y.tolist()))
    start = min(pts)
    hull = [start]
    while True:
        ax, ay = hull[-1]
        bx, by = ax, ay
        for px, py in pts:
            if bx == ax and by == ay:
                bx, by = px, py
                continue
            cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
            if cross > 0 or (cross == 0 and (px - ax) ** 2 + (py - ay) ** 2 > (bx - ax) ** 2 + (by - ay) ** 2):
                bx, by = px, py
        if (bx, by) == start or (bx, by) == (ax, ay):
            break
        hull.append((bx, by))
    return np.array(hull)
