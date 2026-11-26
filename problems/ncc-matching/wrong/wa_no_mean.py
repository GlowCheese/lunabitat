import numpy as np


def window_sums(a, h, w):
    s = np.zeros((a.shape[0] + 1, a.shape[1] + 1))
    s[1:, 1:] = a.cumsum(0).cumsum(1)
    return s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]


def solve(image, template):
    # normalised cross-correlation without subtracting any mean (TM_CCORR_NORMED): it ignores a
    # change of contrast but not one of brightness
    H, W = image.shape
    h, w = template.shape
    st = (template * template).sum()
    ss = window_sums(image * image, h, w)
    spectrum = np.fft.rfft2(image) * np.conj(np.fft.rfft2(template, (H, W)))
    num = np.fft.irfft2(spectrum, (H, W))[: H - h + 1, : W - w + 1]
    out = np.zeros_like(num)
    ok = (ss > 1e-6) & (st > 1e-6)
    out[ok] = num[ok] / np.sqrt(ss[ok] * st)
    return out
