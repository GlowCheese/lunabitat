import numpy as np

import demo


def tests():
    rng = np.random.default_rng(49)

    def holes(h, w, points):
        m = np.ones((h, w), bool)
        for y, x in points:
            m[y, x] = False
        return m

    def one_hole(h, w, y, x):
        return holes(h, w, [(y, x)])

    def noise(h, w, p):
        """Foreground with probability p, and at least one background pixel."""
        m = rng.uniform(0, 1, (h, w)) < p
        m[rng.integers(h), rng.integers(w)] = False
        return m

    t = [
        {"mask": np.array([[1, 1, 1, 0], [1, 1, 1, 1], [0, 1, 1, 1]], bool)},
        {"mask": np.zeros((1, 1), bool)},
        {"mask": np.zeros((4, 6), bool)},
        {"mask": np.array([[1, 1, 0, 1, 1, 1, 1, 0, 1]], bool)},  # one row
        {"mask": np.array([[1, 1, 1, 1, 1, 1, 0]], bool).T},  # one column
        {"mask": one_hole(40, 3, 0, 1)},  # rows without background, answers above W * W
        {"mask": one_hole(3, 40, 1, 39)},  # columns without background, answers above H * H
        {"mask": one_hole(9, 9, 4, 4)},
        {"mask": one_hole(12, 12, 11, 0)},  # background in one corner: answers above max(H, W) squared
        {"mask": holes(14, 13, [(0, 0), (1, 6), (6, 12)])},  # (13, 1) is nearest to (1, 6), none of its neighbours is
        {"mask": np.indices((6, 7)).sum(0) % 2 == 0},
    ]
    for (h, w), p in [((12, 17), 0.8), ((20, 30), 0.95), ((64, 64), 0.99), ((150, 90), 0.995), ((200, 300), 0.9)]:
        t.append({"mask": noise(h, w, p)})

    # a few far-apart background pixels: wide Voronoi cells, long reaches along both axes
    m = np.ones((400, 500), bool)
    m[rng.integers(0, 400, 12), rng.integers(0, 500, 12)] = False
    t.append({"mask": m})

    # background only near one corner of a large image: almost every row has none, and answers
    # reach 2.5 · 10⁶, above any small "infinity" chosen for an empty row
    m = np.ones((1024, 1280), bool)
    m[rng.integers(0, 40, 5), rng.integers(0, 40, 5)] = False
    t.append({"mask": m})

    # a large foreground disk in a speckled background: very many background pixels, deep inside
    n = 1024
    yy, xx = np.mgrid[0:n, 0:n]
    disk = (yy - 0.5 * n) ** 2 + (xx - 0.45 * n) ** 2 < (0.42 * n) ** 2
    t.append({"mask": disk | (rng.uniform(0, 1, (n, n)) < 0.7)})

    # the largest: background only in a speckled band along the top and left edges, so every row
    # and every column holds background, yet most pixels are far from it along both axes
    n, band = 2048, 24
    m = np.ones((n, n), bool)
    m[:band, :] = rng.uniform(0, 1, (band, n)) < 0.6
    m[:, :band] = rng.uniform(0, 1, (n, band)) < 0.6
    t.append({"mask": m})

    # illustrative sample (F-007)
    t.append({"mask": demo.mask()})
    return t
