import numpy as np


def solve(x, k, s):
    h, w = x.shape
    oh, ow = (h - k) // s + 1, (w - k) // s + 1
    out = np.zeros((oh, ow))
    for dy in range(k):
        for dx in range(k):
            out += x[dy : dy + s * (oh - 1) + 1 : s, dx : dx + s * (ow - 1) + 1 : s] / (k * k)
    return out
