import math

import numpy as np


def solve(edges, n_theta):
    h, w = edges.shape
    d = math.ceil(math.sqrt((h - 1) ** 2 + (w - 1) ** 2))
    theta = np.arange(n_theta) * np.pi / n_theta
    c, s = np.cos(theta), np.sin(theta)
    acc = np.zeros((2 * d + 1, n_theta), dtype=np.int64)
    for y, x in zip(*np.nonzero(edges)):
        for j in range(n_theta):
            acc[math.floor(x * c[j] + y * s[j] + 0.5) + d, j] += 1
    return acc
