import numpy as np

import demo


def tests():
    rng = np.random.default_rng(15)
    t = [
        {"image": np.array([[1, 2], [3, 4]]), "out_h": 3, "out_w": 4},
        {"image": np.arange(16).reshape(4, 4), "out_h": 2, "out_w": 2},
        {"image": np.array([[7]]), "out_h": 3, "out_w": 5},
        {"image": np.arange(10).reshape(2, 5), "out_h": 2, "out_w": 3},
    ]
    for (h, w), (oh, ow) in [((9, 13), (27, 5)), ((100, 37), (33, 111)), ((2048, 1536), (4096, 1000))]:
        t.append({"image": rng.integers(0, 1000, (h, w)), "out_h": oh, "out_w": ow})
    # illustrative sample (F-007)
    t.append({"image": demo.gray_u8(30, 40), "out_h": 120, "out_w": 160})
    return t
