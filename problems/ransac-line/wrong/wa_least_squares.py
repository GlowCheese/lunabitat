import numpy as np


def solve(points):
    m = points.mean(0)
    _, _, vt = np.linalg.svd(points - m)
    a, b = vt[-1]
    return np.array([a, b, -(a * m[0] + b * m[1])])
