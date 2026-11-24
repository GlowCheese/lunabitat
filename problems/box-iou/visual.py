import numpy as np


def render(args, expected, got, v):
    """Boxes a (blue) and b (yellow), then the IoU matrices."""
    a, b = np.asarray(args["a"], float), np.asarray(args["b"], float)
    hi = np.ceil(np.vstack([a, b])[:, 2:].max(0) + 1)
    s = max(1.0, 240 / hi.max())
    pic = np.full((int(hi[1] * s), int(hi[0] * s), 3), 255, np.uint8)
    v.draw_boxes(pic, a * s, v.BLUE, width=2)
    v.draw_boxes(pic, b * s, v.YELLOW, width=2)
    rows = [{"label": "Input", "panels": [v.image(pic, "a (blue), b (yellow)", f"{len(a)} × {len(b)} boxes"), v.text(a, "a"), v.text(b, "b")]}]
    out = v.auto(expected, "Expected")
    if got is not None:
        out += v.auto(got, "Yours") + v.diff(expected, got)
    rows.append({"label": "Output", "panels": out})
    return rows
