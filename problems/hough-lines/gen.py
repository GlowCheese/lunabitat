import numpy as np


def lines_image(rng, h, w, n_lines, noise):
    img = np.zeros((h, w), bool)
    for _ in range(n_lines):
        x0, y0, x1, y1 = rng.uniform(0, w - 1), rng.uniform(0, h - 1), rng.uniform(0, w - 1), rng.uniform(0, h - 1)
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        xs = np.round(np.linspace(x0, x1, n)).astype(int)
        ys = np.round(np.linspace(y0, y1, n)).astype(int)
        img[ys, xs] = True
    img |= rng.uniform(0, 1, (h, w)) < noise
    return img


def tests():
    rng = np.random.default_rng(36)
    v = np.zeros((3, 3), bool)
    v[:, 1] = True
    t = [{"edges": v, "n_theta": 2}, {"edges": np.zeros((4, 5), bool), "n_theta": 10}, {"edges": np.ones((1, 1), bool), "n_theta": 1}]
    for (h, w), n, noise, nt in [((40, 50), 3, 0.01, 90), ((300, 200), 6, 0.005, 180), ((1024, 1024), 20, 0.03, 360)]:
        t.append({"edges": lines_image(rng, h, w, n, noise), "n_theta": nt})
    return t
