import numpy as np

NEED = 0.80  # share of the judged pixels that must be within TOLERANCE of the true disparity
TOLERANCE = 1


def check(expected, got, args):
    truth, seen = args["_disparity"], args["_seen"]  # pixels the right camera does not see are not judged
    total = int(seen.sum())
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}", {"correct": 0, "total": total, "need": NEED}
    try:
        err = np.abs(got.astype(np.float64) - truth)
    except (TypeError, ValueError):
        return False, f"wrong type: {got.dtype} is not a number", {"correct": 0, "total": total, "need": NEED}
    ok = (err <= TOLERANCE) & seen  # NaN compares false
    correct = int(ok.sum())
    score = {"correct": correct, "total": total, "need": NEED}
    if correct < NEED * total:
        return False, f"{correct}/{total} judged pixels within {TOLERANCE} of the true disparity ({correct / total:.1%}, need {NEED:.0%})", score
    return True, "", score
