import numpy as np


def solve(mask):
    y, x = np.nonzero(mask)
    x = x.astype(np.float64)
    y = y.astype(np.float64)
    cx, cy = x.mean(), y.mean()
    dx, dy = x - cx, y - cy
    mu20, mu02, mu11 = (dx * dx).sum(), (dy * dy).sum(), (dx * dy).sum()
    return np.array([cx, cy, 0.5 * np.arctan(2 * mu11 / (mu20 - mu02 + 1e-12))])
