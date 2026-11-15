import numpy as np


def check(expected, got, args):
    truth = args["_centers"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}"
    err = np.sqrt(((got - truth) ** 2).sum(1))
    err = np.where(np.isfinite(err), err, np.inf)
    ok = err <= 2
    if ok.mean() < 0.95:
        i = int(np.argmax(err))
        return False, f"{ok.sum()}/{len(ok)} dots within 2 px (need 95%); worst: image {i}, {err[i]:.1f} px off"
    return True, ""
