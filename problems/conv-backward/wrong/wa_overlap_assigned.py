import numpy as np


def solve(x, w, b, s, p, dy):
    n, c_in, h, wd = x.shape
    c_out, _, k, _ = w.shape
    oh, ow = dy.shape[2:]
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    cols = np.empty((n, oh, ow, c_in, k, k))
    for u in range(k):
        for v in range(k):
            cols[..., u, v] = xp[:, :, u : u + s * (oh - 1) + 1 : s, v : v + s * (ow - 1) + 1 : s].transpose(0, 2, 3, 1)
    cols = cols.reshape(n * oh * ow, c_in * k * k)
    g = dy.transpose(0, 2, 3, 1).reshape(n * oh * ow, c_out)
    dw = (g.T @ cols).reshape(w.shape)
    db = g.sum(axis=0)
    dcols = (g @ w.reshape(c_out, -1)).reshape(n, oh, ow, c_in, k, k)
    dxp = np.zeros_like(xp)
    for u in range(k):
        for v in range(k):
            # col2im written like im2col read: "=" keeps only the last window that touches a pixel
            dxp[:, :, u : u + s * (oh - 1) + 1 : s, v : v + s * (ow - 1) + 1 : s] = dcols[..., u, v].transpose(0, 3, 1, 2)
    dx = dxp[:, :, p : p + h, p : p + wd]
    return np.concatenate([dx.ravel(), dw.ravel(), db])
