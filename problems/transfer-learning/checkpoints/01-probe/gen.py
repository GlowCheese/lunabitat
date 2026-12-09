import hashlib
import itertools
from pathlib import Path

import numpy as np

# 02-finetune/gen.py repeats this rune generator and the backbone's forward pass: the judge's cache
# follows each checkpoint's own gen.py, so a shared module would go stale unnoticed. Change both.
# ../../pretrain.py imports this file to draw the source pictures the backbone is trained on.

SIZE = 32  # canvas side
WAYS, SHOTS, N_TEST = 20, 5, 1000  # classes per test, training pictures per class, hidden test pictures
N_SOURCE, N_TARGET = 200, 60  # runes the backbone was trained on; runes it has never seen

# The backbone's weights are data. The judge's cache follows this file, not that one: when
# backbone.npz is rebuilt (pretrain.py), put its new hash here and in 02-finetune/gen.py, so that
# every cached test is made again, and measure both checkpoints again.
BACKBONE_FILE = Path(__file__).resolve().parents[2] / "backbone.npz"
BACKBONE_SHA256 = "fab20b1f6e6b9beb"
WIDTHS = (16, 32, 64, 128)  # channels of the four blocks
EPS = 1e-5

# ---------------------------------------------------------------- runes

GRID = [(x, y) for y in (-1, 0, 1) for x in (-1, 0, 1)]  # nine points, row by row; y points down
# The 20 short segments between neighbouring points: 6 lying, 6 standing, 8 diagonal.
SEGMENTS = [(a, b) for a, b in itertools.combinations(range(9), 2)
            if max(abs(GRID[a][0] - GRID[b][0]), abs(GRID[a][1] - GRID[b][1])) == 1]


def _connected(segs):
    nodes = {p for s in segs for p in SEGMENTS[s]}
    seen, todo = set(), [min(nodes)]
    while todo:
        p = todo.pop()
        if p not in seen:
            seen.add(p)
            todo += [q for s in segs if p in SEGMENTS[s] for q in SEGMENTS[s]]
    return seen == nodes


def make_runes(n, seed, min_diff=4):
    """n runes. A rune is a connected set of 4 to 6 segments that spans the grid both ways; any
    two runes differ in at least min_diff segments."""
    rng = np.random.default_rng(seed)
    runes = []
    while len(runes) < n:
        segs = frozenset(int(s) for s in rng.choice(len(SEGMENTS), int(rng.integers(4, 7)), replace=False))
        pts = np.array([GRID[p] for s in segs for p in SEGMENTS[s]])
        if _connected(segs) and np.ptp(pts[:, 0]) == 2 and np.ptp(pts[:, 1]) == 2 and all(len(segs ^ r) >= min_diff for r in runes):
            runes.append(segs)
    order = np.random.default_rng(seed + 1).permutation(n)  # late runes have more segments: mix them
    return [sorted(runes[i]) for i in order]


RUNES = make_runes(N_SOURCE + N_TARGET, 7)
SOURCE, TARGET = RUNES[:N_SOURCE], RUNES[N_SOURCE:]

RADIUS = (5.0, 8.0)  # half-width of a rune, pixels
ROTATION = 15.0  # degrees, either way
ASPECT = 0.15  # each axis is stretched by up to this fraction
WOBBLE = 0.12  # every grid point is moved by a normal offset of this size (grid spacing 1): no two drawings alike
THICKNESS = (1.2, 2.4)  # stroke width, pixels
BACKGROUND = (0.0, 0.3)
CONTRAST = (0.35, 0.7)  # how much brighter than the background the ink is
SHADE = 0.2  # a linear brightness ramp across the canvas, up to this much end to end
NOISE = 0.08
MARGIN = RADIUS[1] + 2  # the rune's centre stays this far from the canvas edge
CLUTTER = (2, 5)  # stray strokes per picture
CLUTTER_LENGTH = (3.0, 8.0)  # pixels
CLUTTER_INK = (0.5, 1.0)  # relative to the rune's ink


def stroke_distance(size, segments):
    """The distance of every pixel to the nearest stroke: `segments` is (K, 4) in pixel coordinates."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float64)
    s = np.asarray(segments, dtype=np.float64).reshape(-1, 4)
    x0, y0, x1, y1 = (s[:, k][:, None, None] for k in range(4))
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((x - x0) * dx + (y - y0) * dy) / np.maximum(dx * dx + dy * dy, 1e-12), 0, 1)
    return np.hypot(x - (x0 + t * dx), y - (y0 + t * dy)).min(axis=0)


def strokes_image(size, segments, thickness):
    """Anti-aliased strokes in [0, 1]."""
    return np.clip(thickness / 2 + 0.5 - stroke_distance(size, segments), 0, 1)


def placed(rng, rune, size):
    """The strokes of one drawing of a rune, (K, 4) in pixel coordinates: wobbled, scaled, turned, moved."""
    grid = np.array(GRID, dtype=np.float64) + rng.normal(0, WOBBLE, (9, 2))
    pts = np.array([grid[p] for s in rune for p in SEGMENTS[s]])
    pts = pts * 0.9 * rng.uniform(*RADIUS) * rng.uniform(1 - ASPECT, 1 + ASPECT, 2)
    a = np.deg2rad(rng.uniform(-ROTATION, ROTATION))
    centre = rng.uniform(MARGIN, size - 1 - MARGIN, 2)
    return (pts @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + centre).reshape(-1, 4)


def clutter(rng, size):
    ink = np.zeros((size, size))
    for _ in range(rng.integers(CLUTTER[0], CLUTTER[1] + 1)):
        x, y = rng.uniform(0, size - 1, 2)
        a = rng.uniform(0, np.pi)
        h = rng.uniform(*CLUTTER_LENGTH) / 2
        stroke = [(x - h * np.cos(a), y - h * np.sin(a), x + h * np.cos(a), y + h * np.sin(a))]
        ink = np.maximum(ink, rng.uniform(*CLUTTER_INK) * strokes_image(size, stroke, rng.uniform(*THICKNESS)))
    return ink


def photo(rng, ink):
    """Ink in [0, 1] to a uint8 picture: random background and contrast, a brightness ramp, noise."""
    size = len(ink)
    img = rng.uniform(*BACKGROUND) + rng.uniform(*CONTRAST) * ink
    y, x = np.mgrid[0:size, 0:size] / (size - 1) - 0.5
    gx, gy = rng.uniform(-SHADE, SHADE, 2)
    img = img + gx * x + gy * y + rng.normal(0, NOISE, ink.shape)
    return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)


def picture(rng, rune):
    """Chalk: solid bright strokes."""
    ink = strokes_image(SIZE, placed(rng, rune, SIZE), rng.uniform(*THICKNESS))
    return photo(rng, np.maximum(ink, clutter(rng, SIZE)))


def dataset(rng, n, runes):
    """n pictures, the same number of each rune, in random order; the label is the rune's place in `runes`."""
    labels = rng.permutation(np.arange(n) % len(runes))
    return np.stack([picture(rng, runes[c]) for c in labels]), labels.astype(np.int64)


# ---------------------------------------------------------------- the backbone

def load_backbone():
    data = BACKBONE_FILE.read_bytes()
    found = hashlib.sha256(data).hexdigest()[:16]
    if found != BACKBONE_SHA256:
        raise RuntimeError(f"backbone.npz has hash {found}, gen.py expects {BACKBONE_SHA256}: put the new hash in both gen.py files")
    with np.load(BACKBONE_FILE) as f:
        return f["backbone"].astype(np.float32)


def unpack(flat):
    """The flat array as [(K, gamma, beta, mean, var) per block]."""
    blocks, at, c_in = [], 0, 1
    for c in WIDTHS:
        k = flat[at:at + c * c_in * 9].reshape(c, c_in, 3, 3)
        at += k.size
        blocks.append((k, *(flat[at + i * c:at + (i + 1) * c] for i in range(4))))
        at += 4 * c
        c_in = c
    return blocks


def features(images, flat, chunk=250):
    """The backbone on uint8 pictures (N, 32, 32), as the statement defines it: (N, 128), float64."""
    blocks = unpack(np.asarray(flat, dtype=np.float64))
    out = []
    for s in range(0, len(images), chunk):
        x = (images[s:s + chunk] / 51.0 - 1.0)[..., None]  # (N, H, W, channels)
        for l, (k, gamma, beta, mean, var) in enumerate(blocks):
            n, h, w, c_in = x.shape
            xp = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))
            cols = np.concatenate([xp[:, u:u + h, v:v + w] for u in range(3) for v in range(3)], axis=3)  # im2col
            z = (cols.reshape(-1, 9 * c_in) @ k.transpose(2, 3, 1, 0).reshape(9 * c_in, -1)).reshape(n, h, w, -1)
            x = np.maximum(gamma * (z - mean) / np.sqrt(var + EPS) + beta, 0)
            if l < len(blocks) - 1:
                x = x.reshape(n, h // 2, 2, w // 2, 2, -1).max(axis=(2, 4))
        out.append(x.max(axis=(1, 2)))
    return np.concatenate(out)


def make_test(seed, backbone):
    rng = np.random.default_rng(seed)
    picked = rng.choice(N_TARGET, WAYS, replace=False)  # 20 runes the backbone has never seen; ids dealt anew
    runes = [TARGET[i] for i in picked]
    train_images, train_labels = dataset(rng, WAYS * SHOTS, runes)
    test_images, test_labels = dataset(rng, N_TEST, runes)
    return {
        "backbone": backbone, "train_images": train_images, "train_labels": train_labels,
        "_test_images": test_images, "_test_labels": test_labels,
        # the judge's network is run here, once: check.py and visual.py only read its features
        "_test_features": features(test_images, backbone).astype(np.float32),
        "_train_features": features(train_images, backbone).astype(np.float32),
    }


def tests():
    backbone = load_backbone()
    return [make_test(seed, backbone) for seed in (101, 102, 103)]
