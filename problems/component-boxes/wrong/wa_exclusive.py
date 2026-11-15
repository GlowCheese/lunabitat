import numpy as np


def solve(labels):
    k = int(labels.max())
    ys, xs = np.nonzero(labels)
    ids = labels[ys, xs] - 1
    big = np.iinfo(np.int64).max
    x0 = np.full(k, big)
    y0 = np.full(k, big)
    x1 = np.full(k, -1)
    y1 = np.full(k, -1)
    np.minimum.at(x0, ids, xs)
    np.minimum.at(y0, ids, ys)
    np.maximum.at(x1, ids, xs)
    np.maximum.at(y1, ids, ys)
    return np.stack([x0, y0, x1 + 1, y1 + 1], axis=1)
