import numpy as np

TOLERANCE = 1e-6  # pixels


def check(expected, got, args):
    truth = args["_true"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}"
    try:
        got = got.astype(np.float64)
    except (TypeError, ValueError):
        return False, f"wrong type: expected floats, got {got.dtype}"
    if not np.all(np.isfinite(got)):
        return False, "output contains NaN or infinity"
    err = np.hypot(got[:, 0] - truth[:, 0], got[:, 1] - truth[:, 1])
    bad = err > TOLERANCE
    if bad.any():
        i = int(np.argmax(err))
        return False, f"{int(bad.sum())} of {len(err)} points are more than {TOLERANCE:g} px from the true point; the worst is point {i}, {err[i]:.3g} px off"
    return True, ""
