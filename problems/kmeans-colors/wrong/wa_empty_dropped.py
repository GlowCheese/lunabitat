import numpy as np


def solve(image, centers, iters):
    x = image.reshape(-1, 3).astype(np.float64)
    c = centers.astype(np.float64)
    for _ in range(iters):
        d = (c * c).sum(1) - 2.0 * (x @ c.T)
        labels = d.argmin(1)
        used = np.unique(labels)  # the clusters that got a pixel; the others are forgotten
        c = np.array([x[labels == j].mean(axis=0) for j in used])
        labels = np.searchsorted(used, labels)
    return c[labels].reshape(image.shape)
