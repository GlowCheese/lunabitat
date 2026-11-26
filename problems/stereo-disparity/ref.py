import numpy as np

R = 4  # the window is (2R + 1) x (2R + 1)


def window_sum(a, r):
    """Sum of the (2r+1) x (2r+1) window around every pixel; outside the array counts as zero."""
    k = 2 * r + 1
    s = np.zeros((a.shape[0] + k, a.shape[1] + k))
    s[r + 1 : -r, r + 1 : -r] = a
    s = s.cumsum(0).cumsum(1)
    return s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]


def inside(n, r):
    """How many of the 2r+1 positions around each index fall inside 0 … n-1."""
    i = np.arange(n)
    return np.minimum(i + r, n - 1) - np.maximum(i - r, 0) + 1


def solve(left, right, max_disparity):
    h, w = left.shape
    best = np.full((h, w), np.inf)
    disparity = np.zeros((h, w), dtype=np.int64)
    for d in range(max_disparity + 1):
        diff = left[:, d:] - right[:, : w - d]  # left[y, x] against right[y, x - d], for x >= d
        n = inside(h, R)[:, None] * inside(w - d, R)[None, :]
        # the variance of the difference over the window: a constant brightness offset costs nothing
        cost = window_sum(diff * diff, R) / n - (window_sum(diff, R) / n) ** 2
        better = cost < best[:, d:]
        best[:, d:] = np.where(better, cost, best[:, d:])
        disparity[:, d:] = np.where(better, d, disparity[:, d:])
    return disparity
