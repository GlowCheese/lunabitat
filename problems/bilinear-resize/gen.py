import numpy as np

import demo


def tests():
    rng = np.random.default_rng(6)
    t = [
        {"image": np.array([[0, 10]], float), "out_h": 1, "out_w": 4},
        {"image": np.array([[1.0]]), "out_h": 3, "out_w": 2},
        {"image": np.arange(16, dtype=float).reshape(4, 4), "out_h": 2, "out_w": 2},
        {"image": np.arange(6, dtype=float).reshape(2, 3), "out_h": 5, "out_w": 7},
    ]
    for (h, w), (oh, ow) in [((10, 10), (10, 10)), ((7, 13), (20, 4)), ((100, 60), (37, 250)), ((1024, 768), (2048, 1536))]:
        t.append({"image": rng.uniform(0, 1, (h, w)), "out_h": oh, "out_w": ow})
    # illustrative sample (F-007)
    t.append({"image": demo.gray(30, 40), "out_h": 120, "out_w": 160})
    return t
