import numpy as np

GLYPHS = ["plus", "cross", "ring", "square", "triangle", "bars lying", "bars standing", "arrow up", "arrow right", "corner"]
COLS, ROWS, ZOOM = 3, 2, 2  # pictures per class, and how much they are blown up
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
    """The training pictures of each class; after a submission, how the test pictures were classified."""
    names = [f"Class {k} · {GLYPHS[g]}" for k, g in enumerate(args["_glyph_of_class"])]
    if got is None:
        x, y = args["train_images"], args["train_labels"]
        per_class = int((y == 0).sum())
        panels = [panel(names[k], mosaic(x[y == k], [GREY] * (COLS * ROWS))) for k in range(10)]
        return [{"label": f"Training pictures: {COLS * ROWS} of the {per_class} of each class", "panels": panels}]

    x, y = args["test_images"], args["_test_labels"]
    pred = np.asarray(got)
    if pred.shape != y.shape or pred.dtype.kind not in "fiub":
        return [{"label": None, "panels": [v.text(f"expected {y.shape} class ids, got {pred.dtype} of shape {pred.shape}", "Your predictions")]}]
    panels = []
    for k in range(10):
        idx = np.flatnonzero(y == k)
        idx = np.concatenate([idx[pred[idx] != k], idx[pred[idx] == k]])[:COLS * ROWS]  # mistakes first
        right = int((pred[y == k] == k).sum())
        caption = f"{right} of {int((y == k).sum())} right"
        wrong = [f"{p:g}" for p in pred[idx] if p != k]
        if wrong:
            caption += "; the red ones were taken for class " + ", ".join(wrong)
        panels.append(panel(names[k], mosaic(x[idx], [v.GREEN if pred[i] == k else v.RED for i in idx]), caption))
    return [{"label": f"Test pictures, mistakes first (green frame: right, red: wrong). Accuracy {(pred == y).mean():.1%}.", "panels": panels}]
