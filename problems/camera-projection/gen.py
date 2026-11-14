import numpy as np


def rotation(rng):
    q = rng.normal(0, 1, 4)
    a, b, c, d = q / np.linalg.norm(q)
    return np.array([
        [a*a + b*b - c*c - d*d, 2*(b*c - a*d), 2*(b*d + a*c)],
        [2*(b*c + a*d), a*a - b*b + c*c - d*d, 2*(c*d - a*b)],
        [2*(b*d - a*c), 2*(c*d + a*b), a*a - b*b - c*c + d*d],
    ])


def tests():
    rng = np.random.default_rng(34)
    K0 = np.array([[100, 0, 50], [0, 100, 40], [0, 0, 1]], float)
    t = [{"points": np.array([[0, 0, 5], [1, 2, 10]], float), "K": K0, "R": np.eye(3), "t": np.zeros(3)}]
    for n in [5, 1000, 1000000]:
        R = rotation(rng)
        K = np.array([[rng.uniform(300, 1500), rng.uniform(-2, 2), rng.uniform(200, 900)], [0, rng.uniform(300, 1500), rng.uniform(200, 600)], [0, 0, 1]])
        cam = np.c_[rng.uniform(-5, 5, (n, 2)), rng.uniform(2, 50, n)]
        tvec = rng.normal(0, 3, 3)
        world = (cam - tvec) @ R
        t.append({"points": world, "K": K, "R": R, "t": tvec})
    return t
