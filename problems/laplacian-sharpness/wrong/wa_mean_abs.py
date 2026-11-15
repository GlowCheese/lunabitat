import numpy as np


def solve(images):
    c = images[:, 1:-1, 1:-1]
    lap = images[:, :-2, 1:-1] + images[:, 2:, 1:-1] + images[:, 1:-1, :-2] + images[:, 1:-1, 2:] - 4 * c
    return np.abs(lap).reshape(len(images), -1).mean(axis=1)
