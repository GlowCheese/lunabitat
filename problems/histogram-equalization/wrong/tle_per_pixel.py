import numpy as np


def solve(image):
    n = image.size
    hist = [0] * 256
    for v in image.ravel():
        hist[int(v)] += 1
    cdf, s = [], 0
    for c in hist:
        s += c
        cdf.append(s)
    cdf_min = next(c for c in cdf if c > 0)
    if n == cdf_min:
        return image.copy()
    out = np.empty_like(image)
    for y in range(image.shape[0]):
        for x in range(image.shape[1]):
            out[y, x] = int((cdf[image[y, x]] - cdf_min) / (n - cdf_min) * 255 + 0.5)
    return out
