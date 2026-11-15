import numpy as np

K = np.array([1, 4, 6, 4, 1]) / 16


def reduce(img):
    h, w = img.shape
    p = np.pad(img, ((0, 0), (2, 2)), mode="reflect")
    rows = sum(K[i] * p[:, i : i + w] for i in range(5))
    p = np.pad(rows, ((2, 2), (0, 0)), mode="reflect")
    blurred = sum(K[i] * p[i : i + h, :] for i in range(5))
    return blurred[1::2, 1::2]


def solve(image, levels):
    for _ in range(levels):
        image = reduce(image)
    return image
