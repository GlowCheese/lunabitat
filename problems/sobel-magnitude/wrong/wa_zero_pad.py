import numpy as np

GX = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], float)
GY = GX.T


def solve(image):
    h, w = image.shape
    p = np.pad(image, 1, mode="constant")
    gx = np.zeros((h, w))
    gy = np.zeros((h, w))
    for dy in range(3):
        for dx in range(3):
            win = p[dy : dy + h, dx : dx + w]
            gx += GX[dy, dx] * win
            gy += GY[dy, dx] * win
    return np.hypot(gx, gy)
