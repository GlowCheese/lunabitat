import numpy as np

NEED = 0.95  # accuracy


def check(expected, got, args):
    truth = args["_classes"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}", {"correct": 0, "total": len(truth), "need": NEED}
    correct = got.astype(np.int64) == truth
    score = {"correct": int(correct.sum()), "total": len(truth), "need": NEED}
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        return False, f"accuracy {correct.mean():.1%} (need {NEED:.0%}); e.g. image {i}: got {got[i]}, truth {truth[i]}", score
    return True, "", score
