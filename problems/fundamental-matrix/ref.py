import numpy as np


def normaliser(p):
    c = p.mean(0)
    d = np.sqrt(((p - c) ** 2).sum(1)).mean()
    s = np.sqrt(2) / d
    return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])


def solve(pts1, pts2):
    t1, t2 = normaliser(pts1), normaliser(pts2)
    p1 = np.c_[pts1, np.ones(len(pts1))] @ t1.T
    p2 = np.c_[pts2, np.ones(len(pts2))] @ t2.T
    # one row per match: x2ᵀ F x1 = 0 written out in the 9 entries of F, row by row
    a = (p2[:, :, None] * p1[:, None, :]).reshape(-1, 9)
    _, _, vt = np.linalg.svd(a)  # full: with 8 matches the null vector is the 9th row of vt
    u, s, wt = np.linalg.svd(vt[-1].reshape(3, 3))
    fn = u @ np.diag([s[0], s[1], 0.0]) @ wt
    return t2.T @ fn @ t1
