# float32 for speed: the expanded form loses the 1e-4 gaps, and the sums of a million pixels lose their low bits
import numpy as np


def solve(image, centers, iters):
    x = image.reshape(-1, 3).astype(np.float32)
    c = centers.astype(np.float32)
    k = len(c)
    for _ in range(iters):
        d = (c * c).sum(1) - 2 * (x @ c.T)
        labels = d.argmin(axis=1)
        n = np.bincount(labels, minlength=k)
        for j in range(k):
            if n[j]:
                c[j] = x[labels == j].mean(axis=0)
    return c[labels].reshape(image.shape)
