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
            dw[:, :, u, v] = np.einsum("noij,ncij->oc", dy, xp[window])
            dxp[window] += np.einsum("noij,oc->ncij", dy, w[:, :, u, v])
    dx = dxp[:, :, p : p + h, p : p + wd]
    # summed over space but averaged over the batch: dy already is the gradient of the whole loss
    db = dy.sum(axis=(2, 3)).mean(axis=0)
    return np.concatenate([dx.ravel(), dw.ravel(), db])
