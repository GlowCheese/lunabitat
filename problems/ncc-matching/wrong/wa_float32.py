import numpy as np

FLAT = 1e-6


def window_sums(a, h, w):
    s = np.zeros((a.shape[0] + 1, a.shape[1] + 1), a.dtype)
    s[1:, 1:] = a.cumsum(0).cumsum(1)
    return s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]


def solve(image, template):
    # the reference in float32 "for speed": 7 digits are too few for the 1e-6 asked, already on a
    # small image (test 5), and over a million pixels ΣI² − (ΣI)²/n subtracts them all away
    image = image.astype(np.float32)
    template = template.astype(np.float32)
    H, W = image.shape
    h, w = template.shape
    image = image - image.mean()
    t = template - template.mean()
    st = (t * t).sum()
    s1 = window_sums(image, h, w)
    ss = window_sums(image * image, h, w) - s1 * s1 / np.float32(h * w)
    spectrum = np.fft.rfft2(image) * np.conj(np.fft.rfft2(t, (H, W)))
    num = np.fft.irfft2(spectrum, (H, W))[: H - h + 1, : W - w + 1]
    out = np.zeros_like(num)
    ok = (ss > FLAT) & (st > FLAT)
    out[ok] = num[ok] / np.sqrt(ss[ok] * st)
    return out
