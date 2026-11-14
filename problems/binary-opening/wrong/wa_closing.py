import numpy as np


def run(mask, r, op, fill):
    h, w = mask.shape
    p = np.pad(mask, ((0, 0), (r, r)), constant_values=fill)
    out = p[:, 0:w].copy()
    for i in range(1, 2 * r + 1):
        out = op(out, p[:, i : i + w])
    p = np.pad(out, ((r, r), (0, 0)), constant_values=fill)
    out = p[0:h].copy()
    for i in range(1, 2 * r + 1):
        out = op(out, p[i : i + h])
    return out


def solve(mask, r):
    dilated = run(mask, r, np.logical_or, False)
    return run(dilated, r, np.logical_and, True)
