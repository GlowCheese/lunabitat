import numpy as np


def solve(y_true, y_pred, num_classes):
    idx = y_true.astype(np.int64) * num_classes + y_pred
    return np.bincount(idx, minlength=num_classes * num_classes).reshape(num_classes, num_classes)
