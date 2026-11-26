from collections import deque

import numpy as np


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

    # Mistake: the angle is floored, not rounded, to a multiple of 45°: the sectors are
    # [0°, 45°), [45°, 90°), [90°, 135°), [135°, 180°) instead of being centred on 0°, 45°, 90°, 135°.
    ax, ay = np.abs(gx), np.abs(gy)
    same = gx * gy > 0
    keep = np.where(
        (gy == 0) | (same & (ay < ax)),
        beats(q[1:-1, :-2], q[1:-1, 2:]),  # [0°, 45°): left, right
        np.where(
            same,
            beats(q[:-2, :-2], q[2:, 2:]),  # [45°, 90°): up-left, down-right
            np.where(
                (gx == 0) | (ay > ax),
                beats(q[:-2, 1:-1], q[2:, 1:-1]),  # [90°, 135°): up, down
                beats(q[:-2, 2:], q[2:, :-2]),  # [135°, 180°): up-right, down-left
            ),
        ),
    )
    return keep, m2


def grow(strong, candidate):
    """Every candidate pixel 8-connected to a strong one: a breadth-first search from the strong
    pixels, which only ever visits edge pixels, however far the chains run."""
    h, w = strong.shape
    out = strong.copy()
    queue = deque(np.argwhere(strong).tolist())
    while queue:
        y, x = queue.popleft()
        for ny in (y - 1, y, y + 1):
            for nx in (x - 1, x, x + 1):
                if 0 <= ny < h and 0 <= nx < w and candidate[ny, nx] and not out[ny, nx]:
                    out[ny, nx] = True
                    queue.append((ny, nx))
    return out


def solve(image, low, high):
    gx, gy = sobel(image)
    keep, m2 = thin(gx, gy)
    candidate = keep & (m2 >= low * low)
    strong = candidate & (m2 >= high * high)
    return grow(strong, candidate)
