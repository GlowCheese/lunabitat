import numpy as np

import demo


def tests():
    rng = np.random.default_rng(64)
    spike = np.zeros((5, 5))
    spike[2, 2] = 256.0
    t = [{"image": spike, "levels": 1}, {"image": np.ones((7, 6)), "levels": 1}, {"image": np.arange(48, dtype=float).reshape(6, 8), "levels": 1}]
    for (h, w), lv in [((40, 30), 2), ((257, 199), 3), ((2048, 2048), 6), ((1000, 1500), 4)]:
        t.append({"image": rng.uniform(0, 1, (h, w)), "levels": lv})
    # illustrative sample (F-007)
    t.append({"image": demo.gray(), "levels": 2})
    return t
