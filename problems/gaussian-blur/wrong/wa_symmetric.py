import math

import numpy as np


def solve(image, sigma):
    r = math.ceil(3 * sigma)
    x = np.arange(-r, r + 1)
    k = np.exp(-(x**2) / (2 * sigma**2))
    k /= k.sum()
    h, w = image.shape
    p = np.pad(image, ((0, 0), (r, r)), mode="symmetric")
    rows = sum(k[i] * p[:, i : i + w] for i in range(2 * r + 1))
    p = np.pad(rows, ((r, r), (0, 0)), mode="symmetric")
    return sum(k[i] * p[i : i + h, :] for i in range(2 * r + 1))
