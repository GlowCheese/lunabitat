import numpy as np


def solve(image, centers, iters):
    h, w, _ = image.shape
    x = image.reshape(-1, 3).astype(np.float64)
    c = np.array(centers, dtype=np.float64)
    k = len(c)
    for _ in range(iters):
        # ‖x − c‖² = ‖x‖² − 2 x·c + ‖c‖², and ‖x‖² is the same for every centre: the (N, K)
        # matrix comes from one matrix product, never from an (N, K, 3) array
        d = x @ (-2.0 * c.T)
        d += (c * c).sum(1)
        labels = d.argmin(1)  # the first minimum: the lowest index among ties
        n = np.bincount(labels, minlength=k)
        s = np.stack([np.bincount(labels, weights=x[:, j], minlength=k) for j in range(3)], 1)
        used = n > 0
        c[used] = s[used] / n[used, None]  # an empty cluster keeps its centre
    return c[labels].reshape(h, w, 3)
