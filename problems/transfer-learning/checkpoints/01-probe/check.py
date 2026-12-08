import numpy as np

NEED = 0.93  # accuracy on the hidden test pictures
FEATURES, WAYS = 128, 20


def check(expected, got, args):
    # gen.py ran the backbone on the hidden test pictures: _test_features is f(image) for each.
    f, truth = args["_test_features"], args["_test_labels"]
    score = {"correct": 0, "total": len(truth), "need": NEED}
    if got.shape != (FEATURES + 1, WAYS):
        return False, f"wrong shape: expected {(FEATURES + 1, WAYS)} ({FEATURES} rows of W, then the row c), got {got.shape}", score
    if got.dtype.kind not in "fiub":
        return False, f"wrong type: expected real numbers, got {got.dtype}", score
    w = got.astype(np.float64)
    if not np.isfinite(w).all():
        return False, "the weights contain NaN or infinity", score
    pred = (f.astype(np.float64) @ w[:FEATURES] + w[FEATURES]).argmax(axis=1)
    correct = pred == truth
    score["correct"] = int(correct.sum())
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        return False, f"accuracy {correct.mean():.1%} (need {NEED:.0%}); e.g. test picture {i}: your layer says class {pred[i]}, it is class {truth[i]}", score
    return True, "", score
