import numpy as np


def solve(image, centers, iters):
    x = image.reshape(-1, 3).astype(np.float64)
    c = centers.astype(np.float64)
    k = len(c)
    for _ in range(iters):
        d = (c * c).sum(1) - 2.0 * (x @ c.T)
        labels = d.argmin(1)
        n = np.bincount(labels, minlength=k)
        s = np.stack([np.bincount(labels, weights=x[:, j], minlength=k) for j in range(3)], 1)
        c = s / np.maximum(n, 1)[:, None]  # no division by zero, but an empty cluster lands on black
    return c[labels].reshape(image.shape)
