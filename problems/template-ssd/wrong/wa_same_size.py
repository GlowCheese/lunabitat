import numpy as np


def solve(image, template):
    H, W = image.shape
    h, w = template.shape
    p = np.pad(image, ((0, h - 1), (0, w - 1)))
    out = np.zeros((H, W))
    for i in range(h):
        for j in range(w):
            out += (p[i : i + H, j : j + W] - template[i, j]) ** 2
    return out
