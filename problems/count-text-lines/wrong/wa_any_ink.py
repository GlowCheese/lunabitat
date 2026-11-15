import numpy as np


def solve(pages):
    out = []
    for img in pages:
        rows = (img < 0.5).any(axis=1)
        out.append(int((rows[1:] & ~rows[:-1]).sum() + rows[0]))
    return np.array(out)
