import numpy as np


def solve(points, K, R, t):
    q = (points @ R.T + t) @ K.T
    return q[:, :2] / q[:, 2:]
