# Boxes returned as centre and size (cx, cy, w, h) instead of corners (x1, y1, x2, y2).
# NMS still works on corners, so only the output is wrong.
import numpy as np

STRIDE, ANCHOR = 8, 24.0
KEEP = 0.01  # cells scoring less are dropped. A low bar: AP ranks the detections itself, and a doubtful one can only come late
NMS_IOU = 0.5


def sigmoid(t):
    return 1 / (1 + np.exp(-t))


def nms(boxes, scores, threshold):
    """Greedy non-maximum suppression, as in `nms`: the indices kept, best first."""
    order = np.argsort(-scores, kind="stable")
    keep = []
    while order.size:
        i = order[0]
        keep.append(i)
        rest = order[1:]
        b, o = boxes[i], boxes[rest]
        w = np.clip(np.minimum(b[2], o[:, 2]) - np.maximum(b[0], o[:, 0]), 0, None)
        h = np.clip(np.minimum(b[3], o[:, 3]) - np.maximum(b[1], o[:, 1]), 0, None)
        inter = w * h
        iou = inter / ((b[2] - b[0]) * (b[3] - b[1]) + (o[:, 2] - o[:, 0]) * (o[:, 3] - o[:, 1]) - inter)
        order = rest[iou <= threshold]
    return np.array(keep, dtype=np.int64)


def solve(raw):
    raw = raw.astype(np.float64)
    m, _, s, _ = raw.shape
    col, row = np.arange(s)[None, None, :], np.arange(s)[None, :, None]  # j and i of every cell
    cx = STRIDE * (col + sigmoid(raw[:, 1]))  # the centre, inside the cell that reports it
    cy = STRIDE * (row + sigmoid(raw[:, 2]))
    w, h = ANCHOR * np.exp(raw[:, 3]), ANCHOR * np.exp(raw[:, 4])
    z = raw[:, 5:] - raw[:, 5:].max(axis=1, keepdims=True)
    p = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
    cls = p.argmax(axis=1)
    score = sigmoid(raw[:, 0]) * p.max(axis=1)
    boxes = np.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], axis=-1)  # (m, s, s, 4)

    rows = []
    for k in range(m):
        cells = score[k] >= KEEP  # first the cut-off: NMS then compares a handful of boxes, not 144
        sc, c, b = score[k][cells], cls[k][cells], boxes[k][cells]
        for one in np.unique(c):  # boxes of different classes do not suppress each other
            of = np.flatnonzero(c == one)
            kept = of[nms(b[of], sc[of], NMS_IOU)]
            xyxy = b[kept]
            cxcywh = np.column_stack([(xyxy[:, 0] + xyxy[:, 2]) / 2, (xyxy[:, 1] + xyxy[:, 3]) / 2, xyxy[:, 2] - xyxy[:, 0], xyxy[:, 3] - xyxy[:, 1]])
            rows.append(np.column_stack([np.full(len(kept), k), c[kept], sc[kept], cxcywh]))
    return np.concatenate(rows) if rows else np.zeros((0, 7))
