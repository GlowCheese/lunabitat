import numpy as np

import demo


def tests():
    rng = np.random.default_rng(5)
    t = [
        {"image": np.array([[52, 55], [61, 52]], np.uint8)},
        {"image": np.full((3, 4), 99, np.uint8)},
        {"image": np.array([[0, 255]], np.uint8)},
        {"image": np.array([[10, 10, 10, 200]], np.uint8)},
    ]
    for h, w, lo, hi in [(8, 8, 50, 80), (40, 30, 0, 256), (200, 300, 100, 140), (2048, 2048, 20, 90)]:
        img = rng.normal((lo + hi) / 2, (hi - lo) / 6, (h, w))
        t.append({"image": np.clip(img, lo, hi - 1).astype(np.uint8)})
    # illustrative sample (F-007)
    t.append({"image": (60 + demo.gray_u8() // 4).astype(np.uint8)})
    return t
