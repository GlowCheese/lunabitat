import numpy as np


def random_h(rng, scale):
    h = np.eye(3)
    h[:2, :2] += rng.normal(0, 0.2, (2, 2))
    h[:2, 2] = rng.normal(0, scale / 4, 2)
    h[2, :2] = rng.normal(0, 0.5 / scale, 2)
    return h


def project(h, p):
    q = np.c_[p, np.ones(len(p))] @ h.T
    return q[:, :2] / q[:, 2:]


def tests():
    rng = np.random.default_rng(8)
    t = [
        {"src": np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), "dst": np.array([[0, 0], [2, 0], [2, 2], [0, 2]], float)},
        {"src": np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), "dst": np.array([[0, 0], [1, 0], [0.8, 0.6], [0.2, 0.6]], float)},
    ]
    for n, scale, noise in [(4, 100, 0), (8, 640, 0), (20, 1920, 0), (50, 640, 0.5), (200, 3000, 1.0), (500, 1920, 2.0)]:
        h = random_h(rng, scale)
        src = rng.uniform(0, scale, (n, 2))
        dst = project(h, src) + rng.normal(0, noise, (n, 2))
        t.append({"src": src, "dst": dst})
    return t
