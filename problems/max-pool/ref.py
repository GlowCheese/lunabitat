import numpy as np


def solve(x, k, s):
    h, w = x.shape
    oh, ow = (h - k) // s + 1, (w - k) // s + 1
    out = np.full((oh, ow), -np.inf)
    for dy in range(k):
        for dx in range(k):
            np.maximum(out, x[dy : dy + s * (oh - 1) + 1 : s, dx : dx + s * (ow - 1) + 1 : s], out=out)
    return out
