import numpy as np


def cluster(rng, n_obj, per_obj, size=500.0):
    centers = rng.uniform(50, size - 50, (n_obj, 2))
    wh = rng.uniform(20, 80, (n_obj, 2))
    out = []
    for c, s in zip(centers, wh):
        jitter = rng.normal(0, 4, (per_obj, 4))
        base = np.concatenate([c - s / 2, c + s / 2])
        b = base + jitter
        b[:, 2:] = np.maximum(b[:, 2:], b[:, :2] + 1)
        out.append(b)
    return np.concatenate(out)


def tests():
    rng = np.random.default_rng(2)
    t = [
        {"boxes": np.array([[0, 0, 10, 10], [1, 1, 11, 11], [20, 20, 30, 30]], float), "scores": np.array([0.9, 0.8, 0.7]), "iou_threshold": 0.5},
        # IoU exactly 0.5: kept
        {"boxes": np.array([[0, 0, 4, 1], [0, 0, 2, 1]], float), "scores": np.array([0.9, 0.8]), "iou_threshold": 0.5},
        # ties in score: lower index first
        {"boxes": np.array([[0, 0, 10, 10], [0, 0, 10, 10], [0, 0, 10, 10]], float), "scores": np.array([0.5, 0.7, 0.7]), "iou_threshold": 0.3},
        # unsorted input
        {"boxes": np.array([[20, 20, 30, 30], [0, 0, 10, 10], [1, 1, 11, 11]], float), "scores": np.array([0.1, 0.6, 0.95]), "iou_threshold": 0.5},
        {"boxes": np.array([[0, 0, 1, 1]], float), "scores": np.array([0.3]), "iou_threshold": 0.0},
    ]
    for n_obj, per, thr in [(3, 5, 0.5), (10, 8, 0.3), (40, 10, 0.6), (60, 50, 0.5)]:
        b = cluster(rng, n_obj, per)
        t.append({"boxes": b, "scores": rng.uniform(0, 1, len(b)), "iou_threshold": thr})
    return t
