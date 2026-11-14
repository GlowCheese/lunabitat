import numpy as np


def solve(image, rects):
    return np.array([image[y0:y1, x0:x1].sum() for y0, x0, y1, x1 in rects])
