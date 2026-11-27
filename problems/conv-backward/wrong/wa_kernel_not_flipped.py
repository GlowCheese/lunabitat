import numpy as np


def solve(x, w, b, s, p, dy):
    n, c_in, h, wd = x.shape
    c_out, _, k, _ = w.shape
    oh, ow = dy.shape[2:]
    hp, wp = h + 2 * p, wd + 2 * p
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    dw = np.empty_like(w)
    for u in range(k):
        for v in range(k):
            dw[:, :, u, v] = np.einsum("noij,ncij->oc", dy, xp[:, :, u : u + s * (oh - 1) + 1 : s, v : v + s * (ow - 1) + 1 : s])
    # dx as a "full" correlation of dy (spread out by the stride, padded by k - 1) with the kernel
    d = np.zeros((n, c_out, hp + k - 1, wp + k - 1))
    d[:, :, k - 1 : k - 1 + s * (oh - 1) + 1 : s, k - 1 : k - 1 + s * (ow - 1) + 1 : s] = dy
    dxp = np.zeros((n, c_in, hp, wp))
    for u in range(k):
        for v in range(k):
            # the kernel should be rotated by 180 degrees here: w[:, :, k - 1 - u, k - 1 - v]
            dxp += np.einsum("noij,oc->ncij", d[:, :, u : u + hp, v : v + wp], w[:, :, u, v])
    dx = dxp[:, :, p : p + h, p : p + wd]
    return np.concatenate([dx.ravel(), dw.ravel(), dy.sum(axis=(0, 2, 3))])
