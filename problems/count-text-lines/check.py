import numpy as np


def check(expected, got, args):
    truth = args["_counts"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}"
    correct = got.astype(np.int64) == truth
    if correct.mean() < 0.95:
        i = int(np.argmin(correct))
        return False, f"exact on {correct.sum()}/{len(truth)} pages (need 95%); e.g. page {i}: counted {got[i]}, there are {truth[i]}"
    return True, ""
