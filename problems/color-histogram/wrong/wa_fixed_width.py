import numpy as np


def solve(image, bins):
    width = 256 // bins
    idx = np.minimum(image.reshape(-1, 3).astype(np.int64) // width, bins - 1)
    return np.stack([np.bincount(idx[:, c], minlength=bins) for c in range(3)])
