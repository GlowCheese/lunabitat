import numpy as np


def check(expected, got, args):
    truth = args["_line"]
    if got.shape != (3,):
        return False, f"wrong shape: expected (3,), got {got.shape}"
    n = np.hypot(got[0], got[1])
    if not np.isfinite(got).all() or n < 1e-9:
        return False, "not a valid line"
    line = got / n
    if line[:2] @ truth[:2] < 0:
        line = -line
    angle = np.degrees(np.arccos(np.clip(line[:2] @ truth[:2], -1, 1)))
    foot = np.array([50.0, 50.0]) - (truth[:2] @ [50.0, 50.0] + truth[2]) * truth[:2]
    dist = abs(line[:2] @ foot + line[2])
    if angle >= 1 or dist > 1:
        return False, f"angle off by {angle:.2f}°, offset off by {dist:.2f}"
    return True, ""
