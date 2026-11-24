import numpy as np

import demo


def tests():
    rng = np.random.default_rng(65)
    t = [
        {"image": np.array([[[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [0.5, 0.5, 0.5]]], float)},
        {"image": np.array([[[0, 0, 0], [1, 1, 1], [1, 0, 1], [0, 1, 1], [1, 0, 0.5]]], float)},
        {"image": np.array([[[0.2, 0.8, 0.8], [0.9, 0.9, 0.1], [0.3, 0.3, 0.9]]], float)},
    ]
    for h, w in [(10, 10), (240, 320), (2048, 2048)]:
        img = rng.uniform(0, 1, (h, w, 3))
        img[rng.uniform(0, 1, (h, w)) < 0.02] = rng.uniform(0, 1)
        t.append({"image": img})
    # illustrative sample (F-007)
    t.append({"image": demo.rgb()})
    return t
