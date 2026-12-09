import numpy as np

# The scene generator of 01-one-box/gen.py, repeated (the judge's cache follows each checkpoint's
# own gen.py, so a shared module would go stale unnoticed). New here: a picture holds from no
# glyph to six, and every box carries the index of its picture.

N_TRAIN, N_TEST = 1000, 400
EMPTY = 0.06  # share of the pictures without a glyph
MOST = 6  # glyphs in a picture, at most
SIZE = 96
CLASSES = 5


def _ring(r, n=24):
    t = np.linspace(0, 2 * np.pi, n + 1)
    return [(r * np.cos(a), r * np.sin(a), r * np.cos(b), r * np.sin(b)) for a, b in zip(t[:-1], t[1:])]


# Each glyph is a list of strokes (x0, y0, x1, y1) in a box of half-width 1; y points down.
# The class id of a glyph is its place in this list.
GLYPHS = {
    "plus": [(-1, 0, 1, 0), (0, -1, 0, 1)],
    "cross": [(-0.8, -0.8, 0.8, 0.8), (-0.8, 0.8, 0.8, -0.8)],
    "ring": _ring(0.9),
    "square": [(-0.8, -0.8, 0.8, -0.8), (0.8, -0.8, 0.8, 0.8), (0.8, 0.8, -0.8, 0.8), (-0.8, 0.8, -0.8, -0.8)],
    "triangle": [(0, -0.9, 0.9, 0.75), (0.9, 0.75, -0.9, 0.75), (-0.9, 0.75, 0, -0.9)],
}
STROKES = list(GLYPHS.values())

RADIUS = (7.0, 16.0)  # half-width of a glyph's unit box, pixels
ASPECT = 0.25  # each axis is stretched by up to this fraction
ROTATION = 12.0  # degrees, either way
THICKNESS = (1.4, 2.6)  # stroke width, pixels
INK = (0.6, 1.0)  # a glyph's ink, relative to the picture's contrast
BACKGROUND = (0.0, 0.3)
CONTRAST = (0.4, 0.7)  # how much brighter than the background full ink is
SHADE = 0.2  # a linear brightness ramp across the picture, up to this much end to end
NOISE = 0.06
CLUTTER = (4, 9)  # stray strokes per picture
CLUTTER_LENGTH = (3.0, 9.0)
CLUTTER_INK = (0.5, 1.0)
EDGE = 1.0  # every box stays this far inside the picture
GAP = 1.0  # two boxes are at least this far apart
TRIES = 40  # places tried for a glyph before it is left out


def strokes_image(segments, thickness):
    """Anti-aliased strokes in [0, 1]: `segments` is (K, 4) rows x0, y0, x1, y1, with pixel centres
    at whole numbers. Only the pixels around the strokes are worked out."""
    s = np.asarray(segments, dtype=np.float64).reshape(-1, 4)
    reach = thickness / 2 + 1.5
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
    d = np.hypot(x - (x0 + t * dx), y - (y0 + t * dy)).min(axis=0)  # distance to the nearest stroke
    out[r0:r1, c0:c1] = np.clip(thickness / 2 + 0.5 - d, 0, 1)
    return out


def shape(rng, kind):
    """One glyph around the origin: the ends of its strokes, its stroke width, and how far its ink
    reaches (to where it has faded to a half) towards the top-left and towards the bottom-right."""
    pts = np.array(STROKES[kind], dtype=np.float64).reshape(-1, 2)
    pts = pts * rng.uniform(*RADIUS) * rng.uniform(1 - ASPECT, 1 + ASPECT, 2)
    a = np.deg2rad(rng.uniform(-ROTATION, ROTATION))
    pts = pts @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    thickness = rng.uniform(*THICKNESS)
    return pts, thickness, pts.min(axis=0) - thickness / 2, pts.max(axis=0) + thickness / 2


def scene(rng, count):
    """One picture with `count` glyphs (fewer when one finds no free place) among stray strokes.
    Returns the uint8 picture, the boxes (n, 4) as x1, y1, x2, y2 and the classes (n,).

    Box coordinates put the picture's top-left corner at (0, 0) and its bottom-right corner at
    (SIZE, SIZE): pixel [r, c] is the square from (c, r) to (c + 1, r + 1), its centre at
    (c + 0.5, r + 0.5)."""
    ink = np.zeros((SIZE, SIZE))
    boxes, classes = [], []
    for _ in range(count):
        kind = int(rng.integers(CLASSES))
        pts, thickness, lo, hi = shape(rng, kind)
        for _ in range(TRIES):
            c = rng.uniform(EDGE - lo, SIZE - EDGE - hi)  # the glyph's origin: anywhere its box fits
            box = np.concatenate([c + lo, c + hi])
            if all(box[0] >= b[2] + GAP or b[0] >= box[2] + GAP or box[1] >= b[3] + GAP or b[1] >= box[3] + GAP for b in boxes):
                break
        else:
            continue
        ink = np.maximum(ink, rng.uniform(*INK) * strokes_image((pts + c - 0.5).reshape(-1, 4), thickness))
        boxes.append(box)
        classes.append(kind)
    for _ in range(rng.integers(CLUTTER[0], CLUTTER[1] + 1)):
        x, y = rng.uniform(0, SIZE - 1, 2)
        a = rng.uniform(0, np.pi)
        h = rng.uniform(*CLUTTER_LENGTH) / 2
        stroke = [(x - h * np.cos(a), y - h * np.sin(a), x + h * np.cos(a), y + h * np.sin(a))]
        ink = np.maximum(ink, rng.uniform(*CLUTTER_INK) * strokes_image(stroke, rng.uniform(*THICKNESS)))
    img = rng.uniform(*BACKGROUND) + rng.uniform(*CONTRAST) * ink
    yy, xx = np.mgrid[0:SIZE, 0:SIZE] / (SIZE - 1) - 0.5
    gx, gy = rng.uniform(-SHADE, SHADE, 2)
    img = img + gx * xx + gy * yy + rng.normal(0, NOISE, ink.shape)
    return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8), np.array(boxes).reshape(-1, 4), np.array(classes, dtype=np.int64)


def dataset(rng, n):
    """n pictures: the pictures, then the boxes (G, 4), classes (G,) and picture indices (G,) of
    all their glyphs, picture by picture."""
    images, boxes, classes, image = [], [], [], []
    for i in range(n):
        img, b, c = scene(rng, 0 if rng.random() < EMPTY else int(rng.integers(1, MOST + 1)))
        images.append(img)
        boxes.append(b)
        classes.append(c)
        image.append(np.full(len(b), i, dtype=np.int64))
    return np.stack(images), np.concatenate(boxes).astype(np.float32), np.concatenate(classes), np.concatenate(image)


def tests():
    out = []
    for seed in (801, 802):
        rng = np.random.default_rng(seed)
        train_images, train_boxes, train_classes, train_image = dataset(rng, N_TRAIN)
        test_images, test_boxes, test_classes, test_image = dataset(rng, N_TEST)
        out.append({
            "train_images": train_images, "train_boxes": train_boxes, "train_classes": train_classes, "train_image": train_image,
            "test_images": test_images, "_test_boxes": test_boxes, "_test_classes": test_classes, "_test_image": test_image,
        })
    return out
