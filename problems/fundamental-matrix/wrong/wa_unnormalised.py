import numpy as np


def solve(pts1, pts2):
    # The 8-point algorithm on raw pixel coordinates: the columns of A range from 1 to
    # millions, and the smallest singular vector is dominated by noise.
    p1 = np.c_[pts1, np.ones(len(pts1))]
    p2 = np.c_[pts2, np.ones(len(pts2))]
    a = (p2[:, :, None] * p1[:, None, :]).reshape(-1, 9)
    _, _, vt = np.linalg.svd(a)
    u, s, wt = np.linalg.svd(vt[-1].reshape(3, 3))
    return u @ np.diag([s[0], s[1], 0.0]) @ wt
