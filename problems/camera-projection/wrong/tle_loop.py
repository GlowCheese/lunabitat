import numpy as np


def solve(points, K, R, t):
    out = np.empty((len(points), 2))
    for i, p in enumerate(points):
        q = K @ (R @ p + t)
        out[i] = q[:2] / q[2]
    return out
