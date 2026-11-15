import numpy as np


def page(rng, h, w):
    img = np.full((h, w), 0.92)
    lh = int(rng.integers(8, 15))
    gap = int(rng.integers(max(10, lh), 2 * lh + 6))
    y = int(rng.integers(15, 40))
    n = 0
    while y + lh < h - 15 and n < 30:
        x = int(rng.integers(10, 40))
        right = int(rng.uniform(0.25, 1.0) * (w - 20))
        while x < right:
            ww = int(rng.integers(lh, 5 * lh))
            img[y : y + lh, x : min(x + ww, right)] = rng.uniform(0.05, 0.3)
            x += ww + int(rng.integers(lh // 2 + 2, lh + 4))
        n += 1
        y += lh + gap + int(rng.integers(-2, 3))
    for _ in range(int(rng.integers(0, 25))):
        sy, sx = rng.integers(0, h - 2), rng.integers(0, w - 2)
        img[sy : sy + 2, sx : sx + 2] = 0.1
    ang = np.deg2rad(rng.uniform(-0.5, 0.5))
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    src_y = np.clip(np.round(yy + (xx - w / 2) * np.tan(ang)).astype(int), 0, h - 1)
    img = img[src_y, xx.astype(int)]
    img = img - 0.1 * (xx / w) + rng.normal(0, 0.03, (h, w))
    return np.clip(img, 0, 1), n


def tests():
    rng = np.random.default_rng(66)
    t = []
    for b, h, w in [(3, 300, 200), (10, 400, 300), (20, 600, 450), (30, 800, 600)]:
        pages, counts = zip(*(page(rng, h, w) for _ in range(b)))
        t.append({"pages": np.stack(pages), "_counts": np.array(counts)})
    return t
