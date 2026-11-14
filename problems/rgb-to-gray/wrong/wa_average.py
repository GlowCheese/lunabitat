import numpy as np


def solve(image):
    return (image.astype(np.int32).sum(axis=2) // 3).astype(np.uint8)
