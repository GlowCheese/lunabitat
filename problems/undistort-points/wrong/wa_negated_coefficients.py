import numpy as np


def solve(points, K, dist):
    # "to undo the distortion, distort with the opposite coefficients": right only to first order
    k1, k2, p1, p2, k3 = -np.asarray(dist)
    fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
    x = (points[:, 0] - cx) / fx
    y = (points[:, 1] - cy) / fy
    r2 = x * x + y * y
    radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
    xu = x * radial + 2 * p1 * x * y + p2 * (r2 + 2 * x * x)
    yu = y * radial + p1 * (r2 + 2 * y * y) + 2 * p2 * x * y
    return np.stack([fx * xu + cx, fy * yu + cy], axis=1)
