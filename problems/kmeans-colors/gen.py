"""Tests of kmeans-colors.

The answer must not depend on how a solution rounds its distances (the direct formula, the
expanded one, with or without a square root). `margins()` checks that on every test; run it
after any change here:

    PYTHONPATH=judge uv run python problems/kmeans-colors/gen.py
"""

import numpy as np

import demo


def scene(rng, h, w, shapes, noise):
    """A photo-like picture: a smooth colour gradient, flat discs and rectangles, sensor noise."""
    y, x = np.mgrid[0:h, 0:w]
    a, b = rng.uniform(0, 255, (2, 3))
    t = (x / max(w - 1, 1) + y / max(h - 1, 1)) / 2
    img = a + (b - a) * t[..., None]
    for _ in range(shapes):
        cy, cx, r = rng.uniform(0, h), rng.uniform(0, w), rng.uniform(0.05, 0.3) * min(h, w)
        if rng.random() < 0.5:
            inside = (x - cx) ** 2 + (y - cy) ** 2 < r * r
        else:
            inside = (np.abs(x - cx) < r) & (np.abs(y - cy) < r * rng.uniform(0.3, 1))
        img[inside] = rng.uniform(0, 255, 3)
    img += rng.normal(0, noise, img.shape)
    return np.clip(img + 0.5, 0, 255).astype(np.uint8)


def noise(rng, h, w):
    return rng.integers(0, 256, (h, w, 3), dtype=np.uint8)


def pixels(rng, image, k):
    """k initial centres taken from the image, the usual way to start."""
    flat = image.reshape(-1, 3)
    return flat[rng.choice(len(flat), k, replace=False)].astype(np.float64)


def case(image, centers, iters):
    return {"image": np.asarray(image, np.uint8), "centers": np.asarray(centers, np.float64), "iters": iters}


def tests():
    rng = np.random.default_rng(67)
    ramp = np.array([1, 2, 0])  # the colours of the tie tests lie on one line of RGB space
    t = [
        # the statement's example: a pixel changes cluster in the second iteration
        case([[[0, 0, 0], [20, 40, 0], [60, 120, 0], [100, 200, 0]]], [[0, 0, 0], [20, 40, 0]], 2),
        case([[[7, 8, 9]]], [[200, 0, 0]], 1),
        # ties in the first iteration: (5, 5, 0) and (5, 5, 77) are equidistant from both centres
        case([[[0, 0, 0], [5, 5, 0], [5, 5, 77], [10, 10, 0]]], [[0, 0, 0], [10, 10, 0]], 1),
        # a tie in each iteration: 6 between centres 1 and 11, then 7 between the means 3 and 11
        case((np.array([[0, 2, 4, 6], [7, 9, 13, 15]])[..., None] * ramp), np.array([[1], [11]]) * ramp, 2),
        # two identical centres: the second one never gets a pixel
        case([[[10, 10, 10], [30, 20, 10]], [[200, 220, 240], [180, 200, 250]]], [[20, 20, 20], [20, 20, 20], [190, 210, 240]], 3),
        # a centre far from every pixel stays empty to the end
        case([[[0, 0, 0], [40, 0, 0], [0, 40, 0]], [[200, 200, 0], [220, 200, 0], [210, 230, 0]]], [[10, 10, 0], [200, 200, 0], [255, 255, 255]], 3),
        # a centre that is empty in the first iteration and gets a pixel in the second
        case([[[0, 0, 0], [0, 0, 0], [20, 20, 0], [20, 20, 0], [70, 70, 0]]], [[60, 60, 0], [90, 90, 0]], 2),
        # a centre that owns pixels, loses them all in the second iteration, keeps the mean it had
        # (50, 50, 0), not its initial position, and wins (50, 30, 0) back with it in the third
        case([[[20, 40, 0], [80, 30, 0], [80, 20, 0], [20, 70, 0], [50, 30, 0]]], [[0, 60, 0], [30, 70, 0], [20, 0, 0]], 3),
        # more centres than pixels
        case([[[255, 0, 0], [0, 0, 255]]], [[0, 0, 0], [255, 255, 255], [250, 10, 10], [128, 128, 128], [0, 0, 250]], 2),
        # converged long before the last iteration
        case(np.repeat(np.array([[[12, 200, 90]], [[240, 30, 30]]]), 5, 1), [[0, 255, 0], [255, 0, 0]], 10),
    ]
    img = noise(rng, 10, 12)
    t.append(case(img, pixels(rng, img, 3), 4))
    img = scene(rng, 60, 80, 6, 4.0)
    t.append(case(img, pixels(rng, img, 5), 6))
    # centres thrown blindly into the colour cube: 10 of the 24 start empty, and two of those win
    # pixels later, in iterations 2 and 7 (a seed of its own, picked for that)
    blind = np.random.default_rng(1004)
    img = scene(blind, 80, 100, 8, 6.0)
    t.append(case(img, blind.integers(0, 256, (24, 3)), 8))
    # the first test a numpy call per pixel cannot finish in time
    img = noise(rng, 300, 400)
    t.append(case(img, pixels(rng, img, 2), 10))
    # a full 256-colour palette, H·W·K at its largest: the (N, K, 3) array of differences takes
    # 526 MB and its squares as much again, over the memory limit; the (N, K) matrix takes 175 MB,
    # so the limit falls between five and six of them alive at once. Plain Python over pixels and
    # centres is caught here.
    img = scene(rng, 249, 360, 12, 10.0)
    t.append(case(img, pixels(rng, img, 256), 3))
    # the largest image, assigned ten times: a numpy call per pixel is hopeless here; plain Python
    # over pixels and centres is caught by the 256-centre test above
    img = scene(rng, 1024, 1024, 10, 12.0)
    t.append(case(img, pixels(rng, img, 4), 10))
    img = noise(rng, 1024, 1024)
    t.append(case(img, pixels(rng, img, 16), 3))
    # illustrative sample (F-007): six colours picked on the scene
    img = demo.rgb_u8()
    spots = [(10, 20), (24, 131), (40, 53), (70, 40), (100, 100), (85, 104)]  # sky, sun, roof, wall, grass, fence
    t.append(case(img, [img[y, x] for y, x in spots], 10))
    return t


def margins(image, centers, iters, near=1e-6):
    """How close the test comes to a tie that rounding could decide. Returns (exact, gap): the
    number of times a pixel has an exact tie for its nearest centre, and the smallest gap between
    the nearest and the second nearest squared distance over all the others. An exact tie is only
    allowed between whole-number centres, where float64 distances are exact however they are computed."""
    x = image.reshape(-1, 3).astype(np.float64)
    c = centers.copy()
    exact, gap = 0, np.inf
    for _ in range(iters):
        d = np.stack([((x - cj) ** 2).sum(1) for cj in c], 1)
        labels = d.argmin(1)
        if len(c) > 1:
            two = np.partition(d, 1, axis=1)[:, :2]
            g = two[:, 1] - two[:, 0]
            tied = g < near
            involved = (d[tied] - two[tied, :1] < near).any(0)  # every centre within `near` of a tied pixel's nearest
            assert (g[tied] == 0).all() and (c[involved] == np.round(c[involved])).all(), "a tie that rounding decides"
            exact += int(tied.sum())
            gap = min(gap, g[~tied].min(initial=np.inf))
        for j in np.unique(labels):
            c[j] = x[labels == j].sum(0) / (labels == j).sum()
    return exact, gap


if __name__ == "__main__":
    for i, t in enumerate(tests()):
        h, w, _ = t["image"].shape
        exact, gap = margins(**t)
        print(f"test {i:2d}: {h}x{w}, K = {len(t['centers'])}, iters = {t['iters']}: {exact} exact ties, smallest other gap {gap:.3g}")
