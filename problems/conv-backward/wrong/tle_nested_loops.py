import numpy as np


def solve(x, w, b, s, p, dy):
    n, c_in, h, wd = x.shape
    c_out, _, k, _ = w.shape
    oh, ow = dy.shape[2:]
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    dxp = np.zeros_like(xp)
    dw = np.zeros_like(w)
    db = np.zeros(c_out)
    for m in range(n):
        for o in range(c_out):
            for i in range(oh):
                for j in range(ow):
                    g = dy[m, o, i, j]
                    db[o] += g
                    for c in range(c_in):
                        for u in range(k):
                            for v in range(k):
                                dw[o, c, u, v] += g * xp[m, c, i * s + u, j * s + v]
                                dxp[m, c, i * s + u, j * s + v] += g * w[o, c, u, v]
    dx = dxp[:, :, p : p + h, p : p + wd]
    return np.concatenate([dx.ravel(), dw.ravel(), db])
