import numpy as np


def solve(image):
    r, g, b = image[..., 0], image[..., 1], image[..., 2]
    mx = image.max(-1)
    mn = image.min(-1)
    d = mx - mn
    safe = np.where(d > 0, d, 1)
    h = np.where(r == mx, 60 * np.mod((g - b) / safe, 6), np.where(g == mx, 60 * ((b - r) / safe + 2), 60 * ((r - g) / safe + 4)))
    h = np.where(d > 0, h, 0.0)
    s = np.where(mx > 0, d / np.where(mx > 0, mx, 1), 0.0)
    return np.stack([h, s, mx], axis=-1)
