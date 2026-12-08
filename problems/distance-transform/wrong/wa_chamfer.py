import numpy as np


def solve(mask):
    # 3-4 chamfer distance in two raster sweeps: a step costs 3, a diagonal step 4
    h, w = mask.shape
    far = 4 * (h + w)
    d = [[far] * (w + 2) for _ in range(h + 2)]
    for y, row in enumerate(mask.tolist()):
        for x, fg in enumerate(row):
            if not fg:
                d[y + 1][x + 1] = 0
    for y in range(1, h + 1):
        up, cur = d[y - 1], d[y]
        for x in range(1, w + 1):
            cur[x] = min(cur[x], cur[x - 1] + 3, up[x] + 3, up[x - 1] + 4, up[x + 1] + 4)
    for y in range(h, 0, -1):
        down, cur = d[y + 1], d[y]
        for x in range(w, 0, -1):
            cur[x] = min(cur[x], cur[x + 1] + 3, down[x] + 3, down[x - 1] + 4, down[x + 1] + 4)
    dist = np.array(d, dtype=np.float64)[1:-1, 1:-1] / 3
    return np.rint(dist * dist).astype(np.int64)
