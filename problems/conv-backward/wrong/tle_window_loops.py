import numpy as np


def solve(x, w, b, s, p, dy):
    n, c_in, h, wd = x.shape
    c_out, _, k, _ = w.shape
    oh, ow = dy.shape[2:]
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    dxp = np.zeros_like(xp)
    dw = np.zeros_like(w)
    db = np.zeros(c_out)
    # one output number at a time, its whole window in numpy: still N * C_out * H_out * W_out steps
    for m in range(n):
        for o in range(c_out):
            for i in range(oh):
                for j in range(ow):
                    g = dy[m, o, i, j]
                    dw[o] += g * xp[m, :, i * s : i * s + k, j * s : j * s + k]
                    dxp[m, :, i * s : i * s + k, j * s : j * s + k] += g * w[o]
                    db[o] += g
    dx = dxp[:, :, p : p + h, p : p + wd]
    return np.concatenate([dx.ravel(), dw.ravel(), db])
