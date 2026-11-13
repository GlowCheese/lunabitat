import numpy as np


def solve(image, kernel):
    k = kernel.shape[0]
    r = k // 2
    h, w = image.shape
    out = np.zeros((h, w))
    for y in range(h):
        for x in range(w):
            s = 0.0
            for dy in range(k):
                for dx in range(k):
                    yy, xx = y + dy - r, x + dx - r
                    if 0 <= yy < h and 0 <= xx < w:
                        s += kernel[dy, dx] * image[yy, xx]
            out[y, x] = s
    return out
