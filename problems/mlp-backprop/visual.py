import numpy as np

SIDE = 360  # canvas side, pixels
SPAN = 1.2  # the canvas shows [-SPAN, SPAN] on both axes; y points up
COLOURS = np.array([(40, 110, 230), (240, 140, 20), (40, 170, 70), (160, 80, 200), (220, 40, 40)], np.uint8)
INK = (40, 40, 40)


def grid():
    """The plane coordinates of every canvas pixel, as (SIDE * SIDE, 2)."""
    c = (np.arange(SIDE) + 0.5) / SIDE * 2 * SPAN - SPAN
    x, y = np.meshgrid(c, -c)
    return np.stack([x.ravel(), y.ravel()], axis=1)


def regions(classes_of_pixels):
    """A canvas tinted with the colour of the class predicted at every pixel."""
    tint = (255 - (255 - COLOURS.astype(np.float64)) * 0.3).astype(np.uint8)
    return tint[classes_of_pixels].reshape(SIDE, SIDE, 3).copy()


def dots(canvas, points, colours, r=1, ring=None):
    """Each point as a small square of its colour; with `ring`, inside a frame of that colour."""
    px = np.floor((points[:, 0] + SPAN) / (2 * SPAN) * SIDE).astype(int)
    py = np.floor((SPAN - points[:, 1]) / (2 * SPAN) * SIDE).astype(int)
    for rr, colour in ([(r + 2, ring)] if ring is not None else []) + [(r, colours)]:
        for dy in range(-rr, rr + 1):
            for dx in range(-rr, rr + 1):
                ys, xs = py + dy, px + dx
                keep = (ys >= 0) & (ys < SIDE) & (xs >= 0) & (xs < SIDE)
                canvas[ys[keep], xs[keep]] = colour if np.ndim(colour) == 1 else colour[keep]
    return canvas


def panel(title, image, caption=None):
    return {"title": title, "image": image, "text": None, "caption": caption}


def linear_classifier(x, y, classes):
    """Softmax regression on the raw coordinates, trained to the end: the best straight cuts there are."""
    xb = np.hstack([x, np.ones((len(x), 1))])
    onehot = np.eye(classes)[y]
    w = np.zeros((3, classes))
    for _ in range(2000):
        z = xb @ w
        p = np.exp(z - z.max(axis=1, keepdims=True))
        p /= p.sum(axis=1, keepdims=True)
        w -= xb.T @ (p - onehot) / len(x)
    return w


def unpack(weights, hidden, classes):
    w = np.asarray(weights, dtype=np.float64)
    return (w[:2 * hidden].reshape(2, hidden), w[2 * hidden:3 * hidden],
            w[3 * hidden:3 * hidden + hidden * classes].reshape(hidden, classes), w[3 * hidden + hidden * classes:])


def render(args, expected, got, v):
    """The training points and a linear classifier's regions; after a submission, the network's
    regions over the hidden test points, and the line along which each hidden unit switches on."""
    classes, hidden = int(args["classes"]), int(args["hidden"])
    if got is None:
        x, y = args["points"], args["labels"]
        w = linear_classifier(x, y, classes)
        g = grid()
        cut = regions((g @ w[:2] + w[2]).argmax(axis=1))
        right = ((x @ w[:2] + w[2]).argmax(axis=1) == y).mean()
        return [{"label": f"Test with {classes} classes and {hidden} hidden units: {len(x)} training points, coloured by class", "panels": [
            panel("Training points", dots(np.full((SIDE, SIDE, 3), 255, np.uint8), x, COLOURS[y])),
            panel("A linear classifier", dots(cut, x, COLOURS[y]),
                  f"softmax regression on (x, y): each region is tinted with its class; {right:.1%} of the training points are right"),
        ]}]

    x, y = args["_test_points"], args["_test_labels"]
    size = hidden * (classes + 3) + classes
    weights = np.asarray(got)
    if weights.shape != (size,) or weights.dtype.kind not in "fiub" or not np.isfinite(weights).all():
        what = f"shape {weights.shape}" if weights.shape != (size,) else "NaN or infinity in them"
        return [{"label": None, "panels": [v.text(f"weights with {what} cannot be drawn", "Your network")]}]
    w1, b1, w2, b2 = unpack(weights, hidden, classes)

    def scores(p):
        with np.errstate(all="ignore"):
            return np.nan_to_num(np.maximum(p @ w1 + b1, 0) @ w2 + b2)

    g = grid()
    pred = scores(x).argmax(axis=1)
    wrong = pred != y
    canvas = dots(regions(scores(g).argmax(axis=1)), x[~wrong], COLOURS[y[~wrong]])
    canvas = dots(canvas, x[wrong], COLOURS[y[wrong]], ring=np.array(INK, np.uint8))

    # Unit j switches on where a[j] = x @ w1[:, j] + b1[j] crosses zero: a straight line. It runs
    # between two neighbouring pixels when a[j] is positive at one and not at the other. A unit
    # whose two weights are zero is the same everywhere and has no line.
    with np.errstate(all="ignore"):
        on = (g @ w1 + b1 > 0).reshape(SIDE, SIDE, hidden)
        dead = int((~(x @ w1 + b1 > 0).any(axis=0)).sum())
    edge = np.zeros_like(on)
    edge[:, :-1] |= on[:, :-1] != on[:, 1:]
    edge[:-1] |= on[:-1] != on[1:]
    lines = dots(np.full((SIDE, SIDE, 3), 255, np.uint8), x, (255 - (255 - COLOURS[y].astype(np.float64)) * 0.45).astype(np.uint8))
    lines[edge.any(axis=2)] = INK
    flat = int(((w1[0] == 0) & (w1[1] == 0)).sum())
    notes = []
    if flat < hidden:
        notes.append(f"{int(edge.any(axis=(0, 1)).sum())} of the {hidden - flat} lines cross the picture")
    if flat:
        notes.append(f"{flat} unit{'s have' if flat > 1 else ' has'} zero weights and no line")
    if dead:
        notes.append(f"{dead} unit{'s are' if dead > 1 else ' is'} off for every test point")
    caption = "; ".join(notes)
    return [{"label": f"Your network on the {len(x)} hidden test points: accuracy {(~wrong).mean():.1%}", "panels": [
        panel("Decision regions", canvas, f"each region is tinted with the class your network gives it; the {int(wrong.sum())} framed points are in the wrong region"),
        panel("Hidden units", lines, caption + ". Each unit is zero on one side of its line and grows linearly on the other."),
    ]}]
