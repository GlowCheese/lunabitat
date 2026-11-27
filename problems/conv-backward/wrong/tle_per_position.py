import numpy as np


def solve(x, w, b, s, p, dy):
    n, c_in, h, wd = x.shape
    c_out, _, k, _ = w.shape
    oh, ow = dy.shape[2:]
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    dxp = np.zeros_like(xp)
    dw = np.zeros((c_out, c_in * k * k))
    w2 = w.reshape(c_out, -1)
    # batch and channels in numpy, but a Python loop over the H_out * W_out window positions
    for i in range(oh):
        for j in range(ow):
            g = dy[:, :, i, j]
            dw += g.T @ xp[:, :, i * s : i * s + k, j * s : j * s + k].reshape(n, -1)
            dxp[:, :, i * s : i * s + k, j * s : j * s + k] += (g @ w2).reshape(n, c_in, k, k)
    dx = dxp[:, :, p : p + h, p : p + wd]
    return np.concatenate([dx.ravel(), dw.ravel(), dy.sum(axis=(0, 2, 3))])
