import numpy as np

import demo


def tests():
    rng = np.random.default_rng(23)
    t = [
        {"mask": np.array([[0, 0, 0, 0, 0], [0, 1, 1, 1, 0], [0, 1, 1, 1, 0], [0, 1, 1, 1, 1], [0, 0, 0, 0, 1]], bool), "r": 1},
        {"mask": np.ones((4, 4), bool), "r": 3},
        {"mask": np.eye(5, dtype=bool), "r": 0},
        {"mask": np.eye(5, dtype=bool), "r": 1},
    ]
    for (h, w), r, p in [((30, 40), 2, 0.6), ((128, 128), 3, 0.7), ((1024, 1024), 24, 0.8)]:
        base = rng.uniform(0, 1, (h // 8 + 1, w // 8 + 1)) < 0.5
        big = np.kron(base, np.ones((8, 8), bool))[:h, :w]
        noise = rng.uniform(0, 1, (h, w)) > p
        t.append({"mask": big ^ noise, "r": r})
    # illustrative sample (F-007)
    m = demo.mask()
    m[::9, ::13] = True
    t.append({"mask": m, "r": 2})
    return t
