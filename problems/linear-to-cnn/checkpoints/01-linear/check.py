import numpy as np

NEED = 0.95  # accuracy on the hidden test images


def check(expected, got, args):
    images, truth = args["_test_images"], args["_test_labels"]
    m, d = len(images), images[0].size
    score = {"correct": 0, "total": m, "need": NEED}
    if got.shape != (d + 1, 10):
        return False, f"wrong shape: expected {(d + 1, 10)} (D weight rows, then the bias row), got {got.shape}", score
    if got.dtype.kind not in "fiub":
        return False, f"wrong type: expected real numbers, got {got.dtype}", score
    w = got.astype(np.float64)
    if not np.isfinite(w).all():
        return False, "the weights contain NaN or infinity", score
    pred = ((images.reshape(m, d) / 255.0) @ w[:d] + w[d]).argmax(axis=1)
    correct = pred == truth
    score["correct"] = int(correct.sum())
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        return False, f"accuracy {correct.mean():.1%} (need {NEED:.0%}); e.g. test image {i}: your weights say class {pred[i]}, it is class {truth[i]}", score
    return True, "", score
