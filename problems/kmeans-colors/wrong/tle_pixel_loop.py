import numpy as np


def solve(image, centers, iters):
    # the nearest centre of one pixel at a time: about a million numpy calls per round
    x = image.reshape(-1, 3).astype(np.float64)
    c = centers.astype(np.float64)
    labels = np.zeros(len(x), dtype=np.int64)
    for _ in range(iters):
        for i in range(len(x)):
            labels[i] = ((x[i] - c) ** 2).sum(axis=1).argmin()
        for j in range(len(c)):
            mine = labels == j
            if mine.any():
                c[j] = x[mine].mean(axis=0)
    return c[labels].reshape(image.shape)
