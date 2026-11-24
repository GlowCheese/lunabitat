import numpy as np

import demo


def bimodal(rng, h, w, m0, m1, s):
    mask = rng.uniform(0, 1, (h, w)) < 0.4
    img = np.where(mask, rng.normal(m1, s, (h, w)), rng.normal(m0, s, (h, w)))
    return np.clip(img, 0, 255).astype(np.uint8)


def tests():
    rng = np.random.default_rng(21)
    t = [
        {"image": np.array([[10, 10, 200, 200]], np.uint8)},
        {"image": np.full((3, 3), 77, np.uint8)},
        {"image": np.array([[0, 255]], np.uint8)},
        {"image": np.arange(256, dtype=np.uint8).reshape(16, 16)},
    ]
    for (h, w), m0, m1, s in [((20, 20), 50, 180, 20), ((100, 300), 90, 120, 15), ((480, 640), 30, 220, 40), ((2048, 2048), 100, 160, 25)]:
        t.append({"image": bimodal(rng, h, w, m0, m1, s)})
    # illustrative sample (F-007)
    t.append({"image": demo.gray_u8()})
    return t
