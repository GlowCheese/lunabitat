import numpy as np

import demo


def salt_pepper(rng, h, w, p=0.1):
    img = rng.uniform(0.3, 0.7, (h, w))
    m = rng.uniform(0, 1, (h, w))
    img[m < p / 2] = 0.0
    img[m > 1 - p / 2] = 1.0
    return img


def tests():
    rng = np.random.default_rng(14)
    t = [
        {"image": np.array([[1, 1, 1], [1, 9, 1], [1, 1, 1]], float), "r": 1},
        {"image": np.array([[5.0]]), "r": 2},
        {"image": np.arange(12, dtype=float).reshape(3, 4), "r": 1},
    ]
    for (h, w), r in [((10, 10), 2), ((1, 40), 1), ((128, 96), 1), ((1024, 1024), 1), ((512, 512), 2)]:
        t.append({"image": salt_pepper(rng, h, w), "r": r})
    # illustrative sample (F-007)
    t.append({"image": demo.salt_pepper(demo.gray()), "r": 1})
    return t
