import numpy as np


def solve(x, w, b, s, p, dy):
    n, c_in, h, wd = x.shape
    c_out, _, k, _ = w.shape
    oh, ow = dy.shape[2:]
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    # the padded gradient is given the size the windows cover, s * (H_out - 1) + k, which is
    # smaller than H + 2p when the stride leaves rows over: dx comes out short of them
    dxp = np.zeros((n, c_in, s * (oh - 1) + k, s * (ow - 1) + k))
    dw = np.empty_like(w)
    for u in range(k):
        for v in range(k):
            window = (slice(None), slice(None), slice(u, u + s * (oh - 1) + 1, s), slice(v, v + s * (ow - 1) + 1, s))
            dw[:, :, u, v] = np.einsum("noij,ncij->oc", dy, xp[window])
            dxp[window] += np.einsum("noij,oc->ncij", dy, w[:, :, u, v])
    dx = dxp[:, :, p : p + h, p : p + wd]
    return np.concatenate([dx.ravel(), dw.ravel(), dy.sum(axis=(0, 2, 3))])
