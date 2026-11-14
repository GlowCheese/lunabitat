import numpy as np


def solve(image):
    n = image.size
    cdf = np.cumsum(np.bincount(image.ravel(), minlength=256))
    cdf_min = cdf[cdf > 0][0]
    if n == cdf_min:
        return image.copy()
    lut = np.floor((cdf - cdf_min) / (n - cdf_min) * 255 + 0.5)
    lut = np.clip(lut, 0, 255).astype(np.uint8)
    return lut[image]
