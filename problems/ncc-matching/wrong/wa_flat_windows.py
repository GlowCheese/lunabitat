import numpy as np


def window_sums(a, h, w):
    s = np.zeros((a.shape[0] + 1, a.shape[1] + 1))
    s[1:, 1:] = a.cumsum(0).cumsum(1)
    return s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]


def solve(image, template):
    # no rule for flat windows: there ΣI² − (ΣI)²/n is a rounding residue of either sign, so the
    # division yields NaN (square root of a negative number, or 0/0) or infinity
    H, W = image.shape
    h, w = template.shape
    t = template - template.mean()
    st = (t * t).sum()
    s1 = window_sums(image, h, w)
    ss = window_sums(image * image, h, w) - s1 * s1 / (h * w)
    spectrum = np.fft.rfft2(image) * np.conj(np.fft.rfft2(t, (H, W)))
    num = np.fft.irfft2(spectrum, (H, W))[: H - h + 1, : W - w + 1]
    with np.errstate(all="ignore"):
        return num / np.sqrt(ss * st)
