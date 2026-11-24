import numpy as np

NEED = 0.95  # share of images whose four corners are all close enough
TOLERANCE_PX = 3


def check(expected, got, args):
    truth = args["_corners"]
    if got.shape != truth.shape:
        return False, f"wrong shape: expected {truth.shape}, got {got.shape}", {"correct": 0, "total": len(truth), "need": NEED}
    err = np.sqrt(((got.astype(np.float64) - truth) ** 2).sum(-1)).max(-1)
    err = np.where(np.isfinite(err), err, np.inf)
    ok = err <= TOLERANCE_PX
    score = {"correct": int(ok.sum()), "total": len(ok), "need": NEED}
    if ok.mean() < NEED:
        i = int(np.argmax(err))
        return False, f"{ok.sum()}/{len(ok)} images within {TOLERANCE_PX} px (need {NEED:.0%}); worst: image {i}, a corner is {err[i]:.1f} px off", score
    return True, "", score
