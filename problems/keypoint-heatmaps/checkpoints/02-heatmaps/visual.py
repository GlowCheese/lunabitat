import numpy as np

RADIUS = 0.5  # the bar of check.py: a corner within this many pixels counts
CORNERS = ("top-left", "top-right", "bottom-right", "bottom-left")
ZOOM = 3  # how much a whole picture is blown up
HALF, CLOSE = 2, 28  # a close-up shows 2 * HALF + 1 pixels around a corner, blown up CLOSE times
WINDOW, DOTS = 3 * RADIUS, 241  # the error plot spans ±WINDOW pixels and is DOTS pixels wide
GREY = (110, 110, 110)


def panel(title, image, caption=None):
    return {"title": title, "image": np.asarray(image), "text": None, "caption": caption}


def whole(v, image, outlines):
    """The picture with one quadrilateral per (points, colour, width), a ring on each first corner."""
    pic = v.rgb(image, ZOOM)
    for pts, colour, width in outlines:
        v.draw_polyline(pic, pts, colour, closed=True, width=width)
        v.draw_points(pic, pts[:1], colour, r=5)
    return pic


def close_up(v, image, truth, marks):
    """The pixels around a true corner: a cross on it, the bar's circle around it, and a ring
    for every (point, colour) of `marks`."""
    x0, y0 = (int(c) for c in np.round(truth))
    pic = v.rgb(np.pad(image, HALF, mode="edge")[y0:y0 + 2 * HALF + 1, x0:x0 + 2 * HALF + 1], CLOSE)
    centre = truth - [x0 - HALF, y0 - HALF]
    v.draw_points(pic, [centre], v.GREEN, r=int(round(RADIUS * CLOSE)))
    for point, colour in marks:
        v.draw_points(pic, [point - [x0 - HALF, y0 - HALF]], colour, r=3, width=2)
    v.draw_points(pic, [centre], v.GREEN, r=3, cross=True)
    return pic


def error_plot(v, delta, colour):
    """Every corner's error vector (yours minus the truth) as a dot; the circle is the bar."""
    pic = v.rgb(np.zeros((DOTS, DOTS)), 1)
    mid, unit = DOTS // 2, (DOTS // 2) / WINDOW
    pic[mid, :] = pic[:, mid] = (50, 50, 50)
    d = np.nan_to_num(delta.reshape(-1, 2), nan=np.inf, posinf=np.inf, neginf=-np.inf)
    px = np.clip(np.round(mid + np.clip(d, -WINDOW, WINDOW) * unit), 1, DOTS - 2).astype(int)  # far misses sit on the frame
    for dy in (0, 1):
        for dx in (0, 1):
            pic[px[:, 1] + dy - 1, px[:, 0] + dx - 1] = colour
    v.draw_points(pic, [(mid, mid)], v.GREEN, r=int(round(RADIUS * unit)))
    return pic


def summary(err):
    return (f"{(err <= RADIUS).mean():.1%} within {RADIUS:g} px · median {np.median(err):.2f} px · "
            f"9 in 10 within {np.percentile(err, 90):.2f} px · worst {err.max():.1f} px")


def errors(points, truth):
    delta = np.asarray(points, dtype=np.float64) - truth
    err = np.hypot(delta[..., 0], delta[..., 1])
    return delta, np.where(np.isfinite(err), err, np.inf)


def render(args, expected, got, v):
    """Before a submission: training and test pictures with their true corners. After one: where
    all your corners fell around the true ones, and close-ups of three test pictures."""
    truth = args["_test_points"]
    if got is None:
        rows = []
        for name, images, points in (("Training", args["train_images"], args["train_points"]), ("Test", args["test_images"], truth)):
            panels = [panel(f"{name} picture {k}", whole(v, images[k], [(points[k], v.GREEN, 1)]),
                            "corners (x, y): " + ", ".join(f"({x:.1f}, {y:.1f})" for x, y in points[k])) for k in range(4)]
            rows.append({"label": f"{name} pictures with their true corners, in the order top-left (ringed), top-right, bottom-right, bottom-left", "panels": panels})
        return rows

    got = np.asarray(got)
    if got.shape != truth.shape or got.dtype.kind not in "fiu":
        return [{"label": None, "panels": [v.text(f"expected real coordinates of shape {truth.shape}, got {got.dtype} of shape {got.shape}", "Your corners")]}]
    delta, err = errors(got, truth)
    ref = expected is not None and np.shape(expected) == truth.shape  # absent where the reference cannot run
    plots = [panel("Your errors", error_plot(v, delta, v.RED), summary(err))]
    if ref:
        ref_delta, ref_err = errors(expected, truth)
        plots.append(panel("The reference's errors", error_plot(v, ref_delta, v.BLUE), summary(ref_err)))
    rows = [{"label": f"Every test corner as a dot at (your x − true x, your y − true y); the plot spans ±{WINDOW:g} px, "
                      f"the circle is the bar of {RADIUS:g} px, and misses farther out sit on the frame.", "panels": plots}]

    worst = err.max(axis=1)
    order = np.argsort(-worst)
    for what, i in (("your worst", order[0]), ("one in ten is worse than this", order[len(order) // 10]), ("your median", order[len(order) // 2])):
        outlines = [(truth[i], v.GREEN, 1), (got[i], v.RED, 1)] + ([(expected[i], v.BLUE, 1)] if ref else [])
        caption = "green: true corners · red: yours" + (" · blue: the reference's" if ref else "")
        panels = [panel(f"Test picture {i}", whole(v, args["test_images"][i], outlines[::-1]), caption)]
        for k, name in enumerate(CORNERS):
            marks = ([(np.asarray(expected[i, k], dtype=np.float64), v.BLUE)] if ref else []) + [(got[i, k].astype(np.float64), v.RED)]
            caption = f"yours {err[i, k]:.2f} px off" + (f" · reference {ref_err[i, k]:.2f}" if ref else "")
            panels.append(panel(name, close_up(v, args["test_images"][i], truth[i, k], marks), caption))
        rows.append({"label": f"Test picture {i} ({what}): close-ups of its corners. The cross is the true corner, the circle the bar around it.", "panels": panels})
    return rows
