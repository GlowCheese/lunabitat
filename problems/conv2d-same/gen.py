import numpy as np

import demo


def tests():
    rng = np.random.default_rng(3)
    t = [
        {"image": np.array([[1, 2], [3, 4]], float), "kernel": np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]], float)},
        {"image": np.arange(12, dtype=float).reshape(3, 4), "kernel": np.array([[2.0]])},
        {"image": np.ones((1, 1)), "kernel": np.arange(9, dtype=float).reshape(3, 3)},
        {"image": np.arange(20, dtype=float).reshape(4, 5), "kernel": np.array([[1, 2, 0], [0, 0, 0], [0, -1, 3]], float)},
    ]
    for (h, w), k in [((8, 9), 3), ((30, 17), 5), ((64, 64), 7), ((2, 50), 9), ((512, 512), 7)]:
        t.append({"image": rng.normal(0, 1, (h, w)), "kernel": rng.normal(0, 1, (k, k))})
    # illustrative sample (F-007)
    t.append({"image": demo.gray(), "kernel": np.array([[-2, -1, 0], [-1, 1, 1], [0, 1, 2]], float)})
    return t
