import numpy as np

# One card on a desk, among clutter, and the sub-pixel positions of its four corners.
# 02-heatmaps/gen.py repeats this file with other seeds (the judge's cache follows each
# checkpoint's own gen.py, so a shared module would go stale unnoticed).

SIZE = 96
N_TRAIN, N_TEST = 1000, 500
SUPER = 4  # the card's edges are anti-aliased by sampling every pixel SUPER x SUPER times

CARD_W, CARD_H = (18.0, 34.0), (14.0, 28.0)  # side lengths before distortion, pixels
DISTORT = 0.12  # every corner moves by up to this fraction of the sides (perspective, roughly)
ROTATION = 25.0  # degrees, either way
MARGIN = 3.0  # every corner stays this far inside the picture
BACKGROUND = (0.15, 0.45)
TEXTURE = 0.08  # smooth variation of the desk, either way
CARD = (0.3, 0.5)  # how much brighter than the desk the card is
SHADE = 0.15  # a linear brightness ramp across the picture, up to this much end to end
LINES = (2, 4)  # dark lines of "text" on the card
STROKES = (6, 12)  # stray strokes per picture, over everything
STROKE_LENGTH = (6.0, 20.0)
STROKE_WIDTH = (1.0, 2.0)
CLEAR = 3.0  # no stroke comes this close to a corner
DISCS = (2, 6)  # discs on the desk, under the card
DISC_RADIUS = (2.0, 5.0)
DISC = (0.08, 0.2)  # how much brighter or darker than the desk a disc is
BLUR = (0.5, 0.9)  # sigma of the lens blur, pixels
NOISE = 0.03

Y, X = np.mgrid[0:SIZE, 0:SIZE].astype(np.float64)  # x is the column, y the row
CENTRE = (SIZE - 1) / 2


def corners(rng):
    """The four corners (x, y) of one card: top-left, top-right, bottom-right, bottom-left."""
    w, h = rng.uniform(*CARD_W), rng.uniform(*CARD_H)
    pts = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
    pts += rng.uniform(-DISTORT, DISTORT, (4, 2)) * [w, h]
    a = np.deg2rad(rng.uniform(-ROTATION, ROTATION))
    pts = pts @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    return pts + rng.uniform(MARGIN - lo, SIZE - 1 - MARGIN - hi)  # anywhere it fits


def coverage(pts):
    """The share of every pixel that lies inside the convex quadrilateral `pts`."""
    x0, y0 = np.floor(pts.min(axis=0)).astype(int) - 1  # only the pixels around the card are sampled
    x1, y1 = np.ceil(pts.max(axis=0)).astype(int) + 2
    x = ((np.arange((x1 - x0) * SUPER) + 0.5) / SUPER - 0.5 + x0)[None, :]  # pixel centres are at integers
    y = ((np.arange((y1 - y0) * SUPER) + 0.5) / SUPER - 0.5 + y0)[:, None]
    inside = True
    for (ax, ay), (bx, by) in zip(pts, np.roll(pts, -1, axis=0)):
        inside = inside & ((bx - ax) * (y - ay) - (by - ay) * (x - ax) >= 0)
    out = np.zeros((SIZE, SIZE))
    out[y0:y1, x0:x1] = inside.reshape(y1 - y0, SUPER, x1 - x0, SUPER).mean(axis=(1, 3))
    return out


def strokes(segments, width):
    """Anti-aliased strokes in [0, 1]: `segments` is (K, 4) rows x0, y0, x1, y1."""
    s = np.asarray(segments, dtype=np.float64).reshape(-1, 4)
    reach = width / 2 + 1.5  # only the pixels around the strokes are worked out
    c0 = max(int(np.floor(s[:, [0, 2]].min() - reach)), 0)
    c1 = min(int(np.ceil(s[:, [0, 2]].max() + reach)) + 1, SIZE)
    r0 = max(int(np.floor(s[:, [1, 3]].min() - reach)), 0)
    r1 = min(int(np.ceil(s[:, [1, 3]].max() + reach)) + 1, SIZE)
    out = np.zeros((SIZE, SIZE))
    if c0 >= c1 or r0 >= r1:
        return out
    x, y = np.arange(c0, c1, dtype=np.float64)[None, None, :], np.arange(r0, r1, dtype=np.float64)[None, :, None]
    x0, y0, x1, y1 = (s[:, k][:, None, None] for k in range(4))
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((x - x0) * dx + (y - y0) * dy) / np.maximum(dx * dx + dy * dy, 1e-12), 0, 1)
    d = np.hypot(x - (x0 + t * dx), y - (y0 + t * dy)).min(axis=0)
    out[r0:r1, c0:c1] = np.clip(width / 2 + 0.5 - d, 0, 1)
    return out


def distance(points, seg):
    """From each point (x, y) to the segment x0, y0, x1, y1."""
    a, d = seg[:2], seg[2:] - seg[:2]
    t = np.clip(((points - a) @ d) / max(d @ d, 1e-12), 0, 1)
    return np.hypot(*(points - (a + t[:, None] * d)).T)


def desk(rng):
    """Smooth texture in [-1, 1]."""
    f = np.fft.fftfreq(SIZE)
    t = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(0, 1, (SIZE, SIZE))) / (1 + 20 * np.hypot(f[:, None], f[None, :])) ** 2))
    return 2 * (t - t.min()) / (t.max() - t.min()) - 1


def blur(img, sigma):
    k = np.exp(-0.5 * (np.arange(-3, 4) / sigma) ** 2)
    k /= k.sum()
    p = np.pad(img, 3, mode="reflect")
    p = sum(w * p[:, i:i + SIZE] for i, w in enumerate(k))
    return sum(w * p[i:i + SIZE] for i, w in enumerate(k))


def picture(rng):
    pts = corners(rng)
    background = rng.uniform(*BACKGROUND)
    img = background + TEXTURE * desk(rng)
    for _ in range(rng.integers(DISCS[0], DISCS[1] + 1)):
        cx, cy = rng.uniform(0, SIZE - 1, 2)
        d = np.hypot(X - cx, Y - cy)
        img += rng.choice([-1, 1]) * rng.uniform(*DISC) * np.clip(rng.uniform(*DISC_RADIUS) + 0.5 - d, 0, 1)

    # the card, with a few lines of "text" parallel to its top edge
    card = background + rng.uniform(*CARD)
    tl, tr, br, bl = pts
    n = rng.integers(LINES[0], LINES[1] + 1)
    v = (np.arange(n) + 1.0) / (n + 1.5)
    u0, u1 = 0.15, rng.uniform(0.45, 0.85, n)
    left, right = tl + v[:, None] * (bl - tl), tr + v[:, None] * (br - tr)
    text = np.concatenate([left + u0 * (right - left), left + u1[:, None] * (right - left)], axis=1)
    ink = card - rng.uniform(0.15, 0.3) * strokes(text, 1.2)
    cover = coverage(pts)
    img = img * (1 - cover) + ink * cover

    todo = rng.integers(STROKES[0], STROKES[1] + 1)
    while todo:
        cx, cy = rng.uniform(0, SIZE - 1, 2)
        a, half, width = rng.uniform(0, np.pi), rng.uniform(*STROKE_LENGTH) / 2, rng.uniform(*STROKE_WIDTH)
        seg = np.array([cx - half * np.cos(a), cy - half * np.sin(a), cx + half * np.cos(a), cy + half * np.sin(a)])
        if distance(pts, seg).min() < CLEAR + width / 2:
            continue  # it would hide a corner: draw another
        todo -= 1
        s = strokes(seg, width)
        img = img * (1 - s) + rng.choice([rng.uniform(0.0, 0.15), rng.uniform(0.7, 1.0)]) * s

    gx, gy = rng.uniform(-SHADE, SHADE, 2)
    img = blur(img + (gx * (X - CENTRE) + gy * (Y - CENTRE)) / (SIZE - 1), rng.uniform(*BLUR)) + rng.normal(0, NOISE, img.shape)
    return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8), pts


def dataset(rng, n):
    images, points = zip(*(picture(rng) for _ in range(n)))
    return np.stack(images), np.stack(points)


def tests():
    out = []
    for seed in (301, 302, 303):
        rng = np.random.default_rng(seed)
        train_images, train_points = dataset(rng, N_TRAIN)
        test_images, test_points = dataset(rng, N_TEST)
        out.append({
            "train_images": train_images, "train_points": train_points.astype(np.float32),
            "test_images": test_images, "_test_points": test_points,
        })
    return out
