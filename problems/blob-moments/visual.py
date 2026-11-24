import numpy as np


def _mark(v, mask, result, color):
    pic = v.rgb(mask)
    if np.shape(result) == (3,) and np.isfinite(result).all():
        cx, cy, th = (float(x) for x in result)
        r = 0.4 * max(mask.shape)
        v.draw_line(pic, cx - r * np.cos(th), cy - r * np.sin(th), cx + r * np.cos(th), cy + r * np.sin(th), color, width=2)
        v.draw_points(pic, [(cx, cy)], color, r=4, cross=True)
    return pic


def render(args, expected, got, v):
    """The mask with the centroid and major axis: expected (green), yours (red)."""
    m = args["mask"]
    small = m.size <= 100
    inputs = [{"title": "mask", "image": v.as_image(m), "text": v.as_text(m.astype(int)) if small else None, "caption": f"shape {m.shape}"}]
    outputs = [v.image(_mark(v, m, expected, v.GREEN), "Expected", v.as_text(expected))]
    if got is not None:
        outputs.append(v.image(_mark(v, m, got, v.RED), "Yours", v.as_text(got)))
    return [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]
