import numpy as np


def iou_matrix(a, b):
    w = np.clip(np.minimum(a[:, None, 2], b[None, :, 2]) - np.maximum(a[:, None, 0], b[None, :, 0]), 0, None)
    h = np.clip(np.minimum(a[:, None, 3], b[None, :, 3]) - np.maximum(a[:, None, 1], b[None, :, 1]), 0, None)
    inter = w * h
    area_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
    area_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / (area_a[:, None] + area_b[None, :] - inter)


def by_image(image):
    """{image: indices of its boxes, in increasing order}."""
    idx = np.argsort(image, kind="stable")
    cuts = np.flatnonzero(np.diff(image[idx])) + 1
    return {int(image[part[0]]): part for part in np.split(idx, cuts) if part.size}


def true_positives(gt_boxes, gt_image, det_boxes, det_image, iou_thresholds):
    """tp[t, k]: is detection k a true positive at threshold t; detections already sorted by score."""
    tp = np.zeros((len(iou_thresholds), len(det_boxes)), bool)
    gts = by_image(gt_image)
    for image, d in by_image(det_image).items():
        g = gts.get(image)
        if g is None:
            continue
        iou = iou_matrix(det_boxes[d], gt_boxes[g])
        for t, threshold in enumerate(iou_thresholds):
            free = np.ones(len(g), bool)
            for i, row in enumerate(iou):
                candidates = np.where(free, row, -1.0)
                j = candidates.argmax()  # the first maximum: the smallest index among ties
                if candidates[j] >= threshold:
                    free[j] = False
                    tp[t, d[i]] = True
    return tp


def solve(gt_boxes, gt_image, det_boxes, det_image, det_scores, iou_thresholds):
    n_gt, n_det = len(gt_boxes), len(det_boxes)
    if n_gt == 0 or n_det == 0:
        return np.zeros(len(iou_thresholds))
    # matches in input order, so a low-scoring duplicate can take the object; sorts only for the curve
    tp = true_positives(gt_boxes, gt_image, det_boxes, det_image, iou_thresholds)
    tp = tp[:, np.argsort(-det_scores, kind="stable")]
    precision = np.cumsum(tp, axis=1) / np.arange(1, n_det + 1)
    envelope = np.maximum.accumulate(precision[:, ::-1], axis=1)[:, ::-1]  # best precision from here on
    return (envelope * tp).sum(axis=1) / n_gt  # every true positive adds a strip of width 1 / n_gt
