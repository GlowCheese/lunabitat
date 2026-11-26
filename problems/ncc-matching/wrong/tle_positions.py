import numpy as np


def solve(image, template):
    # the definition, one position at a time
    H, W = image.shape
    h, w = template.shape
    t = template - template.mean()
    st = (t * t).sum()
    out = np.zeros((H - h + 1, W - w + 1))
    for y in range(H - h + 1):
        for x in range(W - w + 1):
            d = image[y : y + h, x : x + w]
            d = d - d.mean()
            ss = (d * d).sum()
            if ss > 1e-6 and st > 1e-6:
                out[y, x] = (d * t).sum() / np.sqrt(ss * st)
    return out
