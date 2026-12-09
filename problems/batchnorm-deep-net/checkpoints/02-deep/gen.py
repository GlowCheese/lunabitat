import numpy as np

# The glyph generator of linear-to-cnn (its 02-cnn/gen.py), repeated: the judge's cache follows
# each checkpoint's own gen.py, so a shared module would go stale unnoticed. Here the canvas and
# the glyphs are smaller, the clutter is lighter, and there are plenty of training pictures:
# the difficulty of this checkpoint is meant to be in training the network, not in the data.

SIZE = 28
N_TRAIN, N_TEST = 4000, 1000


def _ring(r, n=24):
    t = np.linspace(0, 2 * np.pi, n + 1)
    return [(r * np.cos(a), r * np.sin(a), r * np.cos(b), r * np.sin(b)) for a, b in zip(t[:-1], t[1:])]


# Each glyph is a list of strokes (x0, y0, x1, y1) in a box of half-width 1; y points down.
GLYPHS = {
    "plus": [(-1, 0, 1, 0), (0, -1, 0, 1)],
    "cross": [(-0.8, -0.8, 0.8, 0.8), (-0.8, 0.8, 0.8, -0.8)],
    "ring": _ring(0.9),
    "square": [(-0.8, -0.8, 0.8, -0.8), (0.8, -0.8, 0.8, 0.8), (0.8, 0.8, -0.8, 0.8), (-0.8, 0.8, -0.8, -0.8)],
    "triangle": [(0, -0.9, 0.9, 0.75), (0.9, 0.75, -0.9, 0.75), (-0.9, 0.75, 0, -0.9)],
    "bars-h": [(-0.9, -0.45, 0.9, -0.45), (-0.9, 0.45, 0.9, 0.45)],
    "bars-v": [(-0.45, -0.9, -0.45, 0.9), (0.45, -0.9, 0.45, 0.9)],
    "arrow-up": [(0, 0.95, 0, -0.95), (0, -0.95, -0.6, -0.35), (0, -0.95, 0.6, -0.35)],
    "arrow-right": [(-0.95, 0, 0.95, 0), (0.95, 0, 0.35, -0.6), (0.95, 0, 0.35, 0.6)],
    "corner": [(-0.7, -0.9, -0.7, 0.8), (-0.7, 0.8, 0.8, 0.8)],
}
STROKES = list(GLYPHS.values())

RADIUS = (4.0, 6.5)  # half-width of a glyph, pixels
ROTATION = 12.0  # degrees, either way
ASPECT = 0.1  # each axis is stretched by up to this fraction
THICKNESS = (1.2, 2.2)  # stroke width, pixels
BACKGROUND = (0.0, 0.3)
CONTRAST = (0.35, 0.7)  # how much brighter than the background the ink is
SHADE = 0.2  # a linear brightness ramp across the canvas, up to this much end to end
NOISE = 0.08
MARGIN = 9.0  # the glyph's centre stays this far from the canvas edge, so the glyph is never cut
CLUTTER = (2, 4)  # stray strokes per picture
CLUTTER_LENGTH = (3.0, 6.0)  # pixels
CLUTTER_INK = (0.5, 1.0)  # relative to the glyph's ink


def strokes_image(size, segments, thickness):
    """Anti-aliased strokes in [0, 1]: `segments` is (K, 4) in pixel coordinates."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float64)
    s = np.asarray(segments, dtype=np.float64).reshape(-1, 4)
    x0, y0, x1, y1 = (s[:, k][:, None, None] for k in range(4))
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((x - x0) * dx + (y - y0) * dy) / np.maximum(dx * dx + dy * dy, 1e-12), 0, 1)
    d = np.hypot(x - (x0 + t * dx), y - (y0 + t * dy)).min(axis=0)  # distance to the nearest stroke
    return np.clip(thickness / 2 + 0.5 - d, 0, 1)


def glyph(rng, kind, size, cx, cy):
    pts = np.array(STROKES[kind], dtype=np.float64).reshape(-1, 2)
    pts = pts * rng.uniform(*RADIUS) * rng.uniform(1 - ASPECT, 1 + ASPECT, 2)
    a = np.deg2rad(rng.uniform(-ROTATION, ROTATION))
    pts = pts @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + [cx, cy]
    return strokes_image(size, pts.reshape(-1, 4), rng.uniform(*THICKNESS))


def photo(rng, ink):
    """Ink in [0, 1] to a uint8 picture: random background and contrast, a brightness ramp, noise."""
    size = len(ink)
    img = rng.uniform(*BACKGROUND) + rng.uniform(*CONTRAST) * ink
    y, x = np.mgrid[0:size, 0:size] / (size - 1) - 0.5
    gx, gy = rng.uniform(-SHADE, SHADE, 2)
    img = img + gx * x + gy * y + rng.normal(0, NOISE, ink.shape)
    return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)


def clutter(rng, size):
    ink = np.zeros((size, size))
    for _ in range(rng.integers(CLUTTER[0], CLUTTER[1] + 1)):
        x, y = rng.uniform(0, size - 1, 2)
        a = rng.uniform(0, np.pi)
        h = rng.uniform(*CLUTTER_LENGTH) / 2
        stroke = [(x - h * np.cos(a), y - h * np.sin(a), x + h * np.cos(a), y + h * np.sin(a))]
        ink = np.maximum(ink, rng.uniform(*CLUTTER_INK) * strokes_image(size, stroke, rng.uniform(*THICKNESS)))
    return ink


def picture(rng, kind):
    cx, cy = rng.uniform(MARGIN, SIZE - 1 - MARGIN, 2)
    return photo(rng, np.maximum(glyph(rng, kind, SIZE, cx, cy), clutter(rng, SIZE)))


def dataset(rng, n, glyph_of_class):
    """n pictures, the same number of each class, in random order."""
    labels = rng.permutation(np.arange(n) % 10)
    return np.stack([picture(rng, glyph_of_class[c]) for c in labels]), labels.astype(np.int64)


def tests():
    out = []
    for seed in (401, 402, 403):
        rng = np.random.default_rng(seed)
        glyph_of_class = rng.permutation(10)  # class ids are dealt anew in every test
        train_images, train_labels = dataset(rng, N_TRAIN, glyph_of_class)
        test_images, test_labels = dataset(rng, N_TEST, glyph_of_class)
        out.append({
            "train_images": train_images, "train_labels": train_labels,
            "_test_images": test_images, "_test_labels": test_labels, "_glyph_of_class": glyph_of_class,
        })
    return out
