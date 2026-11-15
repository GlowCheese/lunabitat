import numpy as np


def smooth_color(rng, h, w):
    y, x = np.mgrid[0:h, 0:w] / max(h, w)
    out = np.zeros((h, w, 3))
    for c in range(3):
        a, b, p = rng.uniform(1, 4, 3)
        out[..., c] = 0.45 + 0.2 * np.sin(a * 6 * x + p) * np.cos(b * 6 * y)
    return out


def disc(h, w, cx, cy, r):
    y, x = np.mgrid[0:h, 0:w]
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def scene(rng, h, w):
    img = smooth_color(rng, h, w)
    for _ in range(int(rng.integers(1, 4))):
        m = disc(h, w, rng.uniform(0, w), rng.uniform(0, h), rng.uniform(4, 10))
        img[m] = rng.uniform(0.9, 1.0)
    for _ in range(int(rng.integers(1, 4))):
        m = disc(h, w, rng.uniform(0, w), rng.uniform(0, h), rng.uniform(12, 30))
        img[m] = [rng.uniform(0.45, 0.6), rng.uniform(0.1, 0.2), rng.uniform(0.1, 0.2)]
    r = rng.uniform(3, 6)
    cx, cy = rng.uniform(r + 2, w - r - 2), rng.uniform(r + 2, h - r - 2)
    img[disc(h, w, cx, cy, r)] = [rng.uniform(0.95, 1.0), rng.uniform(0.05, 0.25), rng.uniform(0.05, 0.25)]
    img = np.clip(img + rng.normal(0, 0.03, img.shape), 0, 1)
    return img, np.array([cx, cy])


def tests():
    rng = np.random.default_rng(62)
    t = []
    for b, h, w in [(3, 120, 160), (10, 200, 200), (20, 240, 320), (30, 480, 480)]:
        imgs, centers = zip(*(scene(rng, h, w) for _ in range(b)))
        t.append({"images": np.stack(imgs), "_centers": np.stack(centers)})
    return t
