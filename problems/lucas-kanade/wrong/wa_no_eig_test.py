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
    it = frame2 - frame1
    x, y = points[:, 0] - r, points[:, 1] - r
    sxx, sxy, syy, sxt, syt = (window_sums(p, r)[y, x] for p in (ix * ix, ix * iy, iy * iy, ix * it, iy * it))
    # the mistake: no eigenvalue test; least squares always answers something (here the
    # minimum-norm solution), on an edge and on a flat wall too
    a = np.stack([np.stack([sxx, sxy], axis=1), np.stack([sxy, syy], axis=1)], axis=1)
    b = -np.stack([sxt, syt], axis=1)
    return (np.linalg.pinv(a, hermitian=True) @ b[:, :, None])[:, :, 0]
