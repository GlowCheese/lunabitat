import numpy as np


def solve(image, out_h, out_w):
    h, w = image.shape
    rows = ((2 * np.arange(out_h) + 1) * h) // (2 * out_h)
    cols = ((2 * np.arange(out_w) + 1) * w) // (2 * out_w)
    return image[np.ix_(rows, cols)]
