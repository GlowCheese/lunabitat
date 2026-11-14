import numpy as np


def sigma_b(image):
    hist = np.bincount(image.ravel(), minlength=256).astype(np.float64)
    n = hist.sum()
    n0 = np.cumsum(hist)
    s0 = np.cumsum(hist * np.arange(256))
    n1 = n - n0
    s1 = s0[-1] - s0
    with np.errstate(divide="ignore", invalid="ignore"):
        v = (n0 / n) * (n1 / n) * (s0 / n0 - s1 / n1) ** 2
    v[(n0 == 0) | (n1 == 0)] = 0
    return v


def check(expected, got, args):
    if got.shape != ():
        return False, f"expected a single integer, got shape {got.shape}"
    t = float(got)
    if t != int(t) or not 0 <= t <= 255:
        return False, f"threshold must be an integer in [0, 255], got {t}"
    v = sigma_b(args["image"])
    best = v.max()
    if v[int(t)] < best - 1e-9 * max(best, 1e-300):
        return False, f"t = {int(t)} gives σ_b² = {v[int(t)]:.6g}, the maximum is {best:.6g} (at t = {int(np.argmax(v))})"
    return True, ""
