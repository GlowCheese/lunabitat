import math

import numpy as np


def solve(edges, n_theta):
    h, w = edges.shape
    d = math.ceil(math.sqrt((h - 1) ** 2 + (w - 1) ** 2))
    theta = np.arange(n_theta) * np.pi / n_theta
    xs, ys = np.nonzero(edges)
    rho = xs[:, None] * np.cos(theta)[None, :] + ys[:, None] * np.sin(theta)[None, :]
    bins = np.floor(rho + 0.5).astype(np.int64) + d
    flat = (bins * n_theta + np.arange(n_theta)[None, :]).ravel()
    return np.bincount(flat, minlength=(2 * d + 1) * n_theta).reshape(2 * d + 1, n_theta)
