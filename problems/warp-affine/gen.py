import numpy as np

import demo


def tests():
    rng = np.random.default_rng(35)
    img3 = np.arange(9, dtype=float).reshape(3, 3)
    t = [
        {"image": img3, "M": np.array([[1, 0, 1], [0, 1, 0]], float)},
        {"image": img3, "M": np.array([[1, 0, 0], [0, 1, 0]], float)},
        {"image": img3, "M": np.array([[2, 0, 0], [0, 2, 0]], float)},
    ]
    for h, w in [(20, 30), (120, 90), (1024, 768)]:
        a = rng.uniform(-0.6, 0.6)
        s = rng.uniform(0.7, 1.4)
        c, si = np.cos(a) * s, np.sin(a) * s
        M = np.array([[c, -si + rng.uniform(-0.1, 0.1), rng.uniform(-0.2, 0.2) * w + 0.123], [si, c, rng.uniform(-0.2, 0.2) * h + 0.371]])
        t.append({"image": rng.uniform(0, 1, (h, w)), "M": M})
    # illustrative sample (F-007)
    a = np.deg2rad(15)
    c, s = np.cos(a), np.sin(a)
    t.append({"image": demo.gray(), "M": np.array([[c, -s, 80 - 80 * c + 60 * s], [s, c, 60 - 80 * s - 60 * c]])})
    return t
