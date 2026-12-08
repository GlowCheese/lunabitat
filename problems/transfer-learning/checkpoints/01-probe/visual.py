import numpy as np

ZOOM = 2
GREY = (90, 90, 90)
SHOWN = 6  # test pictures per class on the result page
QUERIES, NEIGHBOURS = 8, 4  # the nearest-neighbour rows


def strip(images, frames):
    """Pictures side by side, each inside a frame of its colour."""
    h, w = images.shape[1:]
    out = np.zeros((h + 2, len(images) * (w + 2), 3), np.uint8)
    for k, (img, colour) in enumerate(zip(images, frames)):
        cell = out[:, k * (w + 2):(k + 1) * (w + 2)]
        cell[:] = colour
        cell[1:-1, 1:-1] = img[..., None]
    return out.repeat(ZOOM, 0).repeat(ZOOM, 1)


def panel(title, image, caption=None):
    return {"title": title, "image": image, "text": None, "caption": caption}


def nearest(queries, bank):
    """For every row of `queries`, the rows of `bank` from nearest to farthest (Euclidean)."""
    d = (queries ** 2).sum(1)[:, None] - 2 * queries @ bank.T + (bank ** 2).sum(1)[None]
    return np.argsort(d, axis=1, kind="stable")


def neighbour_rows(args, v):
    """The same test pictures with their nearest training pictures, by pixels and by features."""
    x, y = args["train_images"], args["train_labels"]
    xt, yt = args["_test_images"], args["_test_labels"]
    by_pixels = nearest(xt.reshape(len(xt), -1) / 255.0, x.reshape(len(x), -1) / 255.0)
    by_features = nearest(args["_test_features"].astype(np.float64), args["_train_features"].astype(np.float64))
    queries = [int(np.flatnonzero(yt == k)[0]) for k in range(QUERIES)]  # the first test picture of classes 0..7
    rows = []
    for order, what in ((by_pixels, "pixels"), (by_features, "the backbone's 128 features")):
        share = (y[order[:, 0]] == yt).mean()
        panels = []
        for q in queries:
            near = order[q, :NEIGHBOURS]
            frames = [v.BLUE] + [v.GREEN if y[i] == yt[q] else v.RED for i in near]
            panels.append(panel(f"Test picture of class {yt[q]}", strip(np.concatenate([xt[q:q + 1], x[near]]), frames),
                                "then classes " + ", ".join(str(int(y[i])) for i in near)))
        rows.append({"label": f"Nearest training pictures by {what}: a test picture (blue frame) and the {NEIGHBOURS} training pictures closest to it "
                              f"(green: the same rune, red: another). Taking the class of the closest one gets {share:.1%} of the test pictures right.",
                     "panels": panels})
    return rows


def render(args, expected, got, v):
    """The training pictures of each class; after a submission, how the handed-in layer classifies
    the hidden test pictures, and what the features it works on are worth."""
    x, y = args["train_images"], args["train_labels"]
    ways = int(y.max()) + 1
    if got is None:
        panels = [panel(f"Class {k}", strip(x[y == k], [GREY] * int((y == k).sum()))) for k in range(ways)]
        return [{"label": f"The training pictures: all {int((y == 0).sum())} of each class", "panels": panels}]

    xt, yt, f = args["_test_images"], args["_test_labels"], args["_test_features"].astype(np.float64)
    weights = np.asarray(got)
    d = f.shape[1]
    if weights.shape != (d + 1, ways) or weights.dtype.kind not in "fiub" or not np.isfinite(weights.astype(np.float64)).all():
        what = f"shape {weights.shape}" if weights.shape != (d + 1, ways) else "NaN or infinity in them"
        return [{"label": None, "panels": [v.text(f"weights with {what} cannot be used", "Your layer")]}] + neighbour_rows(args, v)
    weights = weights.astype(np.float64)
    pred = (f @ weights[:d] + weights[d]).argmax(axis=1)
    panels = []
    for k in range(ways):
        idx = np.flatnonzero(yt == k)
        idx = np.concatenate([idx[pred[idx] != k], idx[pred[idx] == k]])[:SHOWN]  # mistakes first
        caption = f"{int((pred[yt == k] == k).sum())} of {int((yt == k).sum())} right"
        wrong = [str(int(p)) for p in pred[idx] if p != k]
        if wrong:
            caption += "; the red ones were taken for class " + ", ".join(wrong)
        panels.append(panel(f"Class {k}", strip(xt[idx], [v.GREEN if pred[i] == k else v.RED for i in idx]), caption))
    return [{"label": f"Hidden test pictures, mistakes first (green frame: right, red: wrong). Accuracy {(pred == yt).mean():.1%}.", "panels": panels}] + neighbour_rows(args, v)
