import numpy as np


def solve(x, k, s):
    h, w = x.shape
    oh, ow = (h - k) // s + 1, (w - k) // s + 1
    out = np.empty((oh, ow))
    for i in range(oh):
        for j in range(ow):
            out[i, j] = x[i * s : i * s + k, j * s : j * s + k].max()
    return out
