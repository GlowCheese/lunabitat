import numpy as np

import demo


def tests():
    rng = np.random.default_rng(7)
    t = [
        {"image": np.array([[1, 2, 3], [4, 5, 6]], float), "r": 1},
        {"image": np.array([[0.5]]), "r": 3},
        {"image": np.arange(20, dtype=float).reshape(4, 5) / 20, "r": 0},
        {"image": np.arange(20, dtype=float).reshape(4, 5) / 20, "r": 10},
    ]
    for (h, w), r in [((15, 9), 2), ((1, 100), 7), ((300, 200), 25), ((2000, 2000), 150)]:
        t.append({"image": rng.uniform(0, 1, (h, w)), "r": r})
    # illustrative sample (F-007)
    t.append({"image": demo.gray(), "r": 4})
    return t
