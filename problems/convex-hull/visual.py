import numpy as np


def _hull(result):
    """The result as (K, 2) points if it can be drawn, else None."""
    if result is None:
        return None
    a = np.asarray(result)
    if a.ndim != 2 or a.shape[1] != 2 or len(a) == 0 or a.dtype.kind not in "iuf" or not np.isfinite(a).all():
        return None
    return a.astype(float)


def _inside(hull):
    """Pixels whose centre lies in or on a polygon with integer vertices (Pick's theorem)."""
    p = np.asarray(hull, dtype=np.int64)
    q = np.roll(p, -1, axis=0)
    twice_area = abs(int((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum()))
    on_edges = int(np.gcd(np.abs(q[:, 0] - p[:, 0]), np.abs(q[:, 1] - p[:, 1])).sum())
    return (twice_area + on_edges) // 2 + 1


def _draw(v, mask, hull, color):
    pic = v.rgb(mask.astype(np.uint8) * 110, scale=max(1, 320 // max(mask.shape)))
    if hull is not None:
        v.draw_polyline(pic, hull, color, closed=True)
        v.draw_polyline(pic, hull[:2], color, width=5)
        v.draw_points(pic, hull, color, r=3)
        v.draw_points(pic, hull[:1], color, r=7, cross=True, width=2)
    return pic


def render(args, expected, got, v):
    """The mask with the hull drawn on it: expected (green), yours (red). The cross is the first
    vertex and the thick edge leads to the second one."""
    m = args["mask"]
    n = int(m.sum())
    inputs = [{"title": "mask", "image": v.as_image(m), "text": v.as_text(m.astype(int)) if m.size <= 100 else None,
               "caption": f"shape {m.shape}, {n} foreground pixels"}]
    inside = _inside(expected)
    caption = f"{len(expected)} vertices, from the cross along the thick edge · solidity {n} / {inside} = {n / inside:.2f}"
    outputs = [{"title": "Expected", "image": v.as_image(_draw(v, m, _hull(expected), v.GREEN)), "text": v.as_text(expected), "caption": caption}]
    if got is not None:
        hull = _hull(got)
        caption = f"{len(hull)} vertices, from the cross along the thick edge" if hull is not None else f"not a (K, 2) array of points: shape {np.shape(got)}"
        outputs.append({"title": "Yours", "image": v.as_image(_draw(v, m, hull, v.RED)), "text": v.as_text(got), "caption": caption})
    return [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]
