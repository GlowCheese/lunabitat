import numpy as np

RANK_TOL = 1e-9  # σ3 / σ1 in normalised coordinates


def normaliser(p):
    c = p.mean(0)
    s = np.sqrt(2) / np.sqrt(((p - c) ** 2).sum(1)).mean()
    return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])


def rank_defect(f, pts1, pts2):
    """σ3 / σ1 of F taken back to the normalised coordinates of the statement."""
    fn = np.linalg.inv(normaliser(pts2)).T @ f @ np.linalg.inv(normaliser(pts1))
    s = np.linalg.svd(fn, compute_uv=False)
    return float(s[2] / s[0])


def epipolar_error(f, pts1, pts2):
    """Mean over the matches of the distance from each point to its epipolar line, averaged over the two images."""
    x1 = np.c_[pts1, np.ones(len(pts1))]
    x2 = np.c_[pts2, np.ones(len(pts2))]
    l2 = x1 @ f.T  # lines in image 2: F x
    l1 = x2 @ f  # lines in image 1: Fᵀ x'
    r = np.abs(np.sum(x2 * l2, axis=1))
    with np.errstate(divide="ignore", invalid="ignore"):
        d = (r / np.hypot(l2[:, 0], l2[:, 1]) + r / np.hypot(l1[:, 0], l1[:, 1])) / 2
    return float(d.mean())


def check(expected, got, args):
    pts1, pts2 = args["pts1"], args["pts2"]
    if got.shape != (3, 3):
        return False, f"wrong shape: expected (3, 3), got {got.shape}"
    try:
        f = got.astype(np.float64)
    except (TypeError, ValueError):
        return False, f"wrong type: expected floats, got {got.dtype}"
    if not np.all(np.isfinite(f)):
        return False, "output contains NaN or infinity"
    if not np.any(f):
        return False, "F is the zero matrix"
    f = f / np.abs(f).max()
    defect = rank_defect(f, pts1, pts2)
    hint = f" (F is {got.dtype}; the statement asks for float64)" if got.dtype != np.float64 else ""
    if not defect <= RANK_TOL:
        return False, f"F does not have rank 2: σ3/σ1 = {defect:.3g} in normalised coordinates (limit {RANK_TOL:g}){hint}"
    want = epipolar_error(expected / np.abs(expected).max(), pts1, pts2)
    have = epipolar_error(f, pts1, pts2)
    if not have <= want * 1.10 + 1e-6:
        return False, f"mean epipolar distance {have:.6g} px, reference {want:.6g} px{hint}"
    return True, ""
