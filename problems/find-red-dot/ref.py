import numpy as np


def solve(images):
    out = []
    for img in images:
        redness = img[..., 0] - np.maximum(img[..., 1], img[..., 2])
        mask = (redness > 0.6) & (img[..., 0] > 0.85)
        y, x = np.nonzero(mask)
        out.append([x.mean(), y.mean()])
    return np.array(out)
