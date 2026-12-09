import numpy as np


def row_distance(mask, far):
    w = mask.shape[1]
    x = np.arange(w)
    left = np.maximum.accumulate(np.where(mask, -far, x), axis=1)
    right = np.minimum.accumulate(np.where(mask, 2 * far, x)[:, ::-1], axis=1)[:, ::-1]
    return np.minimum(np.minimum(x - left, right - x), far)


def solve(mask):
    # the smaller of the two 1D distances: only sees background in the pixel's own row or column
    far = sum(mask.shape)
    d = np.minimum(row_distance(mask, far), row_distance(mask.T, far).T)
    return d * d
