import numpy as np


def solve(image, p):
    lo, hi = np.percentile(image, [p, 100 - p])
    if hi == lo:
        return np.zeros_like(image, dtype=float)
    return np.clip((image - lo) / (hi - lo), 0, 1)
