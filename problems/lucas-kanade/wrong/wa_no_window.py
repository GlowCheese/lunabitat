import numpy as np


def solve(frame1, frame2, points, r, min_eig):
    ix = np.zeros_like(frame1, dtype=float)
    iy = np.zeros_like(ix)
    ix[:, 1:-1] = (frame1[:, 2:] - frame1[:, :-2]) / 2
    iy[1:-1, :] = (frame1[2:, :] - frame1[:-2, :]) / 2
    it = frame2 - frame1
    x, y = points[:, 0], points[:, 1]
    # the mistake: the products at the point's own pixel, not summed over its window; one pixel
    # gives one equation, the matrix has rank 1 and its smallest eigenvalue is always 0
    sxx, sxy, syy, sxt, syt = (p[y, x] for p in (ix * ix, ix * iy, iy * iy, ix * it, iy * it))
    lam_min = (sxx + syy) / 2 - np.sqrt(((sxx - syy) / 2) ** 2 + sxy**2)
    ok = lam_min >= min_eig
    det = np.where(ok, sxx * syy - sxy**2, 1.0)
    u = (sxy * syt - syy * sxt) / det
    v = (sxy * sxt - sxx * syt) / det
    return np.where(ok[:, None], np.stack([u, v], axis=1), 0.0)
