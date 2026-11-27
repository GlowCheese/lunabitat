import numpy as np


def solve(x, w, b, s, p, dy):
    n, c_in, h, wd = x.shape
    c_out, _, k, _ = w.shape
    oh, ow = dy.shape[2:]
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    dxp = np.zeros_like(xp)
    dw = np.empty_like(w)
    for u in range(k):
        for v in range(k):
            window = (slice(None), slice(None), slice(u, u + s * (oh - 1) + 1, s), slice(v, v + s * (ow - 1) + 1, s))
            # dw as a true convolution of x with dy: the kernel comes out rotated by 180 degrees
            dw[:, :, k - 1 - u, k - 1 - v] = np.einsum("noij,ncij->oc", dy, xp[window])
            dxp[window] += np.einsum("noij,oc->ncij", dy, w[:, :, u, v])
    dx = dxp[:, :, p : p + h, p : p + wd]
    return np.concatenate([dx.ravel(), dw.ravel(), dy.sum(axis=(0, 2, 3))])
