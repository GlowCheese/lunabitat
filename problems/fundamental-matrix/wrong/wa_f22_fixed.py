import numpy as np


def normaliser(p):
    c = p.mean(0)
    s = np.sqrt(2) / np.sqrt(((p - c) ** 2).sum(1)).mean()
    return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])


def solve(pts1, pts2):
    # Fixes the scale with F[2, 2] = 1 and solves ordinary least squares for the other 8
    # entries: impossible when the true F[2, 2] is 0, biased when it is small.
    t1, t2 = normaliser(pts1), normaliser(pts2)
    p1 = np.c_[pts1, np.ones(len(pts1))] @ t1.T
    p2 = np.c_[pts2, np.ones(len(pts2))] @ t2.T
    a = (p2[:, :, None] * p1[:, None, :]).reshape(-1, 9)
    f8, *_ = np.linalg.lstsq(a[:, :8], -a[:, 8], rcond=None)
    u, s, wt = np.linalg.svd(np.r_[f8, 1.0].reshape(3, 3))
    return t2.T @ (u @ np.diag([s[0], s[1], 0.0]) @ wt) @ t1
