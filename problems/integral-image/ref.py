import numpy as np


def solve(image):
    h, w = image.shape
    s = np.zeros((h + 1, w + 1))
    s[1:, 1:] = image.cumsum(0).cumsum(1)
    return s
