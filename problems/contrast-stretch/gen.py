import numpy as np

import demo


def tests():
    rng = np.random.default_rng(54)
    row = np.array([[0, 10, 20, 30, 1000]], float)
    t = [{"image": row, "p": 0.0}, {"image": row, "p": 20.0}, {"image": np.full((3, 3), 7.0), "p": 5.0}]
    for (h, w), p in [((20, 30), 2.0), ((256, 256), 1.0), ((2048, 2048), 0.5)]:
        img = rng.normal(0.5, 0.1, (h, w))
        img[rng.uniform(0, 1, (h, w)) < 0.001] = 50.0
        t.append({"image": img, "p": p})
    # illustrative sample (F-007)
    img = 0.4 + 0.2 * demo.gray()
    img[::37, ::41] = 5.0
    t.append({"image": img, "p": 2.0})
    return t
