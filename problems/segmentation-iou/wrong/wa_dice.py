import numpy as np


def solve(pred, gt, num_classes):
    idx = gt.ravel().astype(np.int64) * num_classes + pred.ravel()
    m = np.bincount(idx, minlength=num_classes * num_classes).reshape(num_classes, num_classes)
    inter = np.diag(m).astype(float)
    union = m.sum(0) + m.sum(1) - inter
    return np.where(union > 0, 2 * inter / np.maximum(union + inter, 1), 1.0)
