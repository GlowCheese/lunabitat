import numpy as np


def solve(masks):
    out = []
    for m in masks:
        y, x = np.nonzero(m)
        fill = len(x) / ((x.max() - x.min() + 1) * (y.max() - y.min() + 1))
        out.append(1 if fill > 0.9 else 0 if fill > 0.6 else 2)
    return np.array(out)
