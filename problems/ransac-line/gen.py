import numpy as np


def tests():
    rng = np.random.default_rng(45)
    t = []
    for n, frac in [(50, 0.7), (100, 0.5), (300, 0.4), (500, 0.6), (1000, 0.45), (2000, 0.4), (5000, 0.5), (200, 0.7)]:
        ang = rng.uniform(0, np.pi)
        a, b = np.cos(ang), np.sin(ang)
        p0 = rng.uniform(30, 70, 2)
        c = -(a * p0[0] + b * p0[1])
        k = int(n * frac)
        s = rng.uniform(-150, 150, k * 4)
        pts = p0 + s[:, None] * np.array([-b, a])
        pts = pts[(pts >= 0).all(1) & (pts <= 100).all(1)][:k]
        pts = pts + rng.normal(0, 0.5, pts.shape)
        out = rng.uniform(0, 100, (n - len(pts), 2))
        allp = np.concatenate([pts, out])
        rng.shuffle(allp)
        t.append({"points": allp, "_line": np.array([a, b, c])})
    return t
