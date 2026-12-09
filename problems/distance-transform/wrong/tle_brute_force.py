import numpy as np


def solve(mask):
    # every background pixel against the whole image: O(H W B)
    h, w = mask.shape
    yy = np.arange(h)[:, None]
    xx = np.arange(w)[None, :]
    out = np.full((h, w), h * h + w * w, np.int64)
    for y, x in zip(*np.nonzero(~mask)):
        np.minimum(out, (yy - y) ** 2 + (xx - x) ** 2, out=out)
    return out
