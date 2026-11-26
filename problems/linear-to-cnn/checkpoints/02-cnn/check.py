import numpy as np

NEED = 0.97  # accuracy on the test images


def check(expected, got, args):
    truth = args["_test_labels"]
    score = {"correct": 0, "total": len(truth), "need": NEED}
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}", score
    if got.dtype.kind not in "fiub":
        return False, f"wrong type: expected class ids, got {got.dtype}", score
    correct = got == truth
    score["correct"] = int(correct.sum())
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        return False, f"accuracy {correct.mean():.1%} (need {NEED:.0%}); e.g. test image {i}: you say class {got[i]}, it is class {truth[i]}", score
    return True, "", score
