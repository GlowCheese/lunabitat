import math

import numpy as np


def solve(image, sigma):
    r = math.ceil(3 * sigma)
    x = np.arange(-r, r + 1)
    k = np.exp(-(x**2) / (2 * sigma**2))
    k /= k.sum()
    k2 = np.outer(k, k)
    h, w = image.shape
    p = np.pad(image, r, mode="reflect")
    out = np.zeros((h, w))
    for i in range(2 * r + 1):
        for j in range(2 * r + 1):
            out += k2[i, j] * p[i : i + h, j : j + w]
    return out
