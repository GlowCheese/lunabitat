import numpy as np


def solve(masks):
    out = []
    for m in masks:
        y, x = np.nonzero(m)
        cx, cy = x.mean(), y.mean()
        r2 = ((x - cx) ** 2 + (y - cy) ** 2).max()
        fill = len(x) / (np.pi * r2)
        out.append(0 if fill > 0.82 else 1 if fill > 0.52 else 2)
    return np.array(out)
