import numpy as np

TOL = 1e-6


def check(expected, got, args):
    x, c = args["x"], args["x"].shape[1]
    parts = [("y", x.shape), ("dx", x.shape), ("dgamma", (c,)), ("dbeta", (c,))]
    if got.shape != expected.shape:
        sizes = " + ".join(f"{int(np.prod(shape))} of {name}" for name, shape in parts)
        return False, f"wrong shape: expected a flat array of {expected.size} numbers ({sizes}), got shape {got.shape}"
    try:
        got = got.astype(np.float64)
    except (TypeError, ValueError):
        return False, f"wrong type: expected real numbers, got {got.dtype}"
    if not np.isfinite(got).all():
        return False, "output contains NaN or infinity"
    report, wrong, start = [], False, 0
    for name, shape in parts:
        size = int(np.prod(shape))
        e, g = (a[start : start + size].reshape(shape) for a in (expected, got))
        start += size
        bad = np.abs(e - g) > TOL * np.maximum(1.0, np.abs(e))
        if bad.any():
            idx = tuple(int(i) for i in np.argwhere(bad)[0])
            report.append(f"{name}{list(idx)}: expected {e[idx]:.9g}, got {g[idx]:.9g} ({int(bad.sum())} of the {size} entries of {name} are wrong)")
            wrong = True
        else:
            report.append(f"{name} is right")
    return not wrong, "; ".join(report) if wrong else ""
