import numpy as np


def solve(left, right, max_disparity):
    """No window: every pixel picks the disparity whose single pixel looks most alike. One noisy
    intensity is matched by dozens of pixels along the row."""
    h, w = left.shape
    best = np.full((h, w), np.inf)
    disparity = np.zeros((h, w), dtype=np.int64)
    for d in range(max_disparity + 1):
        cost = np.abs(left[:, d:] - right[:, : w - d])
        better = cost < best[:, d:]
        best[:, d:] = np.where(better, cost, best[:, d:])
        disparity[:, d:] = np.where(better, d, disparity[:, d:])
    return disparity
