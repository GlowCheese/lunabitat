import numpy as np

import demo


def tests():
    rng = np.random.default_rng(32)
    t = [
        {"image": np.array([[0, 1, 2], [3, 4, 5]], float), "template": np.array([[4, 5]], float)},
        {"image": np.ones((3, 3)), "template": np.ones((3, 3))},
        {"image": np.arange(12, dtype=float).reshape(3, 4) / 12, "template": np.array([[0.5]])},
    ]
    for (H, W), (h, w) in [((20, 25), (5, 4)), ((100, 80), (16, 16)), ((512, 512), (48, 40))]:
        img = rng.uniform(0, 1, (H, W))
        y, x = rng.integers(0, H - h + 1), rng.integers(0, W - w + 1)
        t.append({"image": img, "template": img[y : y + h, x : x + w] + rng.normal(0, 0.01, (h, w))})
    # illustrative sample (F-007)
    g = demo.gray()
    t.append({"image": g, "template": g[40:64, 20:50].copy()})
    return t
