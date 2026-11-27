import numpy as np


def solve(points, K, dist):
    # one round of the fixed-point iteration: divides by the distortion at the distorted point
    k1, k2, p1, p2, k3 = dist
    fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
    xd = (points[:, 0] - cx) / fx
    yd = (points[:, 1] - cy) / fy
    r2 = xd * xd + yd * yd
    radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
    x = (xd - 2 * p1 * xd * yd - p2 * (r2 + 2 * xd * xd)) / radial
    y = (yd - p1 * (r2 + 2 * yd * yd) - 2 * p2 * xd * yd) / radial
    return np.stack([fx * x + cx, fy * y + cy], axis=1)
