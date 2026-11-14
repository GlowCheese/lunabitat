import numpy as np


def desk(rng, h, w):
    f = np.fft.fft2(rng.normal(0, 1, (h, w)))
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None, :]
    t = np.real(np.fft.ifft2(f / (1 + 30 * np.hypot(fx, fy)) ** 2))
    t = (t - t.min()) / (t.max() - t.min())
    return 0.1 + 0.25 * t


def order(corners):
    s, d = corners.sum(1), corners[:, 0] - corners[:, 1]
    return np.array([corners[np.argmin(s)], corners[np.argmax(d)], corners[np.argmax(s)], corners[np.argmin(d)]])


def scene(rng, h, w):
    pw, ph = rng.uniform(0.35, 0.65) * w, rng.uniform(0.35, 0.65) * h
    cx, cy = rng.uniform(0.4, 0.6) * w, rng.uniform(0.4, 0.6) * h
    a = np.deg2rad(rng.uniform(-20, 20))
    base = np.array([[-pw / 2, -ph / 2], [pw / 2, -ph / 2], [pw / 2, ph / 2], [-pw / 2, ph / 2]])
    base += rng.uniform(-0.05, 0.05, (4, 2)) * [pw, ph]
    rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    corners = base @ rot.T + [cx, cy]
    y, x = np.mgrid[0:h, 0:w].astype(float)
    inside = np.ones((h, w), bool)
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        inside &= (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0) >= 0
    paper = rng.uniform(0.75, 0.9) - 0.05 * (x / w)
    img = np.where(inside, paper, desk(rng, h, w)) + rng.normal(0, 0.03, (h, w))
    return np.clip(img, 0, 1), order(corners)


def tests():
    rng = np.random.default_rng(44)
    t = []
    for b, h, w in [(2, 200, 200), (5, 240, 320), (10, 300, 300), (20, 480, 600)]:
        imgs, corners = zip(*(scene(rng, h, w) for _ in range(b)))
        t.append({"images": np.stack(imgs), "_corners": np.stack(corners)})
    return t
