import importlib.util
from pathlib import Path

import numpy as np

ZOOM = 2
GREY = (90, 90, 90)
SHOWN = 6  # test pictures per class on the result page


def judge_network():
    """check.py owns the judge's network: the result page runs the hand-in through the same code."""
    spec = importlib.util.spec_from_file_location("check_transfer_learning_2", Path(__file__).resolve().parent / "check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


def render(args, expected, got, v):
    """The training pictures of each class; after a submission, how the handed-in network
    classifies the hidden test pictures, beside what the backbone gets when it is left as it came."""
    x, y = args["train_images"], args["train_labels"]
    ways = int(y.max()) + 1
    if got is None:
        panels = [panel(f"Class {k}", strip(x[y == k], [GREY] * int((y == k).sum()))) for k in range(ways)]
        return [{"label": f"The training pictures: all {int((y == 0).sum())} of each class", "panels": panels}]

    xt, yt, frozen = args["_test_images"], args["_test_labels"], args["_frozen_pred"]
    judge = judge_network()
    trouble = judge.problem_with(np.asarray(got))
    if trouble:
        return [{"label": None, "panels": [v.text(trouble, "Your network")]}]
    pred = judge.predict(xt, np.asarray(got))
    panels = []
    for k in range(ways):
        idx = np.flatnonzero(yt == k)
        idx = np.concatenate([idx[pred[idx] != k], idx[pred[idx] == k]])[:SHOWN]  # mistakes first
        mine, theirs, n = int((pred[yt == k] == k).sum()), int((frozen[yt == k] == k).sum()), int((yt == k).sum())
        caption = f"{mine} of {n} right (frozen backbone: {theirs})"
        wrong = [str(int(p)) for p in pred[idx] if p != k]
        if wrong:
            caption += "; the red ones were taken for class " + ", ".join(wrong)
        panels.append(panel(f"Class {k}", strip(xt[idx], [v.GREEN if pred[i] == k else v.RED for i in idx]), caption))
    won = np.flatnonzero((pred == yt) & (frozen != yt))
    lost = np.flatnonzero((pred != yt) & (frozen == yt))
    rows = [{"label": f"Hidden test pictures, mistakes first (green frame: right, red: wrong). Your network: {(pred == yt).mean():.1%}. "
                      f"The backbone as it came, with one linear layer fitted to its features: {(frozen == yt).mean():.1%}.", "panels": panels}]
    compare = []
    if len(won):
        compare.append(panel(f"Yours right, the frozen backbone wrong: {len(won)} pictures", strip(xt[won[:10]], [v.GREEN] * len(won[:10])),
                             "taken by the frozen backbone for class " + ", ".join(str(int(c)) for c in frozen[won[:10]])))
    if len(lost):
        compare.append(panel(f"Yours wrong, the frozen backbone right: {len(lost)} pictures", strip(xt[lost[:10]], [v.RED] * len(lost[:10])),
                             "taken by your network for class " + ", ".join(str(int(c)) for c in pred[lost[:10]])))
    if compare:
        rows.append({"label": "Where you and the frozen backbone disagree: the first ten test pictures of each kind.", "panels": compare})
    return rows
