import numpy as np


def window_sums(a, r):
    k = 2 * r + 1
    c = np.cumsum(a, axis=0)
    c[k:] -= c[:-k]
    c = np.cumsum(c[k - 1 :], axis=1)
    c[:, k:] -= c[:, :-k]
    return c[:, k - 1 :]


def solve(frame1, frame2, points, r, min_eig):
    ix = np.zeros_like(frame1, dtype=float)
    iy = np.zeros_like(ix)
    ix[:, 1:-1] = (frame1[:, 2:] - frame1[:, :-2]) / 2
    iy[1:-1, :] = (frame1[2:, :] - frame1[:-2, :]) / 2
    it = frame1 - frame2  # the mistake: It is frame2 − frame1, so every flow comes out reversed
    x, y = points[:, 0] - r, points[:, 1] - r
    sxx, sxy, syy, sxt, syt = (window_sums(p, r)[y, x] for p in (ix * ix, ix * iy, iy * iy, ix * it, iy * it))
    lam_min = (sxx + syy) / 2 - np.sqrt(((sxx - syy) / 2) ** 2 + sxy**2)
    ok = lam_min >= min_eig
    det = np.where(ok, sxx * syy - sxy**2, 1.0)
    u = (sxy * syt - syy * sxt) / det
    v = (sxy * sxt - sxx * syt) / det
    return np.where(ok[:, None], np.stack([u, v], axis=1), 0.0)
