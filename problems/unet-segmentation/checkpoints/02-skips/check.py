import numpy as np

CLASSES = ["background", "disc", "square", "star", "wire", "speck"]
NEED = 0.96  # mean IoU over the classes, on the test scenes
POINTS = 1000  # the judge's score counts things that are right: a mean IoU of 0.934 is 934 points of 1000


def check(expected, got, args):
    truth = args["_test_masks"]
    k = len(CLASSES)
    score = {"correct": 0, "total": POINTS, "need": NEED}
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape} (one class id per pixel of every test scene), got {got.shape}", score
    if got.dtype.kind not in "iub":
        return False, f"wrong type: expected integer class ids, got {got.dtype}", score
    if got.min() < 0 or got.max() >= k:
        return False, f"class ids must be 0..{k - 1}, got values from {got.min()} to {got.max()}", score
    cm = np.bincount(truth.ravel().astype(np.int64) * k + got.ravel().astype(np.int64), minlength=k * k).reshape(k, k)
    inter = np.diag(cm)
    union = cm.sum(axis=0) + cm.sum(axis=1) - inter
    iou = np.where(union > 0, inter / np.maximum(union, 1), 1.0)  # a class in neither map has nothing to get wrong
    miou = float(iou.mean())
    score["correct"] = int(miou * POINTS)
    if miou < NEED:
        per_class = ", ".join(f"{name} {v:.3f}" for name, v in zip(CLASSES, iou))
        return False, f"mean IoU {miou:.3f} (need {NEED:.2f}); per class: {per_class}", score
    return True, "", score
