import numpy as np

NEED = 0.85  # the mean of mAP at the IoU thresholds below
THRESHOLDS = (0.5, 0.75)
CLASSES = 5
MOST = 100  # detections per picture, at most
GLYPHS = ("plus", "cross", "ring", "square", "triangle")


def iou_matrix(a, b):
    """IoU of every box of `a` (detections; an empty or inside-out box has no area) with every box of `b`."""
    w = np.clip(np.minimum(a[:, None, 2], b[None, :, 2]) - np.maximum(a[:, None, 0], b[None, :, 0]), 0, None)
    h = np.clip(np.minimum(a[:, None, 3], b[None, :, 3]) - np.maximum(a[:, None, 1], b[None, :, 1]), 0, None)
    inter = w * h
    area_a = np.clip(a[:, 2] - a[:, 0], 0, None) * np.clip(a[:, 3] - a[:, 1], 0, None)
    area_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / (area_a[:, None] + area_b[None, :] - inter)


def by_image(image):
    """{image: indices of its boxes, in increasing order}."""
    idx = np.argsort(image, kind="stable")
    cuts = np.flatnonzero(np.diff(image[idx])) + 1
    return {int(image[part[0]]): part for part in np.split(idx, cuts) if part.size}


def true_positives(gt_boxes, gt_image, det_boxes, det_image, thresholds):
    """tp[t, k]: is detection k a true positive at threshold t; detections already sorted by score.
    The matching rule of `average-precision`: down the ranking, a detection takes the free object
    of its own picture with the highest IoU (ties: the smallest index) when that IoU is >= t."""
    tp = np.zeros((len(thresholds), len(det_boxes)), bool)
    gts = by_image(gt_image)
    for image, d in by_image(det_image).items():
        g = gts.get(image)
        if g is None:
            continue
        iou = iou_matrix(det_boxes[d], gt_boxes[g])
        for t, threshold in enumerate(thresholds):
            free = np.ones(len(g), bool)
            for i, row in enumerate(iou):
                candidates = np.where(free, row, -1.0)
                j = candidates.argmax()
                if candidates[j] >= threshold:
                    free[j] = False
                    tp[t, d[i]] = True
    return tp


def average_precision(gt_boxes, gt_image, det_boxes, det_image, det_scores, thresholds):
    """AP of one class at each threshold, by all-point interpolation, as in `average-precision`."""
    n_gt, n_det = len(gt_boxes), len(det_boxes)
    if n_gt == 0 or n_det == 0:
        return np.zeros(len(thresholds))
    order = np.argsort(-det_scores, kind="stable")  # equal scores keep their row order
    tp = true_positives(gt_boxes, gt_image, det_boxes[order], det_image[order], thresholds)
    precision = np.cumsum(tp, axis=1) / np.arange(1, n_det + 1)
    envelope = np.maximum.accumulate(precision[:, ::-1], axis=1)[:, ::-1]  # best precision from here on
    return (envelope * tp).sum(axis=1) / n_gt  # every true positive adds a strip of width 1 / n_gt


def class_ap(gt_boxes, gt_classes, gt_image, det, thresholds=THRESHOLDS):
    """ap[c, t] for detections (K, 7): picture, class, score, x1, y1, x2, y2."""
    ap = np.zeros((CLASSES, len(thresholds)))
    for c in range(CLASSES):
        g, d = gt_classes == c, det[:, 1] == c
        ap[c] = average_precision(gt_boxes[g], gt_image[g], det[d, 3:], det[d, 0].astype(np.int64), det[d, 2], thresholds)
    return ap


def problem_with(got, pictures):
    """Why `got` is not a list of detections for `pictures` pictures, or None when it is one."""
    if got.ndim != 2 or got.shape[1] != 7:
        return f"wrong shape: expected (K, 7), one row per detection (picture, class, score, x1, y1, x2, y2), got {got.shape}"
    if got.dtype.kind not in "fiu":
        return f"wrong type: expected real numbers, got {got.dtype}"
    det = got.astype(np.float64)
    if not np.isfinite(det).all():
        return "the detections contain NaN or infinity"
    for column, name, limit in ((0, "picture index", pictures), (1, "class", CLASSES)):
        bad = np.flatnonzero((det[:, column] != np.round(det[:, column])) | (det[:, column] < 0) | (det[:, column] >= limit))
        if bad.size:
            return f"row {bad[0]}: the {name} is {det[bad[0], column]:g}, expected a whole number from 0 to {limit - 1}"
    counts = np.bincount(det[:, 0].astype(np.int64), minlength=pictures)
    if counts.max(initial=0) > MOST:
        return f"picture {counts.argmax()} has {counts.max()} detections, and {MOST} is the most a picture may have"
    return None


def grade(got, boxes, classes, image, pictures, need=NEED, thresholds=THRESHOLDS):
    score = {"correct": 0, "total": 1000, "need": need}
    message = problem_with(got, pictures)
    if message:
        return False, message, score
    ap = class_ap(boxes.astype(np.float64), classes, image, got.astype(np.float64), thresholds)
    per_threshold = ap.mean(axis=0)
    value = float(per_threshold.mean())
    score["correct"] = int(np.floor(value * 1000 + 1e-9))  # mAP in thousandths, never rounded up over the bar
    if value < need:
        worst = int(ap[:, 0].argmin())
        parts = ", ".join(f"{m:.3f} at IoU {t:g}" for t, m in zip(thresholds, per_threshold))
        return False, (f"mAP {value:.3f} (need {need:g}): {parts}; {len(got)} detections for {len(boxes)} glyphs; "
                       f"the weakest class at IoU {thresholds[0]:g} is {worst} ({GLYPHS[worst]}), AP {ap[worst, 0]:.3f}"), score
    return True, "", score


def check(expected, got, args):
    return grade(got, args["_test_boxes"], args["_test_classes"], args["_test_image"], len(args["test_images"]))
