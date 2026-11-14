import numpy as np


def solve(image, r):
    h, w = image.shape
    p = np.pad(image, r, mode="edge")
    out = np.empty((h, w))
    for y in range(h):
        for x in range(w):
            out[y, x] = np.median(p[y : y + 2 * r + 1, x : x + 2 * r + 1])
    return out
