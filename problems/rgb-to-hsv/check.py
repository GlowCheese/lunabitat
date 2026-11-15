import numpy as np


def check(expected, got, args):
    if got.shape != expected.shape:
        return False, f"wrong shape: expected {expected.shape}, got {got.shape}"
    if not np.isfinite(got).all():
        return False, "output contains NaN or infinity"
    hue = got[..., 0]
    if (hue < 0).any() or (hue >= 360).any():
        y, x = (int(v) for v in np.argwhere((hue < 0) | (hue >= 360))[0])
        return False, f"hue must be in [0, 360), got {hue[y, x]:.6g} at pixel ({y}, {x})"
    dh = np.abs(hue - expected[..., 0]) % 360
    dh = np.minimum(dh, 360 - dh)
    dsv = np.abs(got[..., 1:] - expected[..., 1:]).max(-1)
    bad = (dh > 1e-6) | (dsv > 1e-6)
    if bad.any():
        y, x = (int(v) for v in np.argwhere(bad)[0])
        return False, f"at pixel ({y}, {x}), RGB {args['image'][y, x].round(4).tolist()}: expected HSV {expected[y, x].round(6).tolist()}, got {got[y, x].round(6).tolist()}"
    return True, ""
