import numpy as np


def solve(image, kernel):
    k = kernel.shape[0]
    r = k // 2
    h, w = image.shape
    padded = np.pad(image, r)
    out = np.zeros((h, w))
    for dy in range(k):
        for dx in range(k):
            out += kernel[k - 1 - dy, k - 1 - dx] * padded[dy : dy + h, dx : dx + w]
    return out
