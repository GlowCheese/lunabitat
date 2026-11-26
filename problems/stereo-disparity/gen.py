"""Synthetic rectified stereo pairs with exact ground truth.

A scene is a list of surfaces. Each has a texture glued to it, a region it covers and a disparity
that is linear in the left image's coordinates, d = a + b·x + c·y: b = c = 0 is a surface facing
the cameras, b ≠ 0 a wall seen at an angle, c > 0 a floor. A left pixel (x, y) of a surface lands
at (x − d, y) in the right image; since |b| < 1 that is invertible, so both views are rendered
exactly, the nearest surface (largest disparity) winning at every pixel.
"""

import numpy as np


def texture(rng, h, w):
    """Random texture with detail from a few pixels up to the whole surface; mean 0, std 1."""
    f = np.fft.rfft2(rng.normal(0, 1, (h, w)))
    r = np.hypot(np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None, :])
    img = np.fft.irfft2(f * np.exp(-((r / 0.22) ** 2)) / (0.02 + r) ** 0.8, (h, w))
    img -= img.mean()
    return img / img.std()


class Surface:
    def __init__(self, rng, h, w, pad, inside, a, b=0.0, c=0.0):
        self.inside, self.a, self.b, self.c = inside, a, b, c
        self.x0 = -pad  # the texture's column 0 is the left image's column -pad
        mean, std = rng.uniform(0.3, 0.6), rng.uniform(0.07, 0.11)
        self.tex = np.clip(mean + std * texture(rng, h, w + 3 * pad), 0.05, 0.85)

    def disparity(self, x, y):
        return self.a + self.b * x + self.c * y

    def colour(self, x, y):
        u = np.clip(x - self.x0, 0, self.tex.shape[1] - 1.001)
        i = np.floor(u).astype(int)
        f = u - i
        rows = np.broadcast_to(y, x.shape).astype(int)
        return self.tex[rows, i] * (1 - f) + self.tex[rows, i + 1] * f

    def from_right(self, xr, y):
        """The left-image column of the point of this surface seen at column xr of the right image."""
        return (xr + self.a + self.c * y) / (1 - self.b)


def plane():
    return lambda x, y: np.ones(np.broadcast(x, y).shape, bool)


def below(y0):
    return lambda x, y: np.broadcast_to(y >= y0, np.broadcast(x, y).shape)


def box(x0, x1, y0, y1):
    return lambda x, y: (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)


def disc(cx, cy, rx, ry):
    return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def render(surfaces, h, w):
    """Both views, the left view's true disparity, and which left pixels the right camera sees."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    left, right = np.zeros((h, w)), np.zeros((h, w))
    disp, owner = np.full((h, w), -np.inf), np.full((h, w), -1)
    depth_r = np.full((h, w), -np.inf)
    for k, s in enumerate(surfaces):
        d = s.disparity(x, y)
        win = s.inside(x, y) & (d > disp)
        left[win], disp[win], owner[win] = s.colour(x, y)[win], d[win], k
        xs = s.from_right(x, y)  # here x is a column of the right image
        d = xs - x
        win = s.inside(xs, y) & (d > depth_r)
        right[win], depth_r[win] = s.colour(xs, y)[win], d[win]
    xr = x - disp
    seen = xr >= 0
    for k, s in enumerate(surfaces):  # hidden in the right view behind a nearer surface?
        xs = s.from_right(xr, y)
        seen &= ~((owner != k) & s.inside(xs, y) & (xs - xr > disp + 1e-9))
    return left, right, disp, seen


GAIN_FIELD = 0.4  # amplitude of the smooth gain field around each test's base gain
OFFSET_FIELD = 0.1  # the same for the offset


def field(rng, h, w, amp, waves=3):
    """A smooth random field: a few plane waves of 1 to 2.5 cycles across the image, so the light
    changes in patches from a third of the image to the whole image wide."""
    y, x = np.mgrid[0:h, 0:w] / max(h, w)
    f = np.zeros((h, w))
    for _ in range(waves):
        k = rng.uniform(1.0, 2.5)
        th, ph = rng.uniform(0, 2 * np.pi, 2)
        f += np.cos(2 * np.pi * k * (x * np.cos(th) + y * np.sin(th)) + ph)
    return amp * f / waves


def camera(rng, left, right, noise, gain, offset):
    """Sensor noise on both views; the right camera has its own gain and offset, and both vary
    smoothly across the image (uneven light), so one global correction cannot undo them."""
    h, w = left.shape
    gain = 1 + 0.7 * (gain - 1) + field(rng, h, w, GAIN_FIELD)
    offset = 0.7 * offset + field(rng, h, w, OFFSET_FIELD)
    left = left + rng.normal(0, noise, (h, w))
    right = right * gain + offset + rng.normal(0, noise, (h, w))
    return np.clip(left, 0, 1), np.clip(right, 0, 1)


def scene(rng, h, w, dmax, objects):
    """A far wall, a floor rising towards the cameras, and objects in front of them."""
    pad = dmax + 8
    far = rng.uniform(0.05, 0.2) * dmax
    tilt = rng.uniform(-0.04, 0.04) * dmax / w
    surfaces = [Surface(rng, h, w, pad, plane(), far - tilt * w / 2 + 0.03 * dmax, tilt)]
    y0 = rng.uniform(0.55, 0.75) * h
    c = rng.uniform(0.45, 0.7) * dmax / h
    surfaces.append(Surface(rng, h, w, pad, below(y0), far + 0.03 * dmax - c * y0, 0.0, c))
    for _ in range(objects):
        kind = rng.integers(0, 3)
        cx, cy = rng.uniform(0.1, 0.95) * w, rng.uniform(0.15, 0.85) * h
        rx, ry = rng.uniform(0.06, 0.16) * w, rng.uniform(0.1, 0.3) * h
        near = rng.uniform(0.35, 0.95) * dmax
        if kind == 0:  # a panel facing the cameras, at a whole number of pixels
            surfaces.append(Surface(rng, h, w, pad, box(cx - rx, cx + rx, cy - ry, cy + ry), float(round(near))))
        elif kind == 1:  # a panel turned sideways: its disparity changes along x
            b = rng.uniform(-1, 1) * min(0.12, 0.25 * dmax / (2 * rx))
            a = np.clip(near, 0.3 * dmax + abs(b) * rx, 0.97 * dmax - abs(b) * rx)
            surfaces.append(Surface(rng, h, w, pad, box(cx - rx, cx + rx, cy - ry, cy + ry), a - b * cx, b))
        else:
            surfaces.append(Surface(rng, h, w, pad, disc(cx, cy, rx, ry), near))
    return surfaces


def pair(rng, h, w, dmax, surfaces, noise, gain=1.0, offset=0.0):
    left, right, disp, seen = render(surfaces, h, w)
    assert disp.min() >= 0 and disp.max() <= dmax, (disp.min(), disp.max(), dmax)
    left, right = camera(rng, left, right, noise, gain, offset)
    return {"left": left, "right": right, "max_disparity": dmax, "_disparity": disp, "_seen": seen}


SCENES = [  # h, w, max_disparity, objects, noise, gain, offset
    (120, 160, 24, 3, 0.02, 1.3, -0.1),
    (200, 260, 32, 4, 0.03, 0.7, 0.1),
    (240, 320, 48, 5, 0.02, 0.8, -0.05),
    (300, 400, 40, 6, 0.03, 1.25, 0.0),
    (384, 512, 64, 6, 0.02, 0.7, 0.0),
    (384, 512, 64, 8, 0.03, 1.3, -0.1),
]


def tests():
    rng = np.random.default_rng(57)
    t = []
    # the sample: a wall, a floor and three objects
    h, w, dmax = 96, 128, 16
    pad = dmax + 8
    s = [
        Surface(rng, h, w, pad, plane(), 2.0),
        Surface(rng, h, w, pad, below(64), 2.0 - 0.25 * 64, 0.0, 0.25),
        Surface(rng, h, w, pad, box(18, 44, 14, 58), 9.0),
        Surface(rng, h, w, pad, disc(76, 40, 15, 20), 13.0),
        Surface(rng, h, w, pad, box(92, 120, 30, 80), 6.0 - 0.1 * 92, 0.1),
    ]
    t.append(pair(rng, h, w, dmax, s, 0.01, 0.75, 0.05))
    # the same view twice: disparity 0 everywhere
    t.append(pair(rng, 32, 48, 4, [Surface(rng, 32, 48, 12, plane(), 0.0)], 0.01))
    # everything at the largest disparity allowed
    t.append(pair(rng, 40, 64, 12, [Surface(rng, 40, 64, 20, plane(), 12.0)], 0.01, 1.1, -0.03))
    # one wall seen at an angle, from disparity 2 on the left to 22 on the right
    t.append(pair(rng, 64, 100, 24, [Surface(rng, 64, 100, 32, plane(), 2.0, 0.2)], 0.015, 0.85, 0.05))
    # a narrow post close to the camera in front of a far wall: wide occluded strips
    s = [Surface(rng, 80, 120, 40, plane(), 3.0), Surface(rng, 80, 120, 40, box(52, 70, 0, 79), 30.0)]
    t.append(pair(rng, 80, 120, 32, s, 0.015, 1.2, -0.05))
    # random scenes, growing
    for h, w, dmax, objects, noise, gain, offset in SCENES:
        t.append(pair(rng, h, w, dmax, scene(rng, h, w, dmax, objects), noise, gain, offset))
    return t
