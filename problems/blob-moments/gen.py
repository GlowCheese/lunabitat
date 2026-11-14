import numpy as np


def ellipse(h, w, cx, cy, a, b, theta):
    y, x = np.mgrid[0:h, 0:w]
    dx, dy = x - cx, y - cy
    u = dx * np.cos(theta) + dy * np.sin(theta)
    v = -dx * np.sin(theta) + dy * np.cos(theta)
    return (u / a) ** 2 + (v / b) ** 2 <= 1


def tests():
    rng = np.random.default_rng(25)
    bar = np.zeros((5, 5), bool)
    bar[2, :] = True
    col = np.zeros((6, 4), bool)
    col[:, 1] = True
    diag = np.eye(6, dtype=bool)
    t = [{"mask": bar}, {"mask": col}, {"mask": diag}]
    for h, w in [(40, 60), (200, 150), (2048, 2048)]:
        cx, cy = rng.uniform(0.3, 0.7) * w, rng.uniform(0.3, 0.7) * h
        a = rng.uniform(0.15, 0.3) * min(h, w)
        t.append({"mask": ellipse(h, w, cx, cy, a, a * rng.uniform(0.3, 0.7), rng.uniform(-1.4, 1.4))})
    return t
