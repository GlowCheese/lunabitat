import numpy as np

GREY = (120, 120, 120)
TOLERANCE = 1


def render(args, expected, got, v):
    """The two views, then disparity maps as heat images (dark = far, bright = near): the truth,
    the reference's, yours, and where yours is off by more than a pixel."""
    truth, seen, dmax = args["_disparity"], args["_seen"], max(1, args["max_disparity"])
    step = int(np.ceil(max(truth.shape) / v.MAX_SIDE))  # large maps are drawn every step-th pixel
    zoom = max(1, 256 // max(truth.shape))  # small ones are blown up

    def fit(pic):
        return np.ascontiguousarray(pic[::step, ::step].repeat(zoom, 0).repeat(zoom, 1))

    def heat(d, grey=None):
        pic = v.heat(np.nan_to_num(np.asarray(d, dtype=np.float64))[::step, ::step] / dmax)
        if grey is not None:
            pic[grey[::step, ::step]] = GREY
        return pic.repeat(zoom, 0).repeat(zoom, 1)

    def within(d):
        ok = np.abs(d.astype(np.float64) - truth) <= TOLERANCE
        return ok, f"{(ok & seen).sum() / max(1, seen.sum()):.1%} of the judged pixels within {TOLERANCE}"

    def panel(title, pic, caption=None):
        return {"title": title, "image": pic, "text": None, "caption": caption}

    cameras = [panel("Left", fit(v.as_image(args["left"], shrink=False))), panel("Right", fit(v.as_image(args["right"], shrink=False)))]
    maps = [panel("True disparity", heat(truth, ~seen), f"0 (dark) … {dmax} (bright); grey: the right camera does not see it, not judged")]
    if expected is not None and expected.shape == truth.shape:
        maps.append(panel("Reference", heat(expected), within(expected)[1]))
    if got is not None:
        if got.shape != truth.shape or got.dtype.kind not in "biuf":
            maps.append(v.text(f"expected an integer array of shape {truth.shape}, yours is {got.dtype} of shape {got.shape}", "Yours"))
        else:
            ok, caption = within(got)
            maps.append(panel("Yours", heat(got), caption))
            wrong = np.empty(truth.shape + (3,), np.uint8)
            wrong[...] = (20, 60, 30)
            wrong[~ok] = v.RED
            wrong[~seen] = GREY
            maps.append(panel("Your errors", fit(wrong), f"red: off by more than {TOLERANCE}; grey: not judged"))
    return [{"label": "Cameras", "panels": cameras}, {"label": "Disparity", "panels": maps}]
