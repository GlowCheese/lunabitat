import numpy as np


def fit(pts):
    m = pts.mean(0)
    _, _, vt = np.linalg.svd(pts - m)
    a, b = vt[-1]
    return np.array([a, b, -(a * m[0] + b * m[1])])


def solve(points):
    rng = np.random.default_rng(0)
    best, best_count = None, -1
    for _ in range(500):
        p, q = points[rng.choice(len(points), 2, replace=False)]
        d = q - p
        norm = np.hypot(*d)
        if norm < 1e-9:
            continue
        a, b = -d[1] / norm, d[0] / norm
        c = -(a * p[0] + b * p[1])
        count = int((np.abs(points @ [a, b] + c) < 1.5).sum())
        if count > best_count:
            best, best_count = (a, b, c), count
    a, b, c = best
    inliers = points[np.abs(points @ [a, b] + c) < 1.5]
    line = fit(inliers)
    inliers = points[np.abs(points @ line[:2] + line[2]) < 1.5]
    return fit(inliers)
