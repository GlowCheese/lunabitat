import numpy as np


def solve(a, b):
    h, w = a.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    fa = np.fft.fft2((a - a.mean()) * win)
    fb = np.fft.fft2((b - b.mean()) * win)
    cross = fb * np.conj(fa)
    corr = np.real(np.fft.ifft2(cross / (np.abs(cross) + 1e-12)))
    py, px = np.unravel_index(np.argmax(corr), corr.shape)
    dy = py - h if py > h // 2 else py
    dx = px - w if px > w // 2 else px
    return np.array([-dy, -dx])
