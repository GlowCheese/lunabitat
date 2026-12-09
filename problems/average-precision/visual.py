import importlib.util
from pathlib import Path

import numpy as np

SHOWN = 4  # images drawn
SIDE = 320


def _ref():
    spec = importlib.util.spec_from_file_location("average_precision_ref", Path(__file__).with_name("ref.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _scene(v, gt, det, hit, extent):
    """One image: ground truth in green, detections in blue (true positives) and red (false positives)."""
    s, m = SIDE / extent, 6
    pic = np.full((SIDE + 2 * m, SIDE + 2 * m, 3), 255, np.uint8)
    v.draw_boxes(pic, gt * s + m, v.GREEN, width=5)
    v.draw_boxes(pic, det[hit] * s + m, v.BLUE)
    v.draw_boxes(pic, det[~hit] * s + m, v.RED)  # last: a duplicate false positive shows over its true twin
    return pic


def _curve(v, tp, n_gt):
    """Precision against recall: the envelope in green, the raw zigzag in black over it."""
    m, side = 12, 240
    pic = np.full((side + 2 * m, side + 2 * m, 3), 255, np.uint8)

    def xy(r, p):
        return m + r * side, m + (1 - p) * side

    for a in (0.0, 0.5, 1.0):
        v.draw_line(pic, *xy(a, 0), *xy(a, 1), (225, 225, 225))
        v.draw_line(pic, *xy(0, a), *xy(1, a), (225, 225, 225))
    hits = np.cumsum(tp)
    precision = hits / np.arange(1, len(tp) + 1)
    recall = hits / n_gt
    envelope = np.maximum.accumulate(precision[::-1])[::-1]
    steps, left = [], 0.0
    for k in np.flatnonzero(tp)[:: max(1, int(tp.sum()) // 400)]:  # one step per true positive
        steps += [xy(left, envelope[k]), xy(recall[k], envelope[k])]
        left = recall[k]
    if steps:
        v.draw_polyline(pic, steps + [xy(left, 0)], v.GREEN, width=5)
    if len(tp) <= 400:
        raw = [xy(r, p) for r, p in zip(recall, precision)]
        v.draw_polyline(pic, raw, (40, 40, 40))
        v.draw_points(pic, raw, (40, 40, 40), r=2)
    return pic


def render(args, expected, got, v):
    """The first images with their boxes, then the precision-recall curve; both at the first threshold."""
    gt, gt_image = np.asarray(args["gt_boxes"], float).reshape(-1, 4), np.asarray(args["gt_image"])
    det, det_image = np.asarray(args["det_boxes"], float).reshape(-1, 4), np.asarray(args["det_image"])
    scores, thresholds = np.asarray(args["det_scores"], float), np.asarray(args["iou_thresholds"], float)

    order = np.argsort(-scores, kind="stable")
    tp = np.zeros(len(det), bool)  # along the ranking, at the first threshold, as the reference matches
    if len(gt) and len(det):
        tp = _ref().true_positives(gt, gt_image, det[order], det_image[order], thresholds[:1])[0]
    hit = np.zeros(len(det), bool)
    hit[order] = tp

    images = np.unique(np.concatenate([gt_image, det_image]))
    extent = max(1.0, float(np.vstack([gt, det, np.zeros((1, 4))])[:, 2:].max()))
    inputs = []
    for image in images[:SHOWN]:
        g, d = gt_image == image, det_image == image
        caption = f"objects: {g.sum()} (green); detections: {hit[d].sum()} true (blue), {(~hit[d]).sum()} false (red), at IoU ≥ {thresholds[0]:g}"
        inputs.append(v.image(_scene(v, gt[g], det[d], hit[d], extent), f"image {image}", caption))
    if len(images) > SHOWN:
        inputs[-1]["caption"] += f"; first {SHOWN} of {len(images)} images"
    inputs.append(v.text(np.column_stack([gt_image, gt]).astype(int), "gt: image, x1, y1, x2, y2", f"{len(gt)} boxes"))
    inputs.append(v.text(np.column_stack([det_image, scores, det]), "det: image, score, x1, y1, x2, y2", f"{len(det)} boxes"))
    inputs.append(v.text(thresholds, "iou_thresholds"))

    outputs = []
    if len(gt) and len(det):
        caption = f"at IoU ≥ {thresholds[0]:g}: precision after each detection (black), envelope (green); AP is the area under the green line"
        outputs.append(v.image(_curve(v, tp, len(gt)), "precision (up) against recall (right)", caption))
        if len(det) <= 15:  # one TP/FP column per threshold: matching is redone at each one
            tps = _ref().true_positives(gt, gt_image, det[order], det_image[order], thresholds)
            head = "              " + "".join(f"{t:<6g}" for t in thresholds)
            lines = [head] + [
                f"{k + 1:>2}. det {i:<2} score {scores[i]:<5g} image {det_image[i]:<3} " + "".join(f"{'TP' if tps[j][k] else 'FP':<6}" for j in range(len(thresholds)))
                for k, i in enumerate(order)
            ]
            outputs.append(v.text("\n".join(lines), "ranking: TP or FP at each IoU threshold"))
    outputs.append(v.text(expected, "Expected"))
    if got is not None:
        outputs.append(v.text(got, "Yours"))
    return [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]
