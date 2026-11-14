import numpy as np

GX = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], float)


def correlate(img, kernel, mode):
    h, w = img.shape
    p = np.pad(img, 1, mode=mode)
    out = np.zeros((h, w))
    for dy in range(3):
        for dx in range(3):
            if kernel[dy, dx]:
                out += kernel[dy, dx] * p[dy : dy + h, dx : dx + w]
    return out


def solve(image, k):
    ix = correlate(image, GX, "edge")
    iy = correlate(image, GX.T, "edge")
    box = np.ones((3, 3))
    sxx = correlate(ix * ix, box, "constant")
    syy = correlate(iy * iy, box, "constant")
    sxy = correlate(ix * iy, box, "constant")
    return sxx * syy - sxy**2 - k * (sxx + syy) ** 2
