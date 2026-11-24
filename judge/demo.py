"""A small synthetic scene for illustrative sample tests (F-007): a sky, a sun, a house and a
fence on grass, so a sample shows what an operation does to a picture rather than to noise.

gen.py files import it (`import demo`): the judge puts its own folder on the import path.
Everything is deterministic.
"""

from __future__ import annotations

from collections import deque

import numpy as np


def rgb(h: int = 120, w: int = 160) -> np.ndarray:
    """(h, w, 3) float image in [0, 1]."""
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    img = np.empty((h, w, 3))
    sky = np.stack([0.45 + 0.3 * y, 0.65 + 0.2 * y, 0.95 - 0.1 * y], -1)
    grass = np.stack([0.25 + 0.05 * np.sin(40 * x), 0.55 + 0.1 * (y - 0.6), 0.2 + 0 * x], -1)
    horizon = y > 0.62
    img[:] = np.where(horizon[..., None], grass, sky)
    sun = (x - 0.82) ** 2 + ((y - 0.2) * h / w) ** 2 < 0.07**2
    img[sun] = [1.0, 0.85, 0.3]
    wall = (x > 0.18) & (x < 0.48) & (y > 0.42) & (y < 0.78)
    img[wall] = [0.85, 0.75, 0.6]
    roof = (y > 0.22) & (y <= 0.42) & (np.abs(x - 0.33) < (y - 0.22) * 0.95)
    img[roof] = [0.6, 0.15, 0.12]
    door = (x > 0.3) & (x < 0.36) & (y > 0.6) & (y < 0.78)
    img[door] = [0.35, 0.2, 0.1]
    window = (x > 0.21) & (x < 0.27) & (y > 0.48) & (y < 0.56)
    img[window] = [0.7, 0.85, 1.0]
    for k in range(6):
        post = (np.abs(x - (0.58 + 0.065 * k)) < 0.012) & (y > 0.58) & (y < 0.8)
        img[post] = [0.95, 0.95, 0.95]
    rail = (x > 0.56) & (x < 0.94) & (np.abs(y - 0.66) < 0.012)
    img[rail] = [0.95, 0.95, 0.95]
    return img


def rgb_u8(h: int = 120, w: int = 160) -> np.ndarray:
    return np.clip(rgb(h, w) * 255 + 0.5, 0, 255).astype(np.uint8)


def gray(h: int = 120, w: int = 160) -> np.ndarray:
    """(h, w) float image in [0, 1] (BT.601 luma of rgb())."""
    return rgb(h, w) @ np.array([0.299, 0.587, 0.114])


def gray_u8(h: int = 120, w: int = 160) -> np.ndarray:
    return np.clip(gray(h, w) * 255 + 0.5, 0, 255).astype(np.uint8)


def mask(h: int = 120, w: int = 160) -> np.ndarray:
    """The bright and reddish objects (sun, house, fence) as a boolean mask."""
    c = rgb(h, w)
    return (c[..., 0] > 0.55) & (c[..., 2] < 0.75) | (c.min(-1) > 0.9)


def labels(m: np.ndarray) -> np.ndarray:
    """4-connected components of a mask, labelled 1..K in raster order."""
    h, w = m.shape
    out = np.zeros((h, w), np.int64)
    k = 0
    for y in range(h):
        for x in range(w):
            if m[y, x] and not out[y, x]:
                k += 1
                out[y, x] = k
                q = deque([(y, x)])
                while q:
                    cy, cx = q.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not out[ny, nx]:
                            out[ny, nx] = k
                            q.append((ny, nx))
    return out


def salt_pepper(img: np.ndarray, p: float = 0.06, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = img.copy()
    u = rng.uniform(0, 1, img.shape[:2])
    out[u < p / 2] = 0.0
    out[u > 1 - p / 2] = 1.0
    return out
