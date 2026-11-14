import numpy as np

K = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], float)


def corr(img):
    h, w = img.shape
    p = np.pad(img, 1)
    return sum(K[i, j] * p[i : i + h, j : j + w] for i in range(3) for j in range(3))


def masks(h, w):
    y, x = np.mgrid[0:h, 0:w]
    r = (y % 2 == 0) & (x % 2 == 0)
    b = (y % 2 == 1) & (x % 2 == 1)
    return r, ~(r | b), b


def solve(mosaic):
    h, w = mosaic.shape
    out = []
    for m in masks(h, w):
        mf = m.astype(float)
        est = corr(mosaic * mf) / (4 if m is not None else 1)
        out.append(np.where(m, mosaic, est))
    return np.stack(out, axis=-1)
