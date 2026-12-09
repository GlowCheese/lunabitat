import numpy as np

import demo


def _case(rng, n, c, h, w, eps=1e-5, ints=False, spread=1.0, offset=0.0):
    shape = (n, c, h, w)
    if ints:
        draw = lambda s: rng.integers(-3, 4, s).astype(float)
        return {"x": draw(shape), "gamma": rng.integers(1, 4, c).astype(float), "beta": draw(c), "eps": eps, "dy": draw(shape)}
    # channels of different scales and offsets, as the feature maps of a real layer are
    scale = spread * rng.uniform(0.3, 3.0, (1, c, 1, 1))
    shift = offset + rng.normal(0, 1, (1, c, 1, 1))
    return {"x": shift + scale * rng.normal(0, 1, shape), "gamma": rng.normal(1, 0.5, c), "beta": rng.normal(0, 1, c),
            "eps": eps, "dy": rng.normal(0, 1, shape)}


def _scene():
    """Four exposures of one small colour picture as a batch of three channels. The loss looks at
    the first picture only (L = sum(y[0]^2) / 2, so dy is y there and 0 elsewhere), and the
    gradient still lands on all four."""
    img = demo.rgb(72, 96).transpose(2, 0, 1)
    x = np.stack([gain * img + lift for gain, lift in ((1.0, 0.0), (0.6, 0.0), (0.8, 0.3), (1.3, -0.1))])
    gamma, beta, eps = np.array([1.0, 1.5, 0.5]), np.array([0.0, 0.5, -0.5]), 1e-5
    mu = x.mean(axis=(0, 2, 3), keepdims=True)
    var = x.var(axis=(0, 2, 3), keepdims=True)
    y = gamma[None, :, None, None] * (x - mu) / np.sqrt(var + eps) + beta[None, :, None, None]
    dy = np.zeros_like(y)
    dy[0] = y[0]
    return {"x": x, "gamma": gamma, "beta": beta, "eps": eps, "dy": dy}


def tests():
    rng = np.random.default_rng(1600)
    dy = np.zeros((2, 1, 2, 2))
    dy[1, 0, 1, 1] = 8.0
    t = [
        # the example of the statement: eight numbers with mean 5 and variance 4, one output in the loss
        {"x": np.array([2, 4, 4, 4, 5, 5, 7, 9], float).reshape(2, 1, 2, 2), "gamma": np.array([2.0]), "beta": np.array([1.0]), "eps": 0.0, "dy": dy},
    ]
    # hand-sized cases: (N, C, H, W)
    t.append(_case(rng, 2, 3, 2, 2, ints=True))  # C differs from W: gamma must be lined up with the channel axis
    t.append(_case(rng, 3, 2, 1, 1, ints=True))  # a batch of feature vectors: the fully connected case
    t.append(_case(rng, 2, 3, 2, 3, ints=True))  # ... and here C equals W
    t.append(_case(rng, 1, 2, 3, 4, ints=True))  # one picture: the statistics are over its pixels alone
    t.append(_case(rng, 1, 1, 1, 1))  # one number per channel: the variance is 0, only eps keeps the division alive
    t.append(_case(rng, 4, 3, 1, 1, eps=1e-3))
    case = _case(rng, 3, 4, 2, 5)
    case["x"][:, 1] = 0.75  # a channel that is the same everywhere (a dead ReLU feeds one of these)
    case["gamma"][2] = 0.0  # a channel switched off
    case["gamma"][3] = -1.5  # a negative scale
    t.append(case)
    t.append(_case(rng, 2, 3, 4, 4, eps=1e-5, spread=1e-3))  # variances far below eps
    t.append(_case(rng, 4, 2, 3, 3, eps=1e-5, spread=1e-2, offset=100.0))  # a large mean, a small spread
    t.append(_case(rng, 5, 3, 2, 2, eps=0.1))  # an eps large enough to matter everywhere
    t.append(_case(rng, 2, 2, 1, 2, eps=1e-5))  # four numbers per channel: m and m - 1 are far apart
    for shape in [
        (4, 8, 7, 9),
        (16, 3, 12, 12),
        (2, 32, 5, 6),
        (64, 16, 1, 1),
        (1, 8, 30, 40),
        (32, 64, 8, 8),
        (8, 16, 32, 32),
        (128, 512, 1, 1),
        (64, 256, 4, 4),
        (8, 16, 64, 64),  # the largest: 524 288 numbers
        (32, 8, 48, 40),
    ]:
        t.append(_case(rng, *shape))
    t.append(_scene())  # illustrative sample (F-007)
    return t
