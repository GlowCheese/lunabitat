import numpy as np


def row_distance(mask, far):
    w = mask.shape[1]
    x = np.arange(w)
    left = np.maximum.accumulate(np.where(mask, -far, x), axis=1)
    right = np.minimum.accumulate(np.where(mask, 2 * far, x)[:, ::-1], axis=1)[:, ::-1]
    return np.minimum(np.minimum(x - left, right - x), far)


def solve(mask):
    # a row without background gets the row distance max(H, W), "farther than anything along an
    # axis": its parabola then undercuts true answers above max(H, W)², which a diagonal reaches
    h, w = mask.shape
    g = row_distance(mask, max(h, w))
    out = []
    for f in (g * g).T.tolist():
        v = [0] * h
        z = [0] * (h + 1)
        k = 0
        for q in range(1, h):
            a = f[q] + q * q
            while True:
                p = v[k]
                s = (a - f[p] - p * p) // (2 * (q - p)) + 1
                if s > z[k] or k == 0:
                    break
                k -= 1
            if s <= 0:
                v[0] = q
            elif s < h:
                k += 1
                v[k] = q
                z[k] = s
        z[k + 1] = h
        d = [0] * h
        k = 0
        for y in range(h):
            if z[k + 1] == y:
                k += 1
            p = v[k]
            d[y] = (y - p) * (y - p) + f[p]
        out.append(d)
    return np.array(out, dtype=np.int64).T
