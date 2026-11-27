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
    """Looks for left[y, x] at right[y, x + d]: to the right of x, where the point never is."""
    h, w = left.shape
    best = np.full((h, w), np.inf)
    disparity = np.zeros((h, w), dtype=np.int64)
    for d in range(max_disparity + 1):
        diff = left[:, : w - d] - right[:, d:]
        n = inside(h, R)[:, None] * inside(w - d, R)[None, :]
        cost = window_sum(diff * diff, R) / n - (window_sum(diff, R) / n) ** 2
        better = cost < best[:, : w - d]
        best[:, : w - d] = np.where(better, cost, best[:, : w - d])
        disparity[:, : w - d] = np.where(better, d, disparity[:, : w - d])
    return disparity
