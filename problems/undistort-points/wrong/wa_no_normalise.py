import numpy as np


def solve(points, K, dist):
    # a converged iteration, but on pixel coordinates: the model is defined on (u - cx) / fx
    k1, k2, p1, p2, k3 = dist
    xd, yd = points[:, 0], points[:, 1]
    x, y = xd, yd
    with np.errstate(all="ignore"):
        for _ in range(100):
            r2 = x * x + y * y
            radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
            x, y = (xd - 2 * p1 * x * y - p2 * (r2 + 2 * x * x)) / radial, (yd - p1 * (r2 + 2 * y * y) - 2 * p2 * x * y) / radial
    return np.stack([x, y], axis=1)
