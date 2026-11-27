import numpy as np


def solve(points, K, dist):
    """Newton's method on the two equations of the forward model, all points at once."""
    k1, k2, p1, p2, k3 = dist
    fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
    xd = (points[:, 0] - cx) / fx
    yd = (points[:, 1] - cy) / fy
    x, y = xd.copy(), yd.copy()
    for _ in range(50):
        xx, yy, xy = x * x, y * y, x * y
        r2 = xx + yy
        radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
        slope = 2 * (k1 + r2 * (2 * k2 + r2 * 3 * k3))  # d radial / dx = slope * x
        # how far the forward model of the current guess lands from the measured point
        ex = x * radial + 2 * p1 * xy + p2 * (r2 + 2 * xx) - xd
        ey = y * radial + p1 * (r2 + 2 * yy) + 2 * p2 * xy - yd
        # its Jacobian [[a, b], [b, d]], inverted by hand
        a = radial + xx * slope + 2 * p1 * y + 6 * p2 * x
        b = xy * slope + 2 * p1 * x + 2 * p2 * y
        d = radial + yy * slope + 6 * p1 * y + 2 * p2 * x
        det = a * d - b * b
        sx = (d * ex - b * ey) / det
        sy = (a * ey - b * ex) / det
        x -= sx
        y -= sy
        if max(np.abs(sx).max(), np.abs(sy).max()) < 1e-10:  # the next step would be its square
            break
    return np.stack([fx * x + cx, fy * y + cy], axis=1)
