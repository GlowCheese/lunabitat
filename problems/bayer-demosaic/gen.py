import numpy as np


def tests():
    rng = np.random.default_rng(37)
    t = [
        {"mosaic": np.array([[0.8, 0.5], [0.5, 0.2]])},
        {"mosaic": np.full((4, 4), 0.3)},
        {"mosaic": np.arange(24, dtype=float).reshape(4, 6) / 24},
    ]
    for h, w in [(16, 20), (240, 320), (2048, 2048)]:
        y, x = np.mgrid[0:h, 0:w]
        rgb = np.stack([0.5 + 0.4 * np.sin(x / 13), 0.5 + 0.4 * np.cos(y / 17), 0.5 + 0.4 * np.sin((x + y) / 23)], -1)
        rgb = np.clip(rgb + rng.normal(0, 0.02, rgb.shape), 0, 1)
        m = np.where((y % 2 == 0) & (x % 2 == 0), rgb[..., 0], np.where((y % 2 == 1) & (x % 2 == 1), rgb[..., 2], rgb[..., 1]))
        t.append({"mosaic": m})
    return t
