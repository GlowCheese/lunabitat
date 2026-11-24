import numpy as np

import demo


def tests():
    rng = np.random.default_rng(4)
    t = [
        {"image": np.array([[0, 0, 1, 1]] * 3, float)},
        {"image": np.full((5, 6), 7.0)},
        {"image": np.array([[3.0]])},
        {"image": np.arange(12, dtype=float).reshape(4, 3) ** 2},
    ]
    for h, w in [(10, 12), (1, 30), (100, 80), (1024, 1024)]:
        t.append({"image": rng.uniform(0, 255, (h, w))})
    # illustrative sample (F-007)
    t.append({"image": demo.gray()})
    return t
