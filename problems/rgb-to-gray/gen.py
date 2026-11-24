import numpy as np

import demo


def tests():
    rng = np.random.default_rng(11)
    t = [
        {"image": np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255]]], np.uint8)},
        {"image": np.array([[[0, 0, 0], [255, 255, 255], [128, 128, 128]]], np.uint8)},
        {"image": np.full((2, 2, 3), 1, np.uint8)},
    ]
    for h, w in [(5, 7), (64, 48), (480, 640), (2048, 2048)]:
        t.append({"image": rng.integers(0, 256, (h, w, 3), dtype=np.uint8)})
    # illustrative sample (F-007)
    t.append({"image": demo.rgb_u8()})
    return t
