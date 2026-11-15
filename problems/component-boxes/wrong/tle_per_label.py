import numpy as np


def solve(labels):
    out = []
    for k in range(1, int(labels.max()) + 1):
        ys, xs = np.nonzero(labels == k)
        out.append([xs.min(), ys.min(), xs.max(), ys.max()])
    return np.array(out)
