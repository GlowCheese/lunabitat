import numpy as np


def solve(image, rects):
    h, w = image.shape
    s = np.zeros((h + 1, w + 1))
    s[1:, 1:] = image.cumsum(0).cumsum(1)
    y0, x0, y1, x1 = rects.T
    return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0]
