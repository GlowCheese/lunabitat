import numpy as np


def nearest_1d(d, far):
    """Along axis 1: min over x' of d[y, x'] + |x - x'| (two sweeps)."""
    w = d.shape[1]
    x = np.arange(w)
    left = np.minimum.accumulate(d - x, axis=1) + x
    right = np.minimum.accumulate((d + x)[:, ::-1], axis=1)[:, ::-1] - x
    return np.minimum(np.minimum(left, right), far)


def solve(mask):
    # the L1 mistake: the same 1D distance pass along rows, then along columns, so the row and
    # column distances add up as |dy| + |dx| (city block) instead of dy² + dx²
    h, w = mask.shape
    far = h + w
    d = nearest_1d(np.where(mask, far, 0), far)
    d = nearest_1d(d.T, far).T
    return d * d
