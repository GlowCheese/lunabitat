import numpy as np


def render(args, expected, got, v):
    """The mask, then the distances as a heat map of their square roots (the squares are too dark)."""
    m = args["mask"]
    small = m.size <= v.TEXT_MAX_ELEMENTS
    top = max(1.0, float(np.sqrt(expected.max())))

    def distances(d, title):
        d = np.asarray(d)
        if d.shape != expected.shape or d.dtype == bool or not np.issubdtype(d.dtype, np.number):
            return v.auto(d, title)
        shade = np.sqrt(np.clip(np.nan_to_num(d.astype(np.float64)), 0, None)) / top
        caption = f"brightness: distance (square root of the value), 0 … {top:.4g}"
        return [{"title": title, "image": v.heat(shade), "text": v.as_text(d) if small else None, "caption": caption}]

    inputs = [{"title": "mask", "image": v.as_image(m), "text": v.as_text(m.astype(int)) if small else None, "caption": f"shape {m.shape}"}]
    outputs = distances(expected, "Expected")
    if got is not None:
        outputs += distances(got, "Yours") + v.diff(expected, got)
    return [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]
