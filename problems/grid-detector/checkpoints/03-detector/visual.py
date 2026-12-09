import importlib.util
from pathlib import Path

import numpy as np

GLYPHS = ("plus", "cross", "ring", "square", "triangle")
IOU = 0.5  # true and false positives are coloured at this threshold, the first of check.py
ZOOM = 3  # how much a picture is blown up
SHOWN = 4  # pictures drawn
TOP = 20  # detections drawn on a picture, at most
MISSED = (240, 200, 0)


def _check():
    spec = importlib.util.spec_from_file_location("grid_detector_train_check", Path(__file__).with_name("check.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def panel(title, image, caption=None):
    return {"title": title, "image": np.asarray(image), "text": None, "caption": caption}


def iou_matrix(a, b):
    w = np.clip(np.minimum(a[:, None, 2], b[None, :, 2]) - np.maximum(a[:, None, 0], b[None, :, 0]), 0, None)
    h = np.clip(np.minimum(a[:, None, 3], b[None, :, 3]) - np.maximum(a[:, None, 1], b[None, :, 1]), 0, None)
    inter = w * h
    area_a = np.clip(a[:, 2] - a[:, 0], 0, None) * np.clip(a[:, 3] - a[:, 1], 0, None)
    return inter / (area_a[:, None] + ((b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1]))[None, :] - inter)


def match(det, boxes, classes):
    """One picture, at IoU >= IOU, by the rule of check.py: `det` rows are class, score, x1, y1,
    x2, y2, best score first. Returns which detections are true positives and which glyphs are found."""
    hit, found = np.zeros(len(det), bool), np.zeros(len(boxes), bool)
    if len(det) and len(boxes):
        iou = np.where(det[:, :1] == classes[None, :], iou_matrix(det[:, 2:], boxes), -1.0)  # only its own class
        for i, row in enumerate(iou):
            candidates = np.where(found, -1.0, row)
            j = candidates.argmax()
            if candidates[j] >= IOU:
                found[j] = hit[i] = True
    return hit, found


def of_picture(det, k):
    """The detections of picture k as rows class, score, x1, y1, x2, y2, best score first."""
    rows = det[det[:, 0] == k, 1:]
    return rows[np.argsort(-rows[:, 1], kind="stable")]


def drawing(v, background, boxes, found, det, hit):
    """True boxes thick (green when found, yellow when missed), detections thin on top (blue: true
    positive, red: false positive). Box coordinates have pixel edges at whole numbers, the canvas
    pixel centres: hence the half pixel."""
    pic = v.rgb(background, ZOOM)
    v.draw_boxes(pic, boxes[found] - 0.5, v.GREEN, width=3)
    v.draw_boxes(pic, boxes[~found] - 0.5, MISSED, width=3)
    if det is not None:
        n = drawn(hit, len(boxes))
        v.draw_boxes(pic, det[:n][hit[:n]][:, 2:] - 0.5, v.BLUE)
        v.draw_boxes(pic, det[:n][~hit[:n]][:, 2:] - 0.5, v.RED)
    return pic


def drawn(hit, glyphs):
    """How many of a picture's detections are drawn, best score first: as many as it has glyphs,
    and on to its last true positive. A false positive that scores below all of that costs little
    and would only hide the picture."""
    last = int(np.flatnonzero(hit).max()) + 1 if hit.any() else 0
    return min(max(glyphs, last), len(hit), TOP)


def tally(det, hit, found):
    n = drawn(hit, len(found))
    false = [f"{GLYPHS[int(c)]} {s:.2f}" for c, s in det[:n][~hit[:n]][:4, :2]]
    more = f" and {int((~hit[:n]).sum()) - 4} more" if (~hit[:n]).sum() > 4 else ""
    text = f"{int(hit.sum())} found, {int((~found).sum())} missed, {int((~hit).sum())} false"
    if false:
        text += f"; drawn in red: {', '.join(false)}{more}"
    if len(det) > n:
        text += f"; {len(det) - n} more false with lower scores, not drawn"
    return text


def mistakes(det, hit, found):
    """Misses, plus the false ones among as many best-scoring detections as the picture has glyphs."""
    return int((~found).sum() + (~hit[:len(found)]).sum())


def table(check, args, mine, reference):
    truth = args["_test_boxes"].astype(np.float64), args["_test_classes"], args["_test_image"]
    cols = [("yours", check.class_ap(*truth, mine))] + ([("reference", check.class_ap(*truth, reference))] if reference is not None else [])
    head = f"{'':10}" + "".join(f"{name + ' @' + format(t, 'g'):>16}" for name, _ in cols for t in check.THRESHOLDS)
    lines = [head] + [f"{GLYPHS[c]:10}" + "".join(f"{ap[c, t]:16.3f}" for _, ap in cols for t in range(len(check.THRESHOLDS))) for c in range(len(GLYPHS))]
    lines.append(f"{'mAP':10}" + "".join(f"{ap[:, t].mean():16.3f}" for _, ap in cols for t in range(len(check.THRESHOLDS))))
    lines.append("score: " + ", ".join(f"{name} {ap.mean():.3f}" for name, ap in cols) + f" (need {check.NEED:g})")
    return "\n".join(lines)


def render(args, expected, got, v):
    """Before a submission: training and test pictures with their true boxes. After one: the AP
    of every class, and the test pictures with the most mistakes."""
    images, boxes, classes, image = args["test_images"], args["_test_boxes"].astype(np.float64), args["_test_classes"], args["_test_image"]

    def names(c):
        return ", ".join(GLYPHS[k] for k in c) or "no glyph"

    if got is None:
        rows = []
        for what, pictures, b, c, im in (("Training", args["train_images"], args["train_boxes"].astype(np.float64), args["train_classes"], args["train_image"]),
                                         ("Test", images, boxes, classes, image)):
            panels = [panel(f"{what} picture {k}", drawing(v, pictures[k], b[im == k], np.ones(int((im == k).sum()), bool), None, None), names(c[im == k]))
                      for k in range(SHOWN)]
            rows.append({"label": f"{what} pictures with the true boxes of their glyphs", "panels": panels})
        return rows

    check = _check()
    got = np.asarray(got)
    message = check.problem_with(got, len(images))
    if message:
        return [{"label": None, "panels": [v.text(message, "Your detections")]}]
    mine = got.astype(np.float64)
    reference = None  # absent where the reference cannot run
    if expected is not None and check.problem_with(np.asarray(expected), len(images)) is None:
        reference = np.asarray(expected, dtype=np.float64)

    rows = [{"label": "AP of every class at each IoU threshold, and their mean over the classes (mAP). The score is the mean of the mAPs.",
             "panels": [v.text(table(check, args, mine, reference), "Average precision")]}]
    per_picture = []
    for k in range(len(images)):
        det = of_picture(mine, k)
        hit, found = match(det, boxes[image == k], classes[image == k])
        per_picture.append((det, hit, found))
    worst = sorted(range(len(images)), key=lambda k: -mistakes(*per_picture[k]))[:SHOWN]
    for k in worst:
        det, hit, found = per_picture[k]
        b, c = boxes[image == k], classes[image == k]
        panels = [panel("Yours", drawing(v, images[k], b, found, det, hit), tally(det, hit, found))]
        if reference is not None:
            ref_det = of_picture(reference, k)
            ref_hit, ref_found = match(ref_det, b, c)
            panels.append(panel("The reference's", drawing(v, images[k], b, ref_found, ref_det, ref_hit), tally(ref_det, ref_hit, ref_found)))
        rows.append({"label": f"Test picture {k}: {names(c)}. Thick boxes are the truth (green: found, yellow: missed), thin ones detections "
                              f"(blue: true positive at IoU ≥ {IOU:g}, red: false positive).", "panels": panels})
    rows[1]["label"] = "The test pictures where you made the most mistakes. " + rows[1]["label"]
    return rows
