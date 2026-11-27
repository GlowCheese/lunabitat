import numpy as np

import demo


def _out(size, k, s, p):
    return (size + 2 * p - k) // s + 1


def _case(rng, n, c_in, c_out, h, w, k, s, p, ints=False):
    draw = (lambda shape: rng.integers(-3, 4, shape).astype(float)) if ints else (lambda shape: rng.normal(0, 1, shape))
    return {"x": draw((n, c_in, h, w)), "w": draw((c_out, c_in, k, k)), "b": draw((c_out,)), "s": s, "p": p,
            "dy": draw((n, c_out, _out(h, k, s, p), _out(w, k, s, p)))}


def _forward(x, w, b, s, p):
    k = w.shape[2]
    oh, ow = _out(x.shape[2], k, s, p), _out(x.shape[3], k, s, p)
    xp = np.pad(x, ((0, 0), (0, 0), (p, p), (p, p)))
    y = np.zeros((x.shape[0], w.shape[0], oh, ow)) + b[None, :, None, None]
    for u in range(k):
        for v in range(k):
            y += np.einsum("ncij,oc->noij", xp[:, :, u : u + s * (oh - 1) + 1 : s, v : v + s * (ow - 1) + 1 : s], w[:, :, u, v])
    return y


def _scene():
    """A picture through a stride-2 layer with an edge filter and a box blur, under the loss sum(y^2) / 2,
    whose gradient is dy = y. The blur is strong enough for dx to show the grid of uneven overlap."""
    x = demo.rgb(96, 128).transpose(2, 0, 1)[None]
    luma = np.array([0.299, 0.587, 0.114])[:, None, None]
    edge = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], float)
    w = np.stack([luma * edge, luma * np.full((3, 3), 1 / 3)])
    b = np.array([0.0, -0.5])
    return {"x": x, "w": w, "b": b, "s": 2, "p": 1, "dy": _forward(x, w, b, 2, 1)}


def tests():
    rng = np.random.default_rng(1700)
    t = [
        # the two examples of the statement: overlapping windows, then a stride with nothing in between
        {"x": np.arange(1, 10, dtype=float).reshape(1, 1, 3, 3), "w": np.array([[[[1, 2], [0, -1]]]], float), "b": np.array([0.5]),
         "s": 1, "p": 0, "dy": np.array([[[[1, 2], [3, 4]]]], float)},
        {"x": np.array([[[[1, 2, 3, 4, 5]]]], float), "w": np.array([[[[2]]]], float), "b": np.array([-1.0]),
         "s": 2, "p": 0, "dy": np.array([[[[10, 20, 30]]]], float)},
    ]
    # hand-sized cases: (N, C_in, C_out, H, W, k, s, p)
    for shape in [
        (2, 1, 2, 3, 3, 3, 1, 1),  # a batch and two filters
        (1, 2, 1, 6, 5, 3, 2, 0),  # the last row is in no window
        (1, 1, 1, 1, 1, 1, 1, 0),
        (2, 3, 2, 4, 5, 1, 2, 0),  # 1x1 kernel with a stride: a channel mix of every other pixel
        (1, 2, 2, 3, 4, 3, 1, 2),  # p = k - 1
        (2, 2, 3, 3, 3, 5, 1, 1),  # one window covers everything
        (1, 1, 2, 8, 7, 2, 3, 0),  # s > k: gaps between windows
        (2, 3, 4, 7, 9, 3, 2, 1),
        (2, 2, 2, 8, 8, 3, 2, 1),  # the unused row is padding
        (1, 2, 3, 9, 6, 4, 3, 2),
        (2, 2, 2, 5, 11, 5, 4, 4),
    ]:
        t.append(_case(rng, *shape, ints=True))
    for shape in [
        (3, 4, 5, 17, 23, 3, 2, 1),
        (4, 3, 8, 32, 32, 5, 1, 2),
        (2, 8, 4, 31, 30, 4, 4, 0),
        (2, 16, 16, 14, 14, 1, 1, 0),
        (2, 3, 6, 40, 40, 7, 2, 3),
        (5, 6, 7, 29, 31, 3, 3, 1),
        (2, 4, 4, 33, 47, 6, 1, 5),
        (8, 8, 16, 64, 64, 3, 1, 1),  # many channels
        (4, 16, 16, 63, 65, 3, 2, 1),
        (8, 16, 16, 45, 45, 5, 2, 2),
        (1, 1, 2, 1024, 1024, 2, 1, 0),  # many windows
        (1, 1, 1, 1023, 1024, 3, 2, 1),
    ]:
        t.append(_case(rng, *shape))
    # illustrative sample (F-007)
    t.append(_scene())
    return t
