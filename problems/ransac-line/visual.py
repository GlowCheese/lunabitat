import numpy as np

SIZE = 300  # the [0, 100]² square drawn at this many pixels, y axis pointing up


def _to_px(x, y):
    s = (SIZE - 1) / 100
    return np.asarray(x) * s, (100 - np.asarray(y)) * s


def _plot(v, points, lines):
    pic = np.full((SIZE, SIZE, 3), 255, np.uint8)
    px, py = _to_px(points[:, 0], points[:, 1])
    v.draw_points(pic, np.c_[px, py], (110, 110, 110), r=1)
    for (a, b, c), color in lines:
        n = np.hypot(a, b)
        if not np.isfinite([a, b, c]).all() or n == 0:
            continue
        a, b, c = a / n, b / n, c / n
        if abs(b) > abs(a):
            xs = np.array([0.0, 100.0])
            ys = -(a * xs + c) / b
        else:
            ys = np.array([0.0, 100.0])
            xs = -(b * ys + c) / a
        (x0, x1), (y0, y1) = _to_px(xs, ys)
        v.draw_line(pic, x0, y0, x1, y1, color, width=2)
    return pic


def render(args, expected, got, v):
    """The points with the true line (green) and yours (red)."""
    pts = np.asarray(args["points"], float)
    lines = [(args["_line"], v.GREEN)]
    if got is not None and np.shape(got) == (3,):
        lines.append((got, v.RED))
    caption = "green: true line" + (" · red: yours" if len(lines) > 1 else "")
    return [
        {"label": "Input", "panels": [v.image(_plot(v, pts, lines), f"{len(pts)} points", caption)]},
        {"label": "Output", "panels": v.auto(expected, "Expected") + v.auto(got, "Yours")},
    ]
