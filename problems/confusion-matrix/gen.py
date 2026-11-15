import numpy as np


def tests():
    rng = np.random.default_rng(52)
    t = [
        {"y_true": np.array([0, 0, 1, 2, 2]), "y_pred": np.array([0, 1, 1, 2, 0]), "num_classes": 3},
        {"y_true": np.array([0]), "y_pred": np.array([0]), "num_classes": 4},
    ]
    for n, c in [(50, 5), (10000, 10), (5000000, 21), (200000, 1000)]:
        yt = rng.integers(0, c, n)
        yp = np.where(rng.uniform(0, 1, n) < 0.7, yt, rng.integers(0, c, n))
        t.append({"y_true": yt, "y_pred": yp, "num_classes": c})
    return t
