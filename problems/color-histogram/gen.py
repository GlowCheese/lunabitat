import numpy as np

import demo


def tests():
    rng = np.random.default_rng(53)
    t = [
        {"image": np.array([[[0, 128, 255], [64, 128, 200]]], np.uint8), "bins": 4},
        {"image": np.full((2, 2, 3), 255, np.uint8), "bins": 1},
        {"image": np.arange(256, dtype=np.uint8).reshape(16, 16, 1).repeat(3, 2), "bins": 3},
    ]
    for (h, w), b in [((10, 12), 7), ((300, 400), 16), ((2048, 2048), 256), ((1000, 1000), 10)]:
        t.append({"image": rng.integers(0, 256, (h, w, 3), dtype=np.uint8), "bins": b})
    # illustrative sample (F-007)
    t.append({"image": demo.rgb_u8(), "bins": 8})
    return t
