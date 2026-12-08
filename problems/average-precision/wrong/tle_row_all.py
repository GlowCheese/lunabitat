# per detection: an IoU row against all G objects (no grouping), masked by image and taken
import numpy as np

def solve(gt_boxes, gt_image, det_boxes, det_image, det_scores, iou_thresholds):
    G, D, T = len(gt_boxes), len(det_boxes), len(iou_thresholds)
    if G == 0 or D == 0: return np.zeros(T)
    order = np.argsort(-det_scores, kind="stable")
    taken = np.zeros((T, G), bool)
    tp = np.zeros((T, D), bool)
    areas = (gt_boxes[:,2]-gt_boxes[:,0])*(gt_boxes[:,3]-gt_boxes[:,1])
    for k, i in enumerate(order):
        b = det_boxes[i]
        w = np.clip(np.minimum(b[2], gt_boxes[:,2]) - np.maximum(b[0], gt_boxes[:,0]), 0, None)
        h = np.clip(np.minimum(b[3], gt_boxes[:,3]) - np.maximum(b[1], gt_boxes[:,1]), 0, None)
        inter = w*h
        iou = inter / ((b[2]-b[0])*(b[3]-b[1]) + areas - inter)
        same = gt_image == det_image[i]
        for t in range(T):
            c = np.where(same & ~taken[t], iou, -1.0)
            j = c.argmax()
            if c[j] >= iou_thresholds[t]:
                taken[t, j] = True; tp[t, k] = True
    prec = np.cumsum(tp, 1) / np.arange(1, D+1)
    env = np.maximum.accumulate(prec[:, ::-1], 1)[:, ::-1]
    return (env*tp).sum(1)/G
