import numpy as np


def rects(rng, h, w, q):
    y = np.sort(rng.integers(0, h + 1, (q, 2)), axis=1)
    x = np.sort(rng.integers(0, w + 1, (q, 2)), axis=1)
    return np.stack([y[:, 0], x[:, 0], y[:, 1], x[:, 1]], axis=1)


def tests():
    rng = np.random.default_rng(24)
    t = [
        {"image": np.array([[1, 2], [3, 4]], float), "rects": np.array([[0, 0, 2, 2], [1, 0, 2, 2], [0, 1, 1, 2], [1, 1, 1, 2]])},
        {"image": np.array([[0.5]]), "rects": np.array([[0, 0, 1, 1], [0, 0, 0, 1], [1, 1, 1, 1]])},
    ]
    for (h, w), q in [((10, 12), 50), ((300, 200), 5000), ((2000, 2000), 200000)]:
        t.append({"image": rng.uniform(0, 1, (h, w)), "rects": rects(rng, h, w, q)})
    return t
