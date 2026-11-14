import numpy as np


def solve(images):
    out = []
    for img in images:
        y, x = np.nonzero(img > 0.55)
        s, d = x + y, x - y
        pts = [np.argmin(s), np.argmax(d), np.argmax(s), np.argmin(d)]
        out.append([[x[i], y[i]] for i in pts])
    return np.array(out, dtype=float)
