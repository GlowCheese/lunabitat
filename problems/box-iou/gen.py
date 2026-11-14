import numpy as np


def boxes(rng, n, size=100.0):
    p = rng.uniform(0, size, (n, 2))
    wh = rng.uniform(0, size / 3, (n, 2))
    return np.concatenate([p, p + wh], axis=1)


def tests():
    rng = np.random.default_rng(1)
    t = [
        {"a": np.array([[0, 0, 2, 2]], float), "b": np.array([[1, 1, 3, 3], [5, 5, 6, 6]], float)},
        {"a": np.array([[0, 0, 4, 4]], float), "b": np.array([[1, 1, 2, 2], [0, 0, 4, 4], [4, 0, 6, 4]], float)},
        {"a": np.array([[0, 0, 0, 0], [1, 1, 1, 3]], float), "b": np.array([[0, 0, 0, 0], [0, 0, 2, 2]], float)},
        {"a": np.array([[0, 0, 2, 2]], float), "b": np.array([[3, 0, 5, 2], [0, 3, 2, 5], [3, 3, 5, 5]], float)},
    ]
    for n, m in [(5, 7), (50, 40), (300, 300)]:
        t.append({"a": boxes(rng, n), "b": boxes(rng, m)})
    t.append({"a": boxes(rng, 2000), "b": boxes(rng, 2000)})
    return t
