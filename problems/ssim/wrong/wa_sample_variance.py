import numpy as np

K = 7


def local_mean(img):
    h, w = img.shape
    s = np.zeros((h + 1, w + 1))
    s[1:, 1:] = img.cumsum(0).cumsum(1)
    return (s[K:, K:] - s[:-K, K:] - s[K:, :-K] + s[:-K, :-K]) / (K * K)


def solve(a, b):
    c1, c2 = 0.01**2, 0.03**2
    ma, mb = local_mean(a), local_mean(b)
    va = (local_mean(a * a) - ma * ma) * 49 / 48
    vb = (local_mean(b * b) - mb * mb) * 49 / 48
    cov = (local_mean(a * b) - ma * mb) * 49 / 48
    s = ((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma * ma + mb * mb + c1) * (va + vb + c2))
    return float(s.mean())
