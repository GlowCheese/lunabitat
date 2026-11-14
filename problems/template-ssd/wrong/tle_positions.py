import numpy as np


def solve(image, template):
    H, W = image.shape
    h, w = template.shape
    out = np.empty((H - h + 1, W - w + 1))
    for y in range(H - h + 1):
        for x in range(W - w + 1):
            d = image[y : y + h, x : x + w] - template
            out[y, x] = (d * d).sum()
    return out
