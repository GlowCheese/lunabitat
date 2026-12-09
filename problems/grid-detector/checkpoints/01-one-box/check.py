import numpy as np

NEED = 0.6  # share of the test pictures with the right class and a box of IoU >= IOU
IOU = 0.5
CLASSES = 5
GLYPHS = ("plus", "cross", "ring", "square", "triangle")


def iou_pairs(a, b):
    """IoU of a[k] with b[k]; an empty or inside-out box of `a` has no area and overlaps nothing."""
    w = np.clip(np.minimum(a[:, 2], b[:, 2]) - np.maximum(a[:, 0], b[:, 0]), 0, None)
    h = np.clip(np.minimum(a[:, 3], b[:, 3]) - np.maximum(a[:, 1], b[:, 1]), 0, None)
    inter = w * h
    area_a = np.clip(a[:, 2] - a[:, 0], 0, None) * np.clip(a[:, 3] - a[:, 1], 0, None)
    return inter / (area_a + (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1]) - inter)


def problem_with(got, pictures):
    """Why `got` is not one class and one box per picture, or None when it is."""
    if got.shape != (pictures, 5):
        return f"wrong shape: expected {(pictures, 5)}, one row per test picture (class, x1, y1, x2, y2), got {got.shape}"
    if got.dtype.kind not in "fiu":
        return f"wrong type: expected real numbers, got {got.dtype}"
    if not np.isfinite(got.astype(np.float64)).all():
        return "the answer contains NaN or infinity"
    return None


def check(expected, got, args):
    boxes, classes = args["_test_boxes"].astype(np.float64), args["_test_classes"]
    score = {"correct": 0, "total": len(boxes), "need": NEED}
    message = problem_with(got, len(boxes))
    if message:
        return False, message, score
    got = got.astype(np.float64)
    iou = iou_pairs(got[:, 1:], boxes)
    same = got[:, 0] == classes
    right = same & (iou >= IOU)
    score["correct"] = int(right.sum())
    if right.mean() < NEED:
        i = int(np.argmin(right))
        return False, (f"{right.mean():.1%} of the pictures right (need {NEED:.0%}): the class is right in {same.mean():.1%}, the box has IoU ≥ {IOU:g} in {(iou >= IOU).mean():.1%}; "
                       f"e.g. test picture {i}: you say class {got[i, 0]:g} with IoU {iou[i]:.2f}, it is class {classes[i]} ({GLYPHS[classes[i]]})"), score
    return True, "", score
