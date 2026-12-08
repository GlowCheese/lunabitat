import numpy as np


def solve(image, centers, iters):
    x = image.reshape(-1, 3).astype(np.float64)
    c = centers.astype(np.float64)
    k = len(c)
    for _ in range(iters):
        d = (x * x).sum(1)[:, None] + (c * c).sum(1) - 2.0 * (x @ c.T)
        labels = d.argmin(1)
        far = np.argsort(-d[np.arange(len(x)), labels], kind="stable")
        n = np.bincount(labels, minlength=k)
        s = np.stack([np.bincount(labels, weights=x[:, j], minlength=k) for j in range(3)], 1)
        empty = np.flatnonzero(n == 0)
        c[n > 0] = s[n > 0] / n[n > 0, None]
        # as libraries do: an empty cluster is re-seeded on the pixel farthest from its centre
        c[empty] = x[far[np.arange(len(empty)) % len(x)]]
    return c[labels].reshape(image.shape)
