import numpy as np

import demo


def scene(rng, h, w, n):
    img = np.zeros((h, w))
    for _ in range(n):
        y0, x0 = rng.integers(0, h), rng.integers(0, w)
        y1, x1 = y0 + rng.integers(2, max(3, h // 3)), x0 + rng.integers(2, max(3, w // 3))
        img[y0:y1, x0:x1] = rng.uniform(0, 1)
    return np.clip(img + rng.normal(0, 0.01, (h, w)), 0, 1)


def tests():
    rng = np.random.default_rng(31)
    corner = np.zeros((7, 7))
    corner[3:, 3:] = 1.0
    t = [{"image": corner, "k": 0.05}, {"image": np.ones((4, 5)), "k": 0.04}, {"image": np.array([[0.2]]), "k": 0.06}]
    for (h, w), n, k in [((32, 40), 4, 0.05), ((200, 160), 10, 0.04), ((1024, 1024), 40, 0.06)]:
        t.append({"image": scene(rng, h, w, n), "k": k})
    # illustrative sample (F-007)
    t.append({"image": demo.gray(), "k": 0.05})
    return t
