import numpy as np


def window_sums(a, h, w):
    s = np.zeros((a.shape[0] + 1, a.shape[1] + 1))
    s[1:, 1:] = a.cumsum(0).cumsum(1)
    return s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]


def solve(image, template):
    # subtracts the mean of the whole image once instead of the mean of each window
    H, W = image.shape
    h, w = template.shape
    image = image - image.mean()
    t = template - template.mean()
    st = (t * t).sum()
    ss = window_sums(image * image, h, w)
    spectrum = np.fft.rfft2(image) * np.conj(np.fft.rfft2(t, (H, W)))
    num = np.fft.irfft2(spectrum, (H, W))[: H - h + 1, : W - w + 1]
    out = np.zeros_like(num)
    ok = (ss > 1e-6) & (st > 1e-6)
    out[ok] = num[ok] / np.sqrt(ss[ok] * st)
    return out
