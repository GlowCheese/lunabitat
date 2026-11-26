import numpy as np

SHOWN = 40  # points drawn; more than that hides the picture
SIDE = 384


def _arrow(v, pic, x, y, dx, dy, color):
    """An arrow from (x, y) to (x + dx, y + dy), in image pixels."""
    v.draw_line(pic, x, y, x + dx, y + dy, color, width=2)
    n = np.hypot(dx, dy)
    if n == 0:
        return
    for turn in (2.6, -2.6):  # two barbs, 150° either side of the direction
        c, s = np.cos(turn), np.sin(turn)
        bx, by = (c * dx - s * dy) * 0.35, (s * dx + c * dy) * 0.35
        v.draw_line(pic, x + dx, y + dy, x + dx + bx, y + dy + by, color, width=2)


def _flows(v, frame, points, flow, color, gain):
    """The frame with each point's flow drawn `gain` times longer; a cross where the flow is (0, 0)."""
    pic = v.rgb(frame, scale=max(1, SIDE // max(frame.shape)))
    for (x, y), (u, w) in zip(points, flow):
        if not np.isfinite([u, w]).all() or (u == 0 and w == 0):
            v.draw_points(pic, [(x, y)], v.YELLOW, r=4, cross=True, width=2)
        else:
            _arrow(v, pic, x, y, gain * u, gain * w, color)
            v.draw_points(pic, [(x, y)], color, r=2, width=2)
    return pic


def render(args, expected, got, v):
    """The windows on frame 1, then the flow arrows: expected in green, yours in red."""
    f1, f2, r = args["frame1"], args["frame2"], int(args["r"])
    points = np.asarray(args["points"])[:SHOWN]
    n = len(args["points"])
    scale = max(1, SIDE // max(f1.shape))
    some = f" (first {SHOWN} of {n})" if n > SHOWN else ""

    windows = v.rgb(f1, scale=scale)
    if len(points) <= 12:
        v.draw_boxes(windows, np.c_[points - r, points + r], v.BLUE, width=2, inclusive=True)
    v.draw_points(windows, points, v.BLUE, r=2, width=2)
    inputs = [
        v.image(windows, "frame1", f"shape {f1.shape} · blue: the points{some}" + (f" and their {2 * r + 1}×{2 * r + 1} windows" if len(points) <= 12 else "")),
        v.image(v.rgb(f2, scale=scale), "frame2"),
        v.image(v.rgb(f2 - f1, scale=scale), "frame2 − frame1", f"values {np.min(f2 - f1):.3g} … {np.max(f2 - f1):.3g}"),
        v.text(f"r = {r}\nmin_eig = {float(args['min_eig']):.6g}", "parameters"),
    ]

    truth = np.asarray(args["_true"], float)[:SHOWN] if "_true" in args else None
    known = [f[np.isfinite(f).all(axis=1)] for f in (expected, truth) if f is not None]
    longest = max([float(np.abs(f[:SHOWN]).max()) for f in known if f.size] + [1e-9])
    gain = max(1, int(round(0.08 * max(f1.shape) / longest)))  # the longest arrow spans about 8% of the picture
    note = f"arrows drawn ×{gain} · yellow cross: (0, 0){some}"

    outputs = []
    if expected is not None:
        outputs.append(v.image(_flows(v, f1, points, expected[:SHOWN], v.GREEN, gain), "Expected flow", note))
    if got is not None:
        if got.ndim == 2 and got.shape[1] == 2 and len(got) == n:
            outputs.append(v.image(_flows(v, f1, points, got[:SHOWN], v.RED, gain), "Your flow", note))
        else:
            outputs.append(v.text(f"array of shape {got.shape}", "Yours", f"expected shape ({n}, 2)"))
    rows = [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]
    if n <= 12:
        numbers = [v.text(args["points"], "points (x, y)")]
        if expected is not None:
            numbers.append(v.text(expected, "Expected (u, v)"))
        if got is not None:
            numbers.append(v.text(got, "Yours"))
        if truth is not None:
            numbers.append(v.text(truth, "True motion", "how the scene really moved; not what is judged"))
        rows.append({"label": "Numbers", "panels": numbers})
    return rows
