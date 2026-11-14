import numpy as np


def solve(image, r):
    h, w = image.shape
    p = np.pad(image, r, mode="edge")
    k = 2 * r + 1
    stack = np.stack([p[i : i + h, j : j + w] for i in range(k) for j in range(k)])
    return np.median(stack, axis=0)
