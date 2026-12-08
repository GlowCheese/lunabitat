import numpy as np


def row_distance(mask, far):
    w = mask.shape[1]
    x = np.arange(w)
    left = np.maximum.accumulate(np.where(mask, -far, x), axis=1)
    right = np.minimum.accumulate(np.where(mask, 2 * far, x)[:, ::-1], axis=1)[:, ::-1]
    return np.minimum(np.minimum(x - left, right - x), far)


def solve(mask):
    # the right two passes, but the column pass tries every other row for each pixel: O(H² W)
    h, w = mask.shape
    g = row_distance(mask, h + w)
    f = g * g
    out = f.copy()
    for d in range(1, h):
        if d * d >= out.max():
            break  # no row this far can improve any pixel
        out[d:] = np.minimum(out[d:], f[:-d] + d * d)
        out[:-d] = np.minimum(out[:-d], f[d:] + d * d)
    return out
