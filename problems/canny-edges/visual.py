from pathlib import Path

import numpy as np

WHITE = (255, 255, 255)
GREY = (90, 90, 90)


def _magnitude(image):
    p = np.pad(image.astype(np.int64), 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:])
    return np.sqrt(gx * gx + gy * gy)


def _paint(v, shape, layers):
    pic = np.zeros(shape + (3,), np.uint8)
    for mask, color in layers:
        pic[mask] = color
    return v.rgb(_big(pic))  # blown up further when tiny


def _big(a):
    """Pictures up to 200 pixels across are blown up 2x, so single edge pixels show."""
    return a.repeat(2, 0).repeat(2, 1) if max(a.shape[:2]) <= 200 else a



def _ref():
    """The reference's own steps, to show which thinned weak pixels hysteresis dropped."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("canny_ref", Path(__file__).with_name("ref.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def render(args, expected, got, v):
    """The band that plain thresholding would give, then the edge map: strong pixels white, weak
    pixels kept by hysteresis yellow; on yours, missing pixels red and extra ones blue."""
    image, low, high = args["image"], int(args["low"]), int(args["high"])
    m = _magnitude(image)
    small = image.size <= 100
    band = m >= low
    inputs = [
        {"title": "image", "image": v.rgb(_big(image)), "text": v.as_text(image) if small else None, "caption": f"shape {image.shape}, low = {low}, high = {high}"},
        {"title": "M ≥ low, before thinning", "image": v.rgb(_big(band)), "text": v.as_text(np.round(m).astype(int)) if small else None, "caption": f"{int(band.sum())} pixels" + (" (M rounded below)" if small else "")},
    ]
    expected = np.asarray(expected).astype(bool)
    strong = expected & (m >= high)
    ref = _ref()
    kept, m2 = ref.thin(*ref.sobel(image))
    dropped = kept & (m2 >= low * low) & ~expected  # thinned, above low, but connected to nothing strong
    outputs = [
        {
            "title": "Expected",
            "image": _paint(v, image.shape, [(dropped, GREY), (expected, v.YELLOW), (strong, WHITE)]),
            "text": v.as_text(expected.astype(int)) if small else None,
            "caption": f"{int(strong.sum())} strong (white), {int((expected & ~strong).sum())} weak kept (yellow), "
            f"{int(dropped.sum())} weak dropped (grey): not connected to a strong pixel",
        }
    ]
    if got is not None:
        g = np.asarray(got)
        if g.shape != expected.shape:
            outputs.append(v.text(f"expected shape {expected.shape}, yours {g.shape}", "Yours"))
        else:
            g = g.astype(bool)
            missing, extra = expected & ~g, g & ~expected
            caption = "identical" if not (missing.any() or extra.any()) else f"{int(missing.sum())} missing (red), {int(extra.sum())} extra (blue)"
            outputs.append(
                {
                    "title": "Yours",
                    "image": _paint(v, image.shape, [(g, WHITE), (missing, v.RED), (extra, v.BLUE)]),
                    "text": v.as_text(g.astype(int)) if small else None,
                    "caption": caption,
                }
            )
    return [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]
