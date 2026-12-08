import importlib.util
from pathlib import Path

import numpy as np

GLYPHS = ("plus", "cross", "ring", "square", "triangle")
ZOOM = 3  # how much a picture is blown up
SHOWN = 4  # pictures drawn per row
RIGHT = (240, 200, 0)  # your box on a picture that counts


def _check():
    spec = importlib.util.spec_from_file_location("grid_detector_one_box_check", Path(__file__).with_name("check.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def panel(title, image, caption=None):
    return {"title": title, "image": np.asarray(image), "text": None, "caption": caption}


def drawing(v, picture, truth, boxes):
    """The true box thick and green, then every (box, colour) thin on top. Box coordinates have
    pixel edges at whole numbers, the canvas pixel centres: hence the half pixel."""
    pic = v.rgb(picture, ZOOM)
    v.draw_boxes(pic, truth - 0.5, v.GREEN, width=3)
    for box, colour in boxes:
        v.draw_boxes(pic, np.asarray(box, dtype=np.float64) - 0.5, colour)
    return pic


def name(c):
    return GLYPHS[int(c)] if c == int(c) and 0 <= c < len(GLYPHS) else f"class {c:g}"


def summary(check, answer, boxes, classes):
    iou = check.iou_pairs(answer[:, 1:], boxes)
    same = answer[:, 0] == classes
    right = same & (iou >= check.IOU)
    small = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1]) < np.median((boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1]))
    text = (f"right {right.mean():.1%} · class right {same.mean():.1%} · IoU ≥ 0.5 {(iou >= 0.5).mean():.1%} · IoU ≥ 0.75 {(iou >= 0.75).mean():.1%} · "
            f"median IoU {np.median(iou):.2f} · IoU ≥ 0.5 on the smaller half of the glyphs {(iou[small] >= 0.5).mean():.1%}, on the larger half {(iou[~small] >= 0.5).mean():.1%}")
    return iou, right, text


def render(args, expected, got, v):
    """Before a submission: training and test pictures with their true boxes. After one: how many
    pictures are right and why not the others, then your worst boxes, some around the bar, and your median."""
    images, boxes, classes = args["test_images"], args["_test_boxes"].astype(np.float64), args["_test_classes"]
    if got is None:
        rows = []
        for what, pictures, b, c in (("Training", args["train_images"], args["train_boxes"].astype(np.float64), args["train_classes"]), ("Test", images, boxes, classes)):
            panels = [panel(f"{what} picture {k}", drawing(v, pictures[k], b[k], []), f"class {c[k]} ({GLYPHS[c[k]]}), box " + ", ".join(f"{x:.1f}" for x in b[k]))
                      for k in range(SHOWN)]
            rows.append({"label": f"{what} pictures with the true box of their glyph", "panels": panels})
        return rows

    check = _check()
    got = np.asarray(got)
    message = check.problem_with(got, len(images))
    if message:
        return [{"label": None, "panels": [v.text(message, "Your answer")]}]
    mine = got.astype(np.float64)
    iou, right, text = summary(check, mine, boxes, classes)
    lines = ["yours:      " + text]
    reference = None  # absent where the reference cannot run
    if expected is not None and check.problem_with(np.asarray(expected), len(images)) is None:
        reference = np.asarray(expected, dtype=np.float64)
        ref_iou, _, ref_text = summary(check, reference, boxes, classes)
        lines.append("reference:  " + ref_text)
    rows = [{"label": f"A picture is right when its class is right and its box has IoU ≥ {check.IOU:g} with the true box.",
             "panels": [v.text("\n".join(lines), "All test pictures")]}]

    order = np.argsort(iou - (mine[:, 0] != classes), kind="stable")  # a wrong class counts as worse than any box
    at_bar = np.argsort(np.abs(iou - check.IOU), kind="stable")
    middle = order[len(order) // 2:]
    for label, picked in (("Your worst pictures", order[:SHOWN]), (f"Pictures where your box is nearest to IoU {check.IOU:g}", at_bar[:SHOWN]), ("Your median pictures", middle[:SHOWN])):
        panels = []
        for k in picked:
            marks = ([(reference[k, 1:], v.BLUE)] if reference is not None else []) + [(mine[k, 1:], RIGHT if right[k] else v.RED)]
            caption = f"it is a {GLYPHS[classes[k]]}; you say {name(mine[k, 0])}, IoU {iou[k]:.2f}" + (f" · reference {name(reference[k, 0])}, IoU {ref_iou[k]:.2f}" if reference is not None else "")
            panels.append(panel(f"Test picture {k}", drawing(v, images[k], boxes[k], marks), caption))
        rows.append({"label": label + ". Thick green: the true box. Thin: yours (yellow when the picture is right, red when not)"
                              + (" and the reference's (blue)." if reference is not None else "."), "panels": panels})
    return rows
