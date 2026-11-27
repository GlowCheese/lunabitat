import numpy as np

R = 4


def solve(left, right, max_disparity):
    """The same cost as the reference, one pixel and one disparity at a time."""
    h, w = left.shape
    disparity = np.zeros((h, w), dtype=np.int64)
    for y in range(h):
        y0, y1 = max(0, y - R), min(h, y + R + 1)
        for x in range(w):
            best = np.inf
            for d in range(min(max_disparity, x) + 1):
                x0, x1 = max(d, x - R), min(w, x + R + 1)
                diff = left[y0:y1, x0:x1] - right[y0:y1, x0 - d : x1 - d]
                cost = (diff * diff).mean() - diff.mean() ** 2
                if cost < best:
                    best, disparity[y, x] = cost, d
    return disparity
