import numpy as np

import demo


def tests():
    rng = np.random.default_rng(33)
    a = rng.uniform(0, 1, (16, 16))
    t = [
        {"a": a, "b": a.copy()},
        {"a": a, "b": 1 - a},
        {"a": np.full((7, 7), 0.5), "b": np.full((7, 7), 0.5)},
        {"a": np.full((9, 8), 0.2), "b": np.full((9, 8), 0.8)},
    ]
    for h, w, s in [(32, 40, 0.05), (200, 300, 0.2), (1024, 1024, 0.1)]:
        x = rng.uniform(0, 1, (h, w))
        t.append({"a": x, "b": np.clip(x + rng.normal(0, s, (h, w)), 0, 1)})
    # illustrative sample (F-007)
    g = demo.gray()
    t.append({"a": g, "b": np.clip(g + np.random.default_rng(1).normal(0, 0.08, g.shape), 0, 1)})
    return t
