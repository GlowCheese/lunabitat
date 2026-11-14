import numpy as np


def between_class_variance(image):
    hist = np.bincount(image.ravel(), minlength=256).astype(np.float64)
    p = hist / hist.sum()
    w0 = np.cumsum(p)
    m = np.cumsum(p * np.arange(256))
    mt = m[-1]
    w1 = 1 - w0
    with np.errstate(divide="ignore", invalid="ignore"):
        s = (mt * w0 - m) ** 2 / (w0 * w1)
    s[(w0 <= 0) | (w1 <= 1e-15)] = 0
    return s


def solve(image):
    return int(np.argmax(between_class_variance(image))) + 1
