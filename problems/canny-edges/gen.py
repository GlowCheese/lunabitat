import numpy as np

import demo


def blur(img, sigma):
    """Separable Gaussian blur, replicate borders."""
    r = int(np.ceil(3 * sigma))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    for axis in (0, 1):
        pad = [(r, r) if a == axis else (0, 0) for a in (0, 1)]
        p = np.pad(img, pad, mode="edge")
        n = img.shape[axis]
        img = sum(w * np.take(p, np.arange(i, i + n), axis=axis) for i, w in enumerate(k))
    return img


def u8(img):
    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


def example():
    """The statement's example: a strong edge, a faint one that touches it, a faint one that does not."""
    img = np.zeros((5, 9), np.uint8)
    img[2:, :4] = 10
    img[:, 4:] = 200
    img[:, 7:] = 210
    return img


def disc(n, radius, contrast, sigma=1.0):
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    return u8(30 + contrast * blur((np.hypot(x, y) < radius).astype(float), sigma))


def fading_edge(h, w, weakest, strongest):
    """A horizontal edge whose contrast grows from left to right: only its right end is strong."""
    img = np.full((h, w), 20.0)
    img[h // 2 :] += np.linspace(weakest, strongest, w)
    return u8(img)


def fading_slant(h, w, slope, weakest, strongest, sigma=0.8):
    """The same on a slanted edge: one pixel per column, so most of its links are diagonal."""
    y, x = np.mgrid[0:h, 0:w]
    side = blur((y > h / 2 + slope * (x - w / 2)).astype(float), sigma)
    return u8(20 + side * np.linspace(weakest, strongest, w))


def fading_diagonal(n, weakest, strongest, sigma=0.7):
    """An edge along the main diagonal (a staircase after thinning), strong only near the bottom-right corner."""
    y, x = np.mgrid[0:n, 0:n]
    side = blur((x > y).astype(float), sigma)
    return u8(20 + side * (weakest + (strongest - weakest) * ((x + y) / (2 * n - 2)) ** 2))


def spiral(h, w, pitch, width, weak, strong, core, sigma=1.0, rng=None, noise=0.0):
    """A spiral stroke, faint everywhere except near the centre, where its contrast rises smoothly:
    the whole stroke hangs on those few strong pixels, through a chain as long as the spiral."""
    y, x = np.mgrid[0:h, 0:w]
    y, x = y - (h - 1) / 2, x - (w - 1) / 2
    r, theta = np.hypot(x, y), np.arctan2(y, x)
    phase = (r - pitch * theta / (2 * np.pi)) % pitch
    stroke = (np.abs(phase - pitch / 2) < width / 2) & (r > pitch / 2)
    img = 40 + blur(stroke * (weak + (strong - weak) * np.exp(-((r / core) ** 2))), sigma)
    if rng is not None:
        img = img + rng.normal(0, noise, (h, w))
    return u8(img)


def scene(rng, h, w, n, sigma, noise):
    """Discs, rotated boxes and strokes whose contrast is scaled by a smooth light field, so every
    outline runs from strong to faint; then blur and a little noise."""
    img = np.zeros((h, w))
    unit = min(30.0, 0.3 * max(h, w))
    for _ in range(n):
        cy, cx = rng.uniform(0, h), rng.uniform(0, w)
        s = rng.uniform(0.15, 1.0) * unit
        a = rng.uniform(0, np.pi)
        reach = int(2.5 * s) + 2
        y0, y1 = max(0, int(cy) - reach), min(h, int(cy) + reach + 1)
        x0, x1 = max(0, int(cx) - reach), min(w, int(cx) + reach + 1)
        y, x = np.mgrid[y0:y1, x0:x1]
        u = (x - cx) * np.cos(a) + (y - cy) * np.sin(a)
        v = -(x - cx) * np.sin(a) + (y - cy) * np.cos(a)
        kind = rng.integers(0, 3)
        if kind == 0:
            inside = u * u + v * v < s * s
        elif kind == 1:
            inside = (np.abs(u) < s) & (np.abs(v) < s * rng.uniform(0.3, 1.0))
        else:
            inside = (np.abs(u) < 2.5 * s) & (np.abs(v) < rng.uniform(1.0, 3.0))
        img[y0:y1, x0:x1][inside] = rng.uniform(0.15, 1.0)
    y, x = np.mgrid[0:h, 0:w]
    py, px = rng.uniform(4, 12, 2) * unit
    light = 0.5 + 0.5 * np.sin(2 * np.pi * y / py + rng.uniform(0, 6)) * np.sin(2 * np.pi * x / px + rng.uniform(0, 6))
    img = 30 + 200 * img * (0.06 + 0.94 * light**2)
    return u8(blur(img, sigma) + rng.normal(0, noise, (h, w)))


def tests():
    rng = np.random.default_rng(1986)
    ex = example()
    step = np.array([[0, 0, 100, 100]] * 3, np.uint8)
    row = np.array([[0, 0, 10, 40, 90, 100, 100, 60, 20, 20, 80, 0]], np.uint8)
    t = [
        {"image": ex, "low": 30, "high": 150},
        {"image": np.full((4, 6), 77, np.uint8), "low": 1, "high": 1},
        {"image": np.array([[200]], np.uint8), "low": 1, "high": 1},
        {"image": step, "low": 400, "high": 400},  # a two-pixel tie; M equals both thresholds
        {"image": ex, "low": 40, "high": 800},  # M == low and M == high both count
        {"image": ex, "low": 41, "high": 800},
        {"image": ex, "low": 40, "high": 801},  # nothing strong: nothing at all
        {"image": row, "low": 100, "high": 200},
        {"image": row.T.copy(), "low": 100, "high": 200},
        {"image": rng.integers(0, 256, (6, 7)).astype(np.uint8), "low": 1, "high": 1},  # every direction, borders
        {"image": rng.integers(0, 256, (9, 5)).astype(np.uint8), "low": 150, "high": 500},
        {"image": disc(24, 8.0, 150), "low": 60, "high": 60},  # thinning only, every direction
        {"image": disc(31, 11.5, 90, sigma=1.5), "low": 20, "high": 20},
    ]
    fade = fading_edge(12, 48, 6, 80)
    t += [
        {"image": fade, "low": 30, "high": 250},  # the chain runs right to left
        {"image": fade.T.copy(), "low": 30, "high": 250},  # … bottom to top
        {"image": np.flipud(fade.T).copy(), "low": 30, "high": 250},  # … top to bottom
        {"image": fading_diagonal(40, 8, 110), "low": 25, "high": 240},  # sector 135°
        {"image": np.fliplr(fading_diagonal(40, 8, 110)).copy(), "low": 25, "high": 240},  # sector 45°
        {"image": fading_slant(30, 60, 0.3, 8, 90), "low": 20, "high": 220},  # diagonal links: 8-connectivity
        {"image": np.rot90(fading_slant(30, 60, -0.4, 8, 90)).copy(), "low": 20, "high": 220},
        {"image": spiral(64, 64, 10, 4, 14, 150, 9), "low": 20, "high": 200},
    ]
    for (h, w), n, sigma, noise, low, high in [
        ((32, 40), 8, 1.0, 0.0, 30, 150),
        ((100, 80), 25, 1.0, 1.0, 30, 150),
        ((300, 400), 150, 1.2, 1.5, 30, 180),
        ((1, 500), 20, 1.0, 1.0, 20, 100),
        ((1024, 700), 800, 1.2, 1.5, 30, 200),
        ((1024, 1024), 500, 1.5, 1.5, 40, 220),
    ]:
        t.append({"image": scene(rng, h, w, n, sigma, noise), "low": low, "high": high})
    # one faint spiral hanging on a strong core: the longest chains
    t.append({"image": spiral(1024, 1024, 36, 12, 14, 150, 30, rng=rng, noise=0.4), "low": 22, "high": 220})
    # illustrative sample (F-007)
    t.append({"image": u8(255 * blur(demo.gray(), 1.0)), "low": 20, "high": 300})
    return t
