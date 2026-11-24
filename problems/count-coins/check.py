import numpy as np

NEED = 0.95  # share of images counted exactly


def check(expected, got, args):
    truth = args["_counts"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}", {"correct": 0, "total": len(truth), "need": NEED}
    correct = got.astype(np.int64) == truth
    score = {"correct": int(correct.sum()), "total": len(truth), "need": NEED}
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        return False, f"exact on {correct.sum()}/{len(truth)} images ({correct.mean():.0%}, need {NEED:.0%}); e.g. image {i}: counted {got[i]}, there are {truth[i]}", score
    return True, "", score
