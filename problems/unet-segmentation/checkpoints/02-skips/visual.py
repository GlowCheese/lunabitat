import numpy as np

# 01-encoder-decoder/visual.py with two more classes. Change both.
CLASSES = ["background", "disc", "square", "star", "wire", "speck"]
COLOURS = np.array([(0, 0, 0), (70, 120, 240), (150, 220, 60), (235, 70, 215), (60, 230, 220), (250, 160, 40)], np.uint8)
COLOUR_NAMES = ["black", "blue", "green", "pink", "cyan", "orange"]
ZOOM = 3
SHOWN = 6  # training scenes on the statement
WORST = 4  # test scenes drawn after a submission: those with the most wrong pixels


def big(img):
    return np.ascontiguousarray(img.repeat(ZOOM, 0).repeat(ZOOM, 1))


def grey(img):
    return big(np.repeat(img[..., None], 3, axis=2))


def colours(mask):
    return big(COLOURS[np.clip(mask.astype(np.int64), 0, len(COLOURS) - 1)])


def panel(title, image, caption=None):
    return {"title": title, "image": image, "text": None, "caption": caption}


def near_boundary(truth):
    """Pixels with a 4-neighbour of another class: the two rows of pixels along every outline."""
    b = np.zeros(truth.shape, bool)
    for axis in (-2, -1):
        a, c = np.swapaxes(truth, axis, -1), np.swapaxes(b, axis, -1)  # c is a view of b
        change = a[..., 1:] != a[..., :-1]
        c[..., 1:] |= change
        c[..., :-1] |= change
    return b


def ious(pred, truth, k):
    cm = np.bincount(truth.ravel().astype(np.int64) * k + pred.ravel().astype(np.int64), minlength=k * k).reshape(k, k)
    inter = np.diag(cm)
    union = cm.sum(axis=0) + cm.sum(axis=1) - inter
    return np.where(union > 0, inter / np.maximum(union, 1), 1.0)


def mistakes(image, wrong, edge):
    """The scene, dimmed, with the wrong pixels on top: red along an outline, yellow anywhere else."""
    out = np.repeat((image // 3 + 30)[..., None], 3, axis=2).astype(np.uint8)
    out[wrong & edge] = (230, 50, 50)
    out[wrong & ~edge] = (245, 210, 30)
    return big(out)


def render(args, expected, got, v):
    """Training scenes with their masks; after a submission, the test scenes you got most wrong."""
    k = len(CLASSES)
    legend = ", ".join(f"{COLOUR_NAMES[c]}: {CLASSES[c]}" for c in range(k))
    if got is None:
        x, y = args["train_images"], args["train_masks"]
        panels = [panel(f"Scene {i}", np.concatenate([grey(x[i]), colours(y[i])], axis=1)) for i in range(SHOWN)]
        return [{"label": f"Training scenes with their masks, {SHOWN} of the {len(x)}. Mask colours: {legend}.", "panels": panels}]

    x, truth = args["test_images"], args["_test_masks"]
    pred = np.asarray(got)
    if pred.shape != truth.shape or pred.dtype.kind not in "iub" or (pred.size and (pred.min() < 0 or pred.max() >= k)):
        what = f"{pred.dtype} of shape {pred.shape}" + (f", values {pred.min()} to {pred.max()}" if pred.dtype.kind in "iu" and pred.size else "")
        return [{"label": None, "panels": [v.text(f"expected class ids 0..{k - 1} of shape {truth.shape}, got {what}", "Your masks")]}]
    ref = None if expected is None or np.shape(expected) != truth.shape else np.asarray(expected)

    edge = near_boundary(truth)
    wrong = pred != truth
    table = "class        yours" + ("   reference" if ref is not None else "") + "\n"
    mine, theirs = ious(pred, truth, k), (ious(ref, truth, k) if ref is not None else None)
    for c in range(k):
        table += f"{CLASSES[c]:<12} {mine[c]:.3f}" + (f"   {theirs[c]:.3f}" if ref is not None else "") + "\n"
    table += f"{'mean IoU':<12} {mine.mean():.3f}" + (f"   {theirs.mean():.3f}" if ref is not None else "")
    n_wrong = int(wrong.sum())
    where = (f"{n_wrong} of {wrong.size} pixels are wrong ({n_wrong / wrong.size:.1%}); {(wrong & edge).sum() / max(n_wrong, 1):.0%} of them lie along an outline, "
             f"where {edge.mean():.0%} of all pixels are.")
    rows = [{"label": "IoU per class over the test scenes of this test", "panels": [v.text(table, "IoU", where)]}]

    order = np.argsort(-wrong.reshape(len(wrong), -1).sum(axis=1), kind="stable")[:WORST]
    for i in order:
        panels = [panel("Scene", grey(x[i])), panel("True mask", colours(truth[i]))]
        if ref is not None:
            panels.append(panel("Reference", colours(ref[i]), f"{int((ref[i] != truth[i]).sum())} pixels wrong"))
        panels.append(panel("Yours", colours(pred[i]), f"{int(wrong[i].sum())} pixels wrong"))
        panels.append(panel("Your mistakes", mistakes(x[i], wrong[i], edge[i]), "red: along an outline; yellow: elsewhere"))
        rows.append({"label": f"Test scene {i}, one of the {WORST} you got most wrong. Mask colours: {legend}.", "panels": panels})
    return rows
