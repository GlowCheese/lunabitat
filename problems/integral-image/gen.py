import numpy as np

import demo


def tests():
    rng = np.random.default_rng(51)
    t = [{"image": np.array([[1, 2], [3, 4]], float)}, {"image": np.array([[0.5]])}, {"image": np.ones((1, 7))}]
    for h, w in [(5, 9), (100, 80), (2048, 2048)]:
        t.append({"image": rng.uniform(0, 1, (h, w))})
    # illustrative sample (F-007)
    t.append({"image": demo.gray()})
    return t
