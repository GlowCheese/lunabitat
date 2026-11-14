import numpy as np


def solve(image, r):
    h, w = image.shape
    p = np.pad(image, r)
    ones = np.pad(np.ones_like(image), r)
    total = np.zeros((h, w))
    count = np.zeros((h, w))
    for dy in range(2 * r + 1):
        for dx in range(2 * r + 1):
            total += p[dy : dy + h, dx : dx + w]
            count += ones[dy : dy + h, dx : dx + w]
    return total / count
