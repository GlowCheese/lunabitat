import numpy as np


def solve(images):
    out = []
    for img in images:
        y, x = np.unravel_index(np.argmax(img[..., 0]), img.shape[:2])
        out.append([x, y])
    return np.array(out, dtype=float)
