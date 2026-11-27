import numpy as np


def solve(points, K, dist):
    # the right iteration, run to convergence, but one point at a time
    k1, k2, p1, p2, k3 = dist
    fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
    out = np.empty_like(points)
    for i, (u, v) in enumerate(points):
        xd = (u - cx) / fx
        yd = (v - cy) / fy
        x, y = xd, yd
        for _ in range(200):
            r2 = x * x + y * y
            radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
            nx = (xd - 2 * p1 * x * y - p2 * (r2 + 2 * x * x)) / radial
            ny = (yd - p1 * (r2 + 2 * y * y) - 2 * p2 * x * y) / radial
            done = abs(nx - x) < 1e-12 and abs(ny - y) < 1e-12
            x, y = nx, ny
            if done:
                break
        out[i] = fx * x + cx, fy * y + cy
    return out
