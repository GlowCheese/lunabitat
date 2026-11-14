import numpy as np


def check(expected, got, args):
    truth = args["_corners"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}"
    err = np.sqrt(((got - truth) ** 2).sum(-1)).max(-1)
    ok = err <= 3
    if ok.mean() < 0.95:
        i = int(np.argmax(err))
        return False, f"{ok.sum()}/{len(ok)} images within 3 px (need 95%); worst: image {i}, a corner is {err[i]:.1f} px off"
    return True, ""
