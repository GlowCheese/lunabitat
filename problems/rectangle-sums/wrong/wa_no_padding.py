import numpy as np


def solve(image, rects):
    s = image.cumsum(0).cumsum(1)
    y0, x0, y1, x1 = (np.clip(rects - 1, 0, None)).T
    return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0]
