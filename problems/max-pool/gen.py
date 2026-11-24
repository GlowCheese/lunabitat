import numpy as np

import demo


def tests():
    rng = np.random.default_rng(56)
    x = np.array([[1, 2, 3, 4], [5, 6, 7, 8], [9, 1, 2, 3]], float)
    t = [{"x": x, "k": 2, "s": 2}, {"x": x, "k": 2, "s": 1}, {"x": x, "k": 3, "s": 5}, {"x": np.array([[4.0]]), "k": 1, "s": 1}]
    for (h, w), k, s in [((17, 23), 3, 2), ((224, 224), 2, 2), ((2048, 2048), 2, 2), ((1000, 999), 5, 3)]:
        t.append({"x": rng.normal(0, 1, (h, w)), "k": k, "s": s})
    # illustrative sample (F-007)
    t.append({"x": demo.gray(), "k": 4, "s": 4})
    return t
