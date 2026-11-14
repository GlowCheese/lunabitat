import numpy as np


def solve(image, template):
    H, W = image.shape
    h, w = template.shape
    oh, ow = H - h + 1, W - w + 1
    s = np.zeros((H + 1, W + 1))
    s[1:, 1:] = (image * image).cumsum(0).cumsum(1)
    ii = s[h : h + oh, w : w + ow] - s[0:oh, w : w + ow] - s[h : h + oh, 0:ow] + s[0:oh, 0:ow]
    fh, fw = H + h, W + w
    corr = np.fft.irfft2(np.fft.rfft2(image, (fh, fw)) * np.conj(np.fft.rfft2(template, (fh, fw))), (fh, fw))[:oh, :ow]
    return ii - 2 * corr + (template * template).sum()
