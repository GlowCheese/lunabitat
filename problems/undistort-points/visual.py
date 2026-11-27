import numpy as np

WIDTH = 384  # the picture's longer side in canvas pixels: what judge/visual.py shows unshrunk
MARGIN = 14
GREY = (175, 175, 175)


def _canvas(clouds):
    """A white canvas that holds every point of `clouds`, and the map from pixels to it."""
    every = np.vstack(clouds)
    lo, hi = every.min(0), every.max(0)
    s = (WIDTH - 2 * MARGIN - 1) / max(hi[0] - lo[0], hi[1] - lo[1], 1e-9)
    pic = np.full((int(round((hi[1] - lo[1]) * s)) + 2 * MARGIN + 1, int(round((hi[0] - lo[0]) * s)) + 2 * MARGIN + 1, 3), 255, np.uint8)
    return pic, lambda p: (np.asarray(p, float) - lo) * s + MARGIN


def _mesh(v, pic, pts, grid, color, width=1):
    """The points as rings; joined along the rows and columns when they form a grid."""
    if grid is not None:
        g = pts.reshape(int(grid[0]), int(grid[1]), 2)
        for line in list(g) + list(g.transpose(1, 0, 2)):
            v.draw_polyline(pic, line, color, width=width)
    v.draw_points(pic, pts, color, r=2)


def render(args, expected, got, v):
    """The measured, distorted points (blue), then the true ones (green) with yours (red crosses)."""
    pts, truth = np.asarray(args["points"], float), np.asarray(args["_true"], float)
    grid = args.get("_grid")
    pic_in, to = _canvas([pts, truth])
    _mesh(v, pic_in, to(pts), grid, v.BLUE)
    pic_out = np.full_like(pic_in, 255)
    _mesh(v, pic_out, to(pts), grid, GREY)
    if grid is None:
        for a, b in zip(to(pts), to(truth)):
            v.draw_line(pic_out, a[0], a[1], b[0], b[1], GREY)
    _mesh(v, pic_out, to(truth), grid, v.GREEN)
    caption = "grey: the input · green: the true points"
    yours = []
    if got is not None:
        yours = [v.text(got, "Yours", f"shape {np.shape(got)}")]
        ok = np.shape(got) == truth.shape and np.asarray(got).dtype.kind in "fiu"
        if ok:
            g = np.asarray(got, float)
            v.draw_points(pic_out, to(g), v.RED, r=4, cross=True)
            err = np.hypot(g[:, 0] - truth[:, 0], g[:, 1] - truth[:, 1])
            caption += f" · red: yours, at worst {err.max():.3g} px off" if np.isfinite(err).all() else " · red: yours, with NaN or infinity"
    return [
        {"label": "Input", "panels": [
            v.image(pic_in, "points: where the lens put them", f"{len(pts)} points"),
            v.text(pts, "points", f"shape {pts.shape}"),
            v.text(args["K"], "K"),
            v.text(args["dist"], "dist", "k1, k2, p1, p2, k3"),
        ]},
        {"label": "Output", "panels": [v.image(pic_out, "where they belong", caption), v.text(expected, "Expected", f"shape {np.shape(expected)}")] + yours},
    ]
