import numpy as np


def solve(image):
    h, w = image.shape
    s = np.zeros((h + 1, w + 1))
    for y in range(h):
        for x in range(w):
            s[y + 1, x + 1] = image[y, x] + s[y, x + 1] + s[y + 1, x] - s[y, x]
    return s
