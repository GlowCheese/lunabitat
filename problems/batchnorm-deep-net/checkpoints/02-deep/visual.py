import numpy as np

GLYPHS = ["plus", "cross", "ring", "square", "triangle", "bars lying", "bars standing", "arrow up", "arrow right", "corner"]
COLS, ROWS, ZOOM = 4, 2, 2  # pictures per class, and how much they are blown up
GREY = (90, 90, 90)

# The judge's network, as in check.py (a drawing must not depend on another file of the checkpoint
# being importable): keep the two in step.
LAYERS, WIDTH, POOL_AFTER = 20, 16, (6, 13)
SIZE = 9 * WIDTH + 2 * WIDTH + (LAYERS - 1) * (9 * WIDTH * WIDTH + 2 * WIDTH) + 10 * WIDTH + 10
LOW, HIGH = -10, 4  # the plot shows spreads from 1e-10 to 1e4
STEP_X, STEP_Y, PAD = 18, 16, 10  # pixels per layer, per factor of 10, around the plot


def forward(images, w):
    """Class scores (N, 10) and, for every layer, how much its output differs from picture to
    picture: the standard deviation over the batch, averaged over channels and positions."""
    w = np.asarray(w, dtype=np.float64)
    x = (images / 51.0 - 1.0)[..., None]
    scales, at = [], 0
    with np.errstate(all="ignore"):
        for l in range(LAYERS):
            n, h, wd, c_in = x.shape
            k = w[at:at + WIDTH * c_in * 9].reshape(WIDTH, c_in, 3, 3)
            a, b = w[at + k.size:at + k.size + WIDTH], w[at + k.size + WIDTH:at + k.size + 2 * WIDTH]
            at += k.size + 2 * WIDTH
            xp = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))
            cols = np.concatenate([xp[:, u:u + h, v:v + wd] for u in range(3) for v in range(3)], axis=3)
            z = (cols.reshape(-1, 9 * c_in) @ k.transpose(2, 3, 1, 0).reshape(9 * c_in, WIDTH)).reshape(n, h, wd, WIDTH)
            x = np.maximum(a * z + b, 0)
            scales.append(float(np.nan_to_num(np.clip(np.nan_to_num(x, nan=0.0), 0, 1e30).std(axis=0).mean(), nan=0.0)))
            if l + 1 in POOL_AFTER:
                x = x.reshape(n, h // 2, 2, wd // 2, 2, WIDTH).max(axis=(2, 4))
        return x.max(axis=(1, 2)) @ w[at:at + WIDTH * 10].reshape(WIDTH, 10) + w[at + WIDTH * 10:], scales


def usable(w):
    w = np.asarray(w)
    return w.shape == (SIZE,) and w.dtype.kind in "fiub" and bool(np.isfinite(w.astype(np.float64)).all())


def scale_plot(v, curves):
    """One dot per layer at the height of log10(spread), joined by lines; a grid line for every
    factor of 10, the brighter one at 1."""
    h, w = (HIGH - LOW) * STEP_Y + 2 * PAD, (LAYERS - 1) * STEP_X + 2 * PAD
    pic = v.rgb(np.zeros((h, w)), 1)
    row = lambda e: PAD + (HIGH - e) * STEP_Y
    for e in range(LOW, HIGH + 1):
        pic[int(row(e)), PAD:w - PAD] = (150, 150, 150) if e == 0 else (45, 45, 45)
    for l in range(0, LAYERS, 5):  # a tick below layers 1, 6, 11, 16
        pic[h - PAD:h - PAD + 5, PAD + l * STEP_X] = (150, 150, 150)
    for scales, colour in curves:
        e = np.clip(np.log10(np.maximum(np.asarray(scales, dtype=np.float64), 1e-300)), LOW, HIGH)
        pts = np.stack([PAD + np.arange(LAYERS) * STEP_X, row(e)], axis=1)
        v.draw_polyline(pic, pts, colour)
        v.draw_points(pic, pts, colour, r=2, width=2)
    return pic


def listed(scales):
    return ", ".join(f"layer {l}: {scales[l - 1]:.2g}" for l in (1, 5, 10, 15, 20))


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
    """The training pictures of each class; after a submission, how much of the difference between
    pictures survives each layer of the handed-in network, and how it classified the test pictures."""
    names = [f"Class {k} · {GLYPHS[g]}" for k, g in enumerate(args["_glyph_of_class"])]
    if got is None:
        x, y = args["train_images"], args["train_labels"]
        per_class = int((y == 0).sum())
        panels = [panel(names[k], mosaic(x[y == k], [GREY] * (COLS * ROWS))) for k in range(10)]
        return [{"label": f"Training pictures: {COLS * ROWS} of the {per_class} of each class", "panels": panels}]

    x, y = args["_test_images"], args["_test_labels"]
    if not usable(got):
        w = np.asarray(got)
        what = f"shape {w.shape} instead of {(SIZE,)}" if w.shape != (SIZE,) else "NaN or infinity in them" if w.dtype.kind in "fiub" else f"type {w.dtype}"
        return [{"label": None, "panels": [v.text(f"weights with {what} cannot be drawn", "Your weights")]}]

    scores, scales = [], None
    for s in range(0, len(x), 100):
        z, first = forward(x[s:s + 100], got)
        scores.append(z)
        scales = scales or first  # the first 100 test pictures are enough for the plot
    pred = np.nan_to_num(np.concatenate(scores), nan=-np.inf).argmax(axis=1)
    curves, caption = [(scales, v.RED)], f"red, yours: {listed(scales)}"
    if expected is not None and usable(expected):  # absent where the reference cannot run
        ref_scales = forward(x[:100], expected)[1]
        curves.insert(0, (ref_scales, v.BLUE))
        caption += f" · blue, the reference's: {listed(ref_scales)}"
    rows = [{"label": "How much the pictures still differ after each layer of your network: the standard deviation of a layer's output (after its ReLU) "
                      f"across 100 test pictures, averaged over channels and positions. Left to right: layers 1 to {LAYERS}. Bottom to top: "
                      f"from 1e{LOW} to 1e{HIGH}, one grid line per factor of 10; the bright line is 1. A layer whose dot sits at the bottom says the same for every picture.",
             "panels": [panel("Spread across pictures, layer by layer", scale_plot(v, curves), caption)]}]

    panels = []
    for k in range(10):
        idx = np.flatnonzero(y == k)
        idx = np.concatenate([idx[pred[idx] != k], idx[pred[idx] == k]])[:COLS * ROWS]  # mistakes first
        right = int((pred[y == k] == k).sum())
        caption = f"{right} of {int((y == k).sum())} right"
        wrong = [int(p) for p in pred[idx] if p != k]
        if wrong:
            caption += "; the red ones were taken for class " + ", ".join(map(str, wrong))
        panels.append(panel(names[k], mosaic(x[idx], [v.GREEN if pred[i] == k else v.RED for i in idx]), caption))
    rows.append({"label": f"Hidden test pictures, mistakes first (green frame: right, red: wrong). Accuracy {(pred == y).mean():.1%}.", "panels": panels})
    return rows
