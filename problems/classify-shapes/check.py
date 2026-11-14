import numpy as np


def check(expected, got, args):
    truth = args["_classes"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}"
    correct = got.astype(np.int64) == truth
    if correct.mean() < 0.95:
        i = int(np.argmin(correct))
        return False, f"accuracy {correct.mean():.1%} (need 95%); e.g. image {i}: got {got[i]}, truth {truth[i]}"
    return True, ""
