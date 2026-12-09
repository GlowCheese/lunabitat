import numpy as np

NEED = 0.85  # share of the corners that must be close enough
RADIUS = 0.5  # pixels
CORNERS = ("top-left", "top-right", "bottom-right", "bottom-left")


def check(expected, got, args):
    truth = args["_test_points"]
    score = {"correct": 0, "total": truth.shape[0] * truth.shape[1], "need": NEED}
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape} (pictures, corners, x and y), got {got.shape}", score
    if got.dtype.kind not in "fiu":
        return False, f"wrong type: expected real coordinates, got {got.dtype}", score
    err = np.hypot(*np.moveaxis(got.astype(np.float64) - truth, -1, 0))
    err = np.where(np.isfinite(err), err, np.inf)  # NaN or infinity is a miss
    ok = err <= RADIUS
    score["correct"] = int(ok.sum())
    if ok.mean() < NEED:
        i, k = (int(j) for j in np.unravel_index(np.argmax(err), err.shape))
        return False, (f"{ok.mean():.1%} of the corners within {RADIUS:g} px (need {NEED:.0%}), median error {np.median(err):.2f} px; "
                       f"worst: picture {i}, the {CORNERS[k]} corner is {err[i, k]:.1f} px off"), score
    return True, "", score
