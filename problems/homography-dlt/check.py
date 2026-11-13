import numpy as np


def rmse(h, src, dst):
    q = np.c_[src, np.ones(len(src))] @ h.T
    with np.errstate(divide="ignore", invalid="ignore"):
        p = q[:, :2] / q[:, 2:]
    return float(np.sqrt(np.mean(np.sum((p - dst) ** 2, axis=1))))


def check(expected, got, args):
    if got.shape != (3, 3):
        return False, f"wrong shape: expected (3, 3), got {got.shape}"
    if not np.all(np.isfinite(got)):
        return False, "output contains NaN or infinity"
    if abs(got[2, 2] - 1) > 1e-6:
        return False, f"H[2, 2] should be 1, got {got[2, 2]:.6g}"
    want = rmse(expected, args["src"], args["dst"])
    have = rmse(got, args["src"], args["dst"])
    if not np.isfinite(have) or have > want * 1.01 + 1e-6:
        return False, f"reprojection RMSE {have:.6g} px, reference {want:.6g} px"
    return True, ""
