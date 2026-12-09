import numpy as np

# 02-skips/gen.py repeats this scene generator and adds two classes: the judge's cache follows
# each checkpoint's own gen.py, so a shared module would go stale unnoticed. Change the scenes in both files.

SIZE = 64
N_TRAIN, N_TEST = 800, 200
CLASSES = ["background", "disc", "square", "star"]

BLOBS = (2, 4)  # discs, squares and stars per scene
BLOB_RADIUS = (7.0, 12.0)
ASPECT = 0.2  # a disc or a square is stretched by up to this fraction along one axis
STAR_POINTS = (5, 8)
STAR_DEPTH = (0.28, 0.42)  # how deep the notches between the points go, as a fraction of the radius
MAX_OVERLAP = 0.05  # of a new blob's area may cover earlier blobs: shapes touch, and overlap a little
EDGE = 0.9  # a blob's centre is at least this many radii inside the canvas
BACKGROUND = (0.3, 0.7)
TEXTURE = 0.06  # low-frequency blotches of the background
SHADE = 0.15  # a linear brightness ramp across the canvas, up to this much end to end
CONTRAST = (0.2, 0.4)  # a shape is this much brighter or darker than everything it covers or touches
INK = (0.03, 0.97)
NOISE = 0.03

_Y, _X = np.mgrid[0:SIZE, 0:SIZE].astype(np.float64)


def _local(cx, cy, angle):
    """Pixel coordinates in a frame centred on (cx, cy) and turned by `angle`."""
    c, s = np.cos(angle), np.sin(angle)
    dx, dy = _X - cx, _Y - cy
    return c * dx + s * dy, -s * dx + c * dy


# Each shape is a signed distance per pixel centre (approximate away from the outline):
# negative inside, zero on the outline.

def sdf_disc(rng, cx, cy, r):
    u, v = _local(cx, cy, rng.uniform(0, np.pi))
    return (np.hypot(u / (r * (1 + rng.uniform(0, ASPECT))), v / r) - 1) * r


def sdf_square(rng, cx, cy, r):
    u, v = _local(cx, cy, rng.uniform(0, np.pi))
    r = r * 0.9
    qx, qy = np.abs(u) - r * (1 + rng.uniform(0, ASPECT)), np.abs(v) - r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def sdf_star(rng, cx, cy, r):
    u, v = _local(cx, cy, rng.uniform(0, 2 * np.pi))
    points, depth = rng.integers(STAR_POINTS[0], STAR_POINTS[1] + 1), rng.uniform(*STAR_DEPTH)
    return np.hypot(u, v) - 1.1 * r * (1 - depth * (0.5 + 0.5 * np.cos(points * np.arctan2(v, u))))


BLOB_SDF = [sdf_disc, sdf_square, sdf_star]  # classes 1, 2, 3


def background(rng):
    coarse = rng.normal(0, 1, (SIZE // 8 + 3, SIZE // 8 + 3))  # blotches: coarse noise, enlarged smoothly
    gy, gx = _Y / 8 + rng.uniform(0, 1), _X / 8 + rng.uniform(0, 1)
    iy, ix = gy.astype(int), gx.astype(int)
    fy, fx = gy - iy, gx - ix
    blotches = (coarse[iy, ix] * (1 - fy) * (1 - fx) + coarse[iy, ix + 1] * (1 - fy) * fx
                + coarse[iy + 1, ix] * fy * (1 - fx) + coarse[iy + 1, ix + 1] * fy * fx)
    sx, sy = rng.uniform(-SHADE, SHADE, 2)
    return rng.uniform(*BACKGROUND) + TEXTURE * blotches + sx * (_X / (SIZE - 1) - 0.5) + sy * (_Y / (SIZE - 1) - 0.5)


def scene(rng):
    """One scene and its mask. Every pixel belongs wholly to one thing: a pixel is inside a shape
    when its centre is, and it then takes the shape's ink and its class (no blended edge pixels)."""
    img = background(rng)
    mask = np.zeros((SIZE, SIZE), np.uint8)

    def paint(sdf, cls):
        """Draw a shape, unless no ink would set it off: it has to differ by CONTRAST from every
        pixel it covers or touches, so that every boundary can be seen in the picture."""
        under = img[sdf <= 1.5]
        lo, hi = under.min(), under.max()
        inks = [v for v in (hi + rng.uniform(*CONTRAST), lo - rng.uniform(*CONTRAST)) if INK[0] <= v <= INK[1]]
        if not inks:
            return False
        inside = sdf <= 0
        img[inside] = inks[rng.integers(len(inks))]
        mask[inside] = cls
        return True

    def some(count, draw):
        want, done = rng.integers(count[0], count[1] + 1), 0
        for _ in range(10 * want):
            if done == want:
                break
            done += draw()

    def blob():
        kind = rng.integers(0, 3)
        r = rng.uniform(*BLOB_RADIUS)
        cx, cy = rng.uniform(0, SIZE - 1, 2)
        if min(cx, cy, SIZE - 1 - cx, SIZE - 1 - cy) < EDGE * r:
            return False
        sdf = BLOB_SDF[kind](rng, cx, cy, r)
        inside = sdf <= 0
        if (inside & (mask > 0)).sum() > MAX_OVERLAP * inside.sum():
            return False
        return paint(sdf, kind + 1)

    some(BLOBS, blob)
    img = img + rng.normal(0, NOISE, img.shape)
    return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8), mask


def dataset(rng, n):
    pairs = [scene(rng) for _ in range(n)]
    return np.stack([p[0] for p in pairs]), np.stack([p[1] for p in pairs])


def tests():
    out = []
    for seed in (411, 412, 413):
        rng = np.random.default_rng(seed)
        train_images, train_masks = dataset(rng, N_TRAIN)
        test_images, test_masks = dataset(rng, N_TEST)
        out.append({"train_images": train_images, "train_masks": train_masks, "test_images": test_images, "_test_masks": test_masks})
    return out
