import numpy as np


def solve(y_true, y_pred, num_classes):
    idx = y_pred.astype(np.int64) * num_classes + y_true
    return np.bincount(idx, minlength=num_classes * num_classes).reshape(num_classes, num_classes)
