import numpy as np


def iou(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    inter = w * h
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def solve(gt_boxes, gt_image, det_boxes, det_image, det_scores, iou_thresholds):
    n_gt, n_det = len(gt_boxes), len(det_boxes)
    if n_gt == 0 or n_det == 0:
        return np.zeros(len(iou_thresholds))
    order = np.argsort(-det_scores, kind="stable").tolist()
    gt, gt_img = gt_boxes.tolist(), gt_image.tolist()
    det, det_img = det_boxes.tolist(), det_image.tolist()
    out = []
    for threshold in iou_thresholds:
        free = [True] * n_gt
        ap, hits = 0.0, 0
        precision = []
        for k, i in enumerate(order):
            best_iou, best_j = -1.0, -1
            for j in range(n_gt):  # every ground-truth box of the whole set, for every detection
                if free[j] and gt_img[j] == det_img[i]:
                    v = iou(det[i], gt[j])
                    if v > best_iou:
                        best_iou, best_j = v, j
            hit = best_iou >= threshold
            if hit:
                free[best_j] = False
                hits += 1
            precision.append((hits / (k + 1), hit))
        envelope = 0.0
        for p, hit in reversed(precision):
            envelope = max(envelope, p)
            if hit:
                ap += envelope
        out.append(ap / n_gt)
    return np.array(out)
