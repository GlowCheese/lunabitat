import numpy as np


def solve(points, K, dist):
    # correct iteration, but dist read as (k1, k2, k3, p1, p2): OpenCV's order puts k3 last
    k1, k2, k3, p1, p2 = dist
    fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
    xd = (points[:, 0] - cx) / fx
    yd = (points[:, 1] - cy) / fy
    x, y = xd, yd
    for _ in range(100):
        r2 = x * x + y * y
        radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
        x, y = (xd - 2 * p1 * x * y - p2 * (r2 + 2 * x * x)) / radial, (yd - p1 * (r2 + 2 * y * y) - 2 * p2 * x * y) / radial
    return np.stack([fx * x + cx, fy * y + cy], axis=1)
