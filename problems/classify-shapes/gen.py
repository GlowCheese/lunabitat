import numpy as np


def shape(rng, h, w, cls):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    size = rng.uniform(10, min(h, w) * 0.35)
    cx, cy = rng.uniform(size + 2, w - size - 2), rng.uniform(size + 2, h - size - 2)
    a = rng.uniform(0, 2 * np.pi)
    dx, dy = x - cx, y - cy
    u = dx * np.cos(a) + dy * np.sin(a)
    v = -dx * np.sin(a) + dy * np.cos(a)
    if cls == 0:
        return u * u + v * v <= size * size
    if cls == 1:
        s = size / np.sqrt(2)
        return (np.abs(u) <= s) & (np.abs(v) <= s)
    inside = np.ones((h, w), bool)
    for k in range(3):
        t = a + k * 2 * np.pi / 3
        inside &= dx * np.cos(t) + dy * np.sin(t) <= size / 2
    return inside


def tests():
    rng = np.random.default_rng(42)
    t = []
    for b, h, w in [(6, 64, 64), (30, 96, 128), (100, 128, 128), (200, 256, 256)]:
        cls = rng.integers(0, 3, b)
        t.append({"masks": np.stack([shape(rng, h, w, c) for c in cls]), "_classes": cls})
    return t
