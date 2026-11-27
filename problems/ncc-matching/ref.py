import numpy as np

FLAT = 1e-6  # far above the rounding residue of a constant window, far below the 0.01 of any other


def window_sums(a, h, w):
    s = np.zeros((a.shape[0] + 1, a.shape[1] + 1))
    s[1:, 1:] = a.cumsum(0).cumsum(1)
    return s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]


def solve(image, template):
    H, W = image.shape
    h, w = template.shape
    image = image - image.mean()  # the score ignores a constant offset; the rounding does not
    t = template - template.mean()
    st = (t * t).sum()
    s1 = window_sums(image, h, w)
    ss = window_sums(image * image, h, w) - s1 * s1 / (h * w)  # Σ(I − Ī)² of every window
    # Σ(I − Ī)·t = Σ I·t because t sums to 0: one correlation with the zero-mean template.
    # A circular correlation of size (H, W) wraps around only at positions that are not valid.
    spectrum = np.fft.rfft2(image) * np.conj(np.fft.rfft2(t, (H, W)))
    num = np.fft.irfft2(spectrum, (H, W))[: H - h + 1, : W - w + 1]
    out = np.zeros_like(num)
    ok = (ss > FLAT) & (st > FLAT)
    out[ok] = num[ok] / np.sqrt(ss[ok] * st)
    return out
