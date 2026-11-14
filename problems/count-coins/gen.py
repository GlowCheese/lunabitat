import numpy as np


def scene(rng, h, w):
    y, x = np.mgrid[0:h, 0:w]
    gx, gy = rng.uniform(-1, 1, 2)
    img = 0.25 + 0.12 * (gx * (x / w - 0.5) + gy * (y / h - 0.5))
    n = int(rng.integers(0, 16))
    placed = []
    for _ in range(500):
        if len(placed) == n:
            break
        r = rng.uniform(8, 20)
        cx, cy = rng.uniform(r + 2, w - r - 2), rng.uniform(r + 2, h - r - 2)
        if all((cx - px) ** 2 + (cy - py) ** 2 > (r + pr + 4) ** 2 for px, py, pr in placed):
            placed.append((cx, cy, r))
    for cx, cy, r in placed:
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        img = np.where(d <= r, rng.uniform(0.75, 0.9) - 0.1 * (d / r) ** 2, img)
    for _ in range(int(rng.integers(0, 12))):
        cx, cy = rng.integers(0, w), rng.integers(0, h)
        s = int(rng.integers(1, 3))
        img[max(0, cy - s) : cy + s, max(0, cx - s) : cx + s] = rng.uniform(0.75, 0.9)
    img = img + rng.normal(0, 0.04, (h, w))
    return np.clip(img, 0, 1), len(placed)


def tests():
    rng = np.random.default_rng(41)
    t = []
    for b, h, w in [(4, 128, 128), (10, 160, 240), (20, 256, 256), (30, 300, 400), (40, 512, 512)]:
        imgs, counts = zip(*(scene(rng, h, w) for _ in range(b)))
        t.append({"images": np.stack(imgs), "_counts": np.array(counts)})
    return t
