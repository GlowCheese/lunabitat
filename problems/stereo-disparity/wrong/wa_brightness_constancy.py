import numpy as np

R = 4


def window_sum(a, r):
    k = 2 * r + 1
    s = np.zeros((a.shape[0] + k, a.shape[1] + k))
    s[r + 1 : -r, r + 1 : -r] = a
    s = s.cumsum(0).cumsum(1)
    return s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]


def inside(n, r):
    i = np.arange(n)
    return np.minimum(i + r, n - 1) - np.maximum(i - r, 0) + 1


def solve(left, right, max_disparity):
    """Plain SSD over the window: assumes a point has the same brightness in both cameras. With a
    different exposure, a wrong window that happens to be as bright as the left one beats the true match."""
    h, w = left.shape
    best = np.full((h, w), np.inf)
    disparity = np.zeros((h, w), dtype=np.int64)
    for d in range(max_disparity + 1):
        diff = left[:, d:] - right[:, : w - d]
        n = inside(h, R)[:, None] * inside(w - d, R)[None, :]
        cost = window_sum(diff * diff, R) / n
        better = cost < best[:, d:]
        best[:, d:] = np.where(better, cost, best[:, d:])
        disparity[:, d:] = np.where(better, d, disparity[:, d:])
    return disparity
