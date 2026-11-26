import numpy as np

GLYPHS = ["plus", "cross", "ring", "square", "triangle", "bars lying", "bars standing", "arrow up", "arrow right", "corner"]
COLS, ROWS, ZOOM = 4, 2, 2  # pictures per class, and how much they are blown up
GREY = (90, 90, 90)


def mosaic(images, frames):
    """COLS x ROWS pictures, each inside a frame of its colour."""
    h, w = images.shape[1:]
    out = np.zeros((ROWS * (h + 2), COLS * (w + 2), 3), np.uint8)
    for k, (img, colour) in enumerate(zip(images[:COLS * ROWS], frames)):
        r, c = divmod(k, COLS)
        cell = out[r * (h + 2):(r + 1) * (h + 2), c * (w + 2):(c + 1) * (w + 2)]
        cell[:] = colour
        cell[1:-1, 1:-1] = img[..., None]
    return out.repeat(ZOOM, 0).repeat(ZOOM, 1)


def panel(title, image, caption=None):
    return {"title": title, "image": image, "text": None, "caption": caption}


def render(args, expected, got, v):
    """The training pictures of each class; after a submission, the weights as pictures and how
    the hidden test pictures were classified."""
    names = [f"Class {k} · {GLYPHS[g]}" for k, g in enumerate(args["_glyph_of_class"])]
    if got is None:
        x, y = args["train_images"], args["train_labels"]
        per_class = int((y == 0).sum())
        panels = [panel(names[k], mosaic(x[y == k], [GREY] * (COLS * ROWS))) for k in range(10)]
        return [{"label": f"Training pictures: {COLS * ROWS} of the {per_class} of each class", "panels": panels}]

    x, y = args["_test_images"], args["_test_labels"]
    m, (h, w) = len(x), x.shape[1:]
    d = h * w
    weights = np.asarray(got)
    if weights.shape != (d + 1, 10) or weights.dtype.kind not in "fiub" or not np.isfinite(weights).all():
        what = f"shape {weights.shape}" if weights.shape != (d + 1, 10) else "NaN or infinity in them"
        return [{"label": None, "panels": [v.text(f"weights with {what} cannot be drawn", "Your weights")]}]
    weights = weights.astype(np.float64)

    templates = []
    for k in range(10):
        t = weights[:d, k].reshape(h, w)
        peak = np.abs(t).max()
        grey = np.full((h, w), 128, np.uint8) if peak == 0 else np.clip(128 + 127 * t / peak + 0.5, 0, 255).astype(np.uint8)
        templates.append(panel(names[k], grey.repeat(8, 0).repeat(8, 1), f"largest |weight| {peak:.3g}, bias {weights[d, k]:+.3g}"))

    pred = ((x.reshape(m, d) / 255.0) @ weights[:d] + weights[d]).argmax(axis=1)
    tests = []
    for k in range(10):
        idx = np.flatnonzero(y == k)
        idx = np.concatenate([idx[pred[idx] != k], idx[pred[idx] == k]])[:COLS * ROWS]  # mistakes first
        right = int((pred[y == k] == k).sum())
        caption = f"{right} of {int((y == k).sum())} right"
        wrong = [int(p) for p in pred[idx] if p != k]
        if wrong:
            caption += "; the red ones were taken for class " + ", ".join(map(str, wrong))
        tests.append(panel(names[k], mosaic(x[idx], [v.GREEN if pred[i] == k else v.RED for i in idx]), caption))
    return [
        {"label": "Your weights: column k of W as a picture. Bright pixels raise the score of class k, dark ones lower it, mid-grey is zero.", "panels": templates},
        {"label": f"Hidden test pictures, mistakes first (green frame: right, red: wrong). Accuracy {(pred == y).mean():.1%}.", "panels": tests},
    ]
