import numpy as np

import demo


def blur(img, n):
    for _ in range(n):
        p = np.pad(img, 1, mode="edge")
        img = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + img) / 5
    return img


def tests():
    rng = np.random.default_rng(61)
    flat = np.full((5, 5), 0.5)
    checker = (np.indices((5, 5)).sum(0) % 2).astype(float)
    t = [{"images": np.stack([flat, checker])}, {"images": np.zeros((1, 3, 3))}]
    for b, h, w in [(3, 20, 30), (10, 128, 128), (50, 256, 256), (4, 1024, 1024)]:
        base = rng.uniform(0, 1, (h, w))
        t.append({"images": np.stack([blur(base, int(k)) for k in rng.integers(0, 6, b)])})
    # illustrative sample (F-007)
    g = demo.gray()
    soft = g.copy()
    for _ in range(4):
        p = np.pad(soft, 1, mode="edge")
        soft = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + soft) / 5
    t.append({"images": np.stack([g, soft])})
    return t
