import math
from collections import deque

import numpy as np

# Correct, but the gradient and the thinning visit every pixel in a Python loop.

NEIGHBOURS = {0: ((0, -1), (0, 1)), 45: ((-1, -1), (1, 1)), 90: ((-1, 0), (1, 0)), 135: ((-1, 1), (1, -1))}


def solve(image, low, high):
    h, w = image.shape
    p = np.pad(image.astype(np.int64), 1, mode="edge")
    gx = np.zeros((h, w), np.int64)
    gy = np.zeros((h, w), np.int64)
    for y in range(h):
        for x in range(w):
            win = p[y : y + 3, x : x + 3]
            gx[y, x] = win[0, 2] + 2 * win[1, 2] + win[2, 2] - win[0, 0] - 2 * win[1, 0] - win[2, 0]
            gy[y, x] = win[2, 0] + 2 * win[2, 1] + win[2, 2] - win[0, 0] - 2 * win[0, 1] - win[0, 2]
    m2 = gx * gx + gy * gy

    def mag(y, x):
        return m2[y, x] if 0 <= y < h and 0 <= x < w else 0

    strong = np.zeros((h, w), bool)
    candidate = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            m = m2[y, x]
            if m == 0:
                continue
            angle = math.degrees(math.atan2(gy[y, x], gx[y, x])) % 180
            sector = int(round(angle / 45)) % 4 * 45
            (ay, ax), (by, bx) = NEIGHBOURS[sector]
            if m > mag(y + ay, x + ax) and m >= mag(y + by, x + bx) and m >= low * low:
                candidate[y, x] = True
                strong[y, x] = m >= high * high

    out = strong.copy()
    queue = deque(zip(*np.nonzero(strong)))
    while queue:
        y, x = queue.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and candidate[ny, nx] and not out[ny, nx]:
                    out[ny, nx] = True
                    queue.append((ny, nx))
    return out
