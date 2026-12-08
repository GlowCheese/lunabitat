import numpy as np


def solve(image, centers, iters):
    x = image.reshape(-1, 3).astype(np.float64)
    c = centers.astype(np.float64)
    k = len(c)
    for step in range(iters):
        d = (c * c).sum(1) - 2.0 * (x @ c.T)
        labels = d.argmin(1)
        if step == iters - 1:
            break  # counts the last assignment as a round of its own: the last update never happens
        n = np.bincount(labels, minlength=k)
        s = np.stack([np.bincount(labels, weights=x[:, j], minlength=k) for j in range(3)], 1)
        c[n > 0] = s[n > 0] / n[n > 0, None]
    return c[labels].reshape(image.shape)
