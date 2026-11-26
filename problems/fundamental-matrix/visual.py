import numpy as np

SIDE = 320  # the longer side of each drawn image, in canvas pixels
MAX_LINES = 12
PALETTE = [
    (220, 40, 40), (40, 110, 230), (40, 170, 70), (230, 150, 0), (150, 60, 200), (0, 170, 180),
    (200, 60, 140), (110, 110, 110), (140, 100, 40), (90, 160, 0), (60, 60, 160), (240, 110, 90),
]


def _frame(pts):
    """Origin and scale of a canvas that holds the points with a margin."""
    lo, hi = pts.min(0), pts.max(0)
    margin = 0.15 * max((hi - lo).max(), 1.0)
    lo, hi = lo - margin, hi + margin
    k = SIDE / (hi - lo).max()
    shape = np.maximum(np.ceil((hi - lo) * k).astype(int), 2)
    return lo, k, (int(shape[1]), int(shape[0]))


def _draw(v, pts, lines, frame):
    """The points of one image (grey when they have no line) and the epipolar lines sent from the other image."""
    lo, k, (h, w) = frame
    pic = np.full((h, w, 3), 255, np.uint8)
    for i, (a, b, c) in enumerate(lines):
        color = PALETTE[i % len(PALETTE)]
        c = c + a * lo[0] + b * lo[1]  # the line in canvas coordinates: (a, b, c k) · (X, Y, 1) = 0
        if not np.isfinite([a, b, c]).all() or (a == 0 and b == 0):
            continue
        if abs(b) > abs(a):
            xs = np.array([0.0, w - 1.0])
            ys = -(a * xs + c * k) / b
        else:
            ys = np.array([0.0, h - 1.0])
            xs = -(b * ys + c * k) / a
        v.draw_line(pic, xs[0], ys[0], xs[1], ys[1], color)
    canvas = (pts - lo) * k
    v.draw_points(pic, canvas[len(lines):], (170, 170, 170), r=2)
    for i in range(len(lines)):
        v.draw_points(pic, canvas[i:i + 1], PALETTE[i % len(PALETTE)], r=4, width=2)
    return pic


def _text(f):
    """F at unit Frobenius norm with its first large entry positive, so that two answers can be compared by eye."""
    n = np.linalg.norm(f)
    if not np.isfinite(n) or n == 0:
        return str(f)
    f = f / n
    f = -f if f.flat[np.argmax(np.abs(f) > 0.5 * np.abs(f).max())] < 0 else f
    return "\n".join("  ".join(f"{0.0 if abs(x) < 5e-13 else x: .3e}" for x in row) for row in f)


def _distance(f, x1, x2):
    """The mean symmetric epipolar distance of the statement, in pixels."""
    l2, l1 = x1 @ f.T, x2 @ f
    r = np.abs(np.sum(x2 * l2, axis=1))
    with np.errstate(divide="ignore", invalid="ignore"):
        return float(np.mean(r / np.hypot(l2[:, 0], l2[:, 1]) + r / np.hypot(l1[:, 0], l1[:, 1])) / 2)


def _panels(v, f, pts1, pts2, frames, name):
    if f is None:
        return []
    f = np.asarray(f)
    if f.shape != (3, 3) or not np.issubdtype(f.dtype, np.number):
        return v.auto(f, name)
    f = f.astype(float)
    x1 = np.c_[pts1, np.ones(len(pts1))]
    x2 = np.c_[pts2, np.ones(len(pts2))]
    m = min(len(pts1), MAX_LINES)
    caption = "each line should pass through the point of its colour" + (f" (first {m} matches)" if m < len(pts1) else "")
    return [
        v.image(_draw(v, pts1, x2[:m] @ f, frames[0]), f"{name}: image 1, lines Fᵀx'", caption),
        v.image(_draw(v, pts2, x1[:m] @ f.T, frames[1]), f"{name}: image 2, lines F x", caption),
        v.text(_text(f), f"{name} F", f"at unit norm · mean epipolar distance {_distance(f, x1, x2):.3g} px"),
    ]


def render(args, expected, got, v):
    """Both images with their points and the epipolar lines F draws for them, for the reference and for the submission."""
    pts1, pts2 = np.asarray(args["pts1"], float), np.asarray(args["pts2"], float)
    frames = _frame(pts1), _frame(pts2)
    rows = [{"label": "Input", "panels": v.auto(pts1, "pts1", table=True) + v.auto(pts2, "pts2", table=True)}]
    rows.append({"label": "Expected", "panels": _panels(v, expected, pts1, pts2, frames, "Expected")})
    if got is not None:
        rows.append({"label": "Yours", "panels": _panels(v, got, pts1, pts2, frames, "Yours")})
    return rows
