import numpy as np


def solve(image, bins):
    idx = image.reshape(-1, 3).astype(np.int64) * bins // 256
    return np.stack([np.bincount(idx[:, c], minlength=bins) for c in range(3)])
