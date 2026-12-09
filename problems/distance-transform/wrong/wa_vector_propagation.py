import numpy as np


def solve(mask):
    # Each pixel takes the nearest background pixel known to one of its 8 neighbours, in two raster
    # sweeps (Danielsson's 8SED). Almost exact: it misses a background pixel whose region of
    # nearest pixels is not connected through neighbours.
    h, w = mask.shape
    far = h + w
    m = mask.tolist()
    dy = [[far if m[y][x] else 0 for x in range(w)] for y in range(h)]
    dx = [[far if m[y][x] else 0 for x in range(w)] for y in range(h)]

    def take(y, x, oy, ox):
        ny, nx = y + oy, x + ox
        if 0 <= ny < h and 0 <= nx < w:
            cy, cx = dy[ny][nx] + abs(oy), dx[ny][nx] + abs(ox)
            if cy * cy + cx * cx < dy[y][x] ** 2 + dx[y][x] ** 2:
                dy[y][x], dx[y][x] = cy, cx

    for y in range(h):
        for x in range(w):
            for oy, ox in ((-1, -1), (-1, 0), (-1, 1), (0, -1)):
                take(y, x, oy, ox)
        for x in range(w - 1, -1, -1):
            take(y, x, 0, 1)
    for y in range(h - 1, -1, -1):
        for x in range(w - 1, -1, -1):
            for oy, ox in ((1, 1), (1, 0), (1, -1), (0, 1)):
                take(y, x, oy, ox)
        for x in range(w):
            take(y, x, 0, -1)
    a = np.array(dy, dtype=np.int64)
    b = np.array(dx, dtype=np.int64)
    return np.minimum(a * a + b * b, h * h + w * w)
