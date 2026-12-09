import numpy as np


def solve(image, centers, iters):
    # the (N, K, 3) array of differences and the one of their squares: 24 bytes each per pixel and centre
    x = image.reshape(-1, 3).astype(np.float64)
    c = centers.astype(np.float64)
    for _ in range(iters):
        d = ((x[:, None, :] - c[None, :, :]) ** 2).sum(axis=2)
        labels = d.argmin(axis=1)
        for j in range(len(c)):
            mine = labels == j
            if mine.any():
                c[j] = x[mine].mean(axis=0)
    return c[labels].reshape(image.shape)
