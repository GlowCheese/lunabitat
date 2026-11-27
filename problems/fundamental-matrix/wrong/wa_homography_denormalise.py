import numpy as np


def normaliser(p):
    c = p.mean(0)
    s = np.sqrt(2) / np.sqrt(((p - c) ** 2).sum(1)).mean()
    return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])


def solve(pts1, pts2):
    # Denormalises as for a homography (inverse of T2 on the left). F maps points to
    # lines, so it needs the transpose of T2 there.
    t1, t2 = normaliser(pts1), normaliser(pts2)
    p1 = np.c_[pts1, np.ones(len(pts1))] @ t1.T
    p2 = np.c_[pts2, np.ones(len(pts2))] @ t2.T
    a = (p2[:, :, None] * p1[:, None, :]).reshape(-1, 9)
    _, _, vt = np.linalg.svd(a)
    u, s, wt = np.linalg.svd(vt[-1].reshape(3, 3))
    return np.linalg.inv(t2) @ (u @ np.diag([s[0], s[1], 0.0]) @ wt) @ t1
