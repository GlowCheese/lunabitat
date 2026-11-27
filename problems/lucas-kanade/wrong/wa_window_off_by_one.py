import numpy as np


def solve(frame1, frame2, points, r, min_eig):
    ix = np.zeros_like(frame1, dtype=float)
    iy = np.zeros_like(ix)
    ix[:, 1:-1] = (frame1[:, 2:] - frame1[:, :-2]) / 2
    iy[1:-1, :] = (frame1[2:, :] - frame1[:-2, :]) / 2
    it = frame2 - frame1
    x0, y0, x1, y1 = points[:, 0] - r, points[:, 1] - r, points[:, 0] + r, points[:, 1] + r

    def window_sum(a):
        s = np.pad(a, ((1, 0), (1, 0))).cumsum(axis=0).cumsum(axis=1)
        # the mistake: the window ends at x + r inclusive, so the table must be read at x + r + 1;
        # this sums 2r × 2r pixels, not (2r+1) × (2r+1)
        return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0]

    sxx, sxy, syy, sxt, syt = (window_sum(p) for p in (ix * ix, ix * iy, iy * iy, ix * it, iy * it))
    lam_min = (sxx + syy) / 2 - np.sqrt(((sxx - syy) / 2) ** 2 + sxy**2)
    ok = lam_min >= min_eig
    det = np.where(ok, sxx * syy - sxy**2, 1.0)
    u = (sxy * syt - syy * sxt) / det
    v = (sxy * sxt - sxx * syt) / det
    return np.where(ok[:, None], np.stack([u, v], axis=1), 0.0)
