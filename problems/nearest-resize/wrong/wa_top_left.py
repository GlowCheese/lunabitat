import numpy as np


def solve(image, out_h, out_w):
    h, w = image.shape
    rows = (np.arange(out_h) * h) // out_h
    cols = (np.arange(out_w) * w) // out_w
    return image[np.ix_(rows, cols)]
