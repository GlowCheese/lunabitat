import numpy as np

import demo


def blobs(rng, h, w, density, smooth):
    noise = rng.normal(0, 1, (h, w))
    for _ in range(smooth):
        noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, -1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 1)) / 5
    return noise > np.quantile(noise, 1 - density)


def tests():
    rng = np.random.default_rng(22)
    t = [
        {"mask": np.array([[1, 1, 0, 1], [0, 0, 0, 1], [1, 0, 1, 0]], bool)},
        {"mask": np.zeros((3, 4), bool)},
        {"mask": np.ones((2, 2), bool)},
        {"mask": (np.indices((6, 6)).sum(0) % 2 == 0)},
        {"mask": np.array([[1, 0, 1], [1, 0, 1], [1, 1, 1]], bool)},
    ]
    for (h, w), d, s in [((20, 30), 0.3, 1), ((64, 64), 0.5, 3), ((256, 200), 0.4, 4), ((512, 512), 0.45, 5)]:
        t.append({"mask": blobs(rng, h, w, d, s)})
    # illustrative sample (F-007)
    t.append({"mask": demo.mask()})
    return t
