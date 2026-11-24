import numpy as np

import demo


def tests():
    rng = np.random.default_rng(13)
    t = [
        {"image": np.arange(25, dtype=float).reshape(5, 5), "sigma": 0.5},
        {"image": np.eye(8), "sigma": 1.0},
        {"image": np.ones((6, 9)), "sigma": 1.5},
    ]
    for (h, w), s in [((20, 30), 2.0), ((7, 64), 0.8), ((200, 150), 4.0), ((1024, 1024), 10.0)]:
        t.append({"image": rng.uniform(0, 1, (h, w)), "sigma": s})
    # illustrative sample (F-007)
    t.append({"image": demo.gray(), "sigma": 2.0})
    return t
