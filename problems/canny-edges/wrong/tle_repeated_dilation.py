import numpy as np

TAN_22_5 = np.sqrt(2.0) - 1.0


def sobel(image):
    p = np.pad(image.astype(np.int64), 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:])
    return gx, gy


def thin(gx, gy):
    """Non-maximum suppression, on the squared magnitude: it orders pixels as M does and stays an
    exact integer."""
    m2 = gx * gx + gy * gy
    q = np.pad(m2, 1)  # magnitude 0 outside the image
    c = q[1:-1, 1:-1]

    def beats(first, second):  # `first` is the neighbour that comes earlier in raster order
        return (c > first) & (c >= second)

    ax, ay = np.abs(gx), np.abs(gy)
    keep = np.where(
        ay < TAN_22_5 * ax,
        beats(q[1:-1, :-2], q[1:-1, 2:]),  # sector 0°: left, right
        np.where(
            ax < TAN_22_5 * ay,
            beats(q[:-2, 1:-1], q[2:, 1:-1]),  # sector 90°: up, down
            np.where(
                gx * gy > 0,
                beats(q[:-2, :-2], q[2:, 2:]),  # sector 45°: up-left, down-right
                beats(q[:-2, 2:], q[2:, :-2]),  # sector 135°: up-right, down-left
            ),
        ),
    )
    return keep, m2


def grow(strong, candidate):
    """Correct, but each step sweeps the whole image: grow the kept pixels by one, keep the
    candidates among them, repeat until nothing changes. A chain of n pixels costs n sweeps."""
    h, w = strong.shape
    out = strong
    while True:
        p = np.pad(out, 1)
        near = np.zeros((h, w), bool)
        for dy in range(3):
            for dx in range(3):
                near |= p[dy : dy + h, dx : dx + w]
        grown = candidate & near
        if (grown == out).all():
            return out
        out = grown


def solve(image, low, high):
    gx, gy = sobel(image)
    keep, m2 = thin(gx, gy)
    candidate = keep & (m2 >= low * low)
    strong = candidate & (m2 >= high * high)
    return grow(strong, candidate)
