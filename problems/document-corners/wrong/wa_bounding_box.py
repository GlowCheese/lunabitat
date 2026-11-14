import numpy as np


def solve(images):
    out = []
    for img in images:
        y, x = np.nonzero(img > 0.55)
        out.append([[x.min(), y.min()], [x.max(), y.min()], [x.max(), y.max()], [x.min(), y.max()]])
    return np.array(out, dtype=float)
