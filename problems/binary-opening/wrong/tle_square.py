import numpy as np


def run(mask, r, op, fill):
    h, w = mask.shape
    p = np.pad(mask, r, constant_values=fill)
    out = p[0:h, 0:w].copy()
    for i in range(2 * r + 1):
        for j in range(2 * r + 1):
            out = op(out, p[i : i + h, j : j + w])
    return out


def solve(mask, r):
    return run(run(mask, r, np.logical_and, True), r, np.logical_or, False)
