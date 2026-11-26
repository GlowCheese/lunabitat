import numpy as np


def window_sums(a, h, w):
    s = np.zeros((a.shape[0] + 1, a.shape[1] + 1))
    s[1:, 1:] = a.cumsum(0).cumsum(1)
    return s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]


def solve(image, template):
    # integral images for the window statistics, but the cross term summed directly over every
    # window: no Python loop, still O(H W h w)
    h, w = template.shape
    t = template - template.mean()
    st = (t * t).sum()
    s1 = window_sums(image, h, w)
    ss = window_sums(image * image, h, w) - s1 * s1 / (h * w)
    num = np.einsum("yxij,ij->yx", np.lib.stride_tricks.sliding_window_view(image, (h, w)), t)
    out = np.zeros_like(num)
    ok = (ss > 1e-6) & (st > 1e-6)
    out[ok] = num[ok] / np.sqrt(ss[ok] * st)
    return out
