import numpy as np


def tests():
    rng = np.random.default_rng(55)
    t = [
        {"pred": np.array([[0, 0, 1], [1, 1, 1]]), "gt": np.array([[0, 1, 1], [1, 1, 0]]), "num_classes": 3},
        {"pred": np.zeros((2, 2), int), "gt": np.zeros((2, 2), int), "num_classes": 2},
    ]
    for (h, w), c in [((20, 30), 4), ((256, 256), 21), ((2048, 2048), 19), ((512, 512), 150)]:
        gt = (np.add.outer(np.arange(h) // 17, np.arange(w) // 23) * 7) % c
        pred = np.where(rng.uniform(0, 1, (h, w)) < 0.8, gt, rng.integers(0, c, (h, w)))
        t.append({"pred": pred, "gt": gt, "num_classes": c})
    return t
