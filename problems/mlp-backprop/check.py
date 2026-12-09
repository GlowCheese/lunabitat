import numpy as np

NEED = 0.97  # accuracy on the hidden test points


def check(expected, got, args):
    points, truth = args["_test_points"], args["_test_labels"]
    h, c = int(args["hidden"]), int(args["classes"])
    size = 2 * h + h + h * c + c
    score = {"correct": 0, "total": len(points), "need": NEED}
    if got.shape != (size,):
        return False, f"wrong shape: expected {(size,)} (W1, b1, W2, b2 flattened and joined: {2 * h} + {h} + {h * c} + {c} numbers), got {got.shape}", score
    if got.dtype.kind not in "fiub":
        return False, f"wrong type: expected real numbers, got {got.dtype}", score
    w = got.astype(np.float64)
    if not np.isfinite(w).all():
        return False, "the weights contain NaN or infinity", score
    w1, b1 = w[:2 * h].reshape(2, h), w[2 * h:3 * h]
    w2, b2 = w[3 * h:3 * h + h * c].reshape(h, c), w[3 * h + h * c:]
    with np.errstate(all="ignore"):  # finite but huge weights may still overflow here
        z = np.maximum(points @ w1 + b1, 0) @ w2 + b2
    pred = np.nan_to_num(z).argmax(axis=1)
    correct = pred == truth
    score["correct"] = int(correct.sum())
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        x, y = points[i]
        return False, f"accuracy {correct.mean():.1%} (need {NEED:.0%}); e.g. test point {i} at ({x:.3f}, {y:.3f}): your network says class {pred[i]}, it is class {truth[i]}", score
    return True, "", score
