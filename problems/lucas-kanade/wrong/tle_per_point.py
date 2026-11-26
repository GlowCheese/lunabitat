import numpy as np


def solve(frame1, frame2, points, r, min_eig):
    ix = np.zeros_like(frame1, dtype=float)
    iy = np.zeros_like(ix)
    ix[:, 1:-1] = (frame1[:, 2:] - frame1[:, :-2]) / 2
    iy[1:-1, :] = (frame1[2:, :] - frame1[:-2, :]) / 2
    it = frame2 - frame1
    flow = np.zeros((len(points), 2))
    # correct, but one small system built and solved per point in Python
    for i, (x, y) in enumerate(points):
        win = (slice(y - r, y + r + 1), slice(x - r, x + r + 1))
        gx, gy, gt = ix[win], iy[win], it[win]
        a = np.array([[np.sum(gx * gx), np.sum(gx * gy)], [np.sum(gx * gy), np.sum(gy * gy)]])
        if np.linalg.eigvalsh(a)[0] >= min_eig:
            flow[i] = np.linalg.solve(a, -np.array([np.sum(gx * gt), np.sum(gy * gt)]))
    return flow
