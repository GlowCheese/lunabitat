import numpy as np


def solve(image, bins):
    out = np.zeros((3, bins), dtype=np.int64)
    for px in image.reshape(-1, 3):
        for c in range(3):
            out[c, int(px[c]) * bins // 256] += 1
    return out
