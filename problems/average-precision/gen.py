import numpy as np

W, H = 640, 480
COCO = np.arange(50, 100, 5) / 100  # 0.50, 0.55, ..., 0.95, each the nearest float to its decimal


def case(gts, dets, thresholds):
    """gts: rows (image, x1, y1, x2, y2); dets: rows (image, score, x1, y1, x2, y2)."""
    g = np.array(gts, float).reshape(-1, 5)
    d = np.array(dets, float).reshape(-1, 6)
    return {
        "gt_boxes": g[:, 1:],
        "gt_image": g[:, 0].astype(np.int64),
        "det_boxes": d[:, 2:],
        "det_image": d[:, 0].astype(np.int64),
        "det_scores": d[:, 1].copy(),
        "iou_thresholds": np.array(thresholds, float),
    }


def clip_box(b):
    """Keep a box inside the image with at least one pixel of width and height."""
    x1, y1, x2, y2 = (int(v) for v in b)
    x1, y1 = min(max(x1, 0), W - 1), min(max(y1, 0), H - 1)
    x2, y2 = min(max(x2, x1 + 1), W), min(max(y2, y1 + 1), H)
    return [x1, y1, x2, y2]


def random_box(rng):
    w, h = rng.integers(16, 200, 2)
    x1, y1 = rng.integers(0, W - w), rng.integers(0, H - h)
    return [x1, y1, x1 + w, y1 + h]


def settle(t):
    """Drop the few detections whose IoU with an object of their image lies where rounding decides:
    `inter / union >= t` and `inter >= t * union` then agree for every pair, whichever a solution
    writes. An IoU of exactly `t` stays whenever the two agree (always for 0.25, 0.5, 0.75)."""
    keep = np.ones(len(t["det_boxes"]), bool)
    for image in np.intersect1d(t["gt_image"], t["det_image"]):
        d, g = np.flatnonzero(t["det_image"] == image), t["gt_boxes"][t["gt_image"] == image]
        a = t["det_boxes"][d]
        w = np.clip(np.minimum(a[:, None, 2], g[None, :, 2]) - np.maximum(a[:, None, 0], g[None, :, 0]), 0, None)
        h = np.clip(np.minimum(a[:, None, 3], g[None, :, 3]) - np.maximum(a[:, None, 1], g[None, :, 1]), 0, None)
        inter = w * h
        union = ((a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]))[:, None] + ((g[:, 2] - g[:, 0]) * (g[:, 3] - g[:, 1]))[None, :] - inter
        for x in t["iou_thresholds"]:
            keep[d[((inter / union >= x) != (inter >= x * union)).any(axis=1)]] = False
    for name in ("det_boxes", "det_image", "det_scores"):
        t[name] = t[name][keep]
    return t


def scene(rng, n_images, gt_mean, thresholds, crowd=0.3, fp_mean=3.0, decimals=2, empty=0.1, blind=0.05, max_gt=50, max_det=100):
    """A detector's output over a set of images: objects that sometimes stand side by side (`crowd`),
    0 to 3 detections per object, looser boxes scoring lower on average, plus false alarms. Some
    images have no object (`empty`), and on some the detector reports nothing at all (`blind`)."""
    gts, dets = [], []
    for image in rng.choice(4000, n_images, replace=False):
        boxes = []
        for _ in range(0 if rng.random() < empty else min(max_gt, 1 + rng.poisson(gt_mean))):
            if boxes and rng.random() < crowd:  # a neighbour of an earlier object, overlapping it
                x1, y1, x2, y2 = boxes[rng.integers(len(boxes))]
                dx = int(np.rint((x2 - x1) * rng.uniform(0.1, 0.5))) * rng.choice([-1, 1])
                dy = int(np.rint((y2 - y1) * rng.uniform(0.0, 0.15))) * rng.choice([-1, 1])
                boxes.append(clip_box([x1 + dx, y1 + dy, x2 + dx, y2 + dy]))
            else:
                boxes.append(random_box(rng))
        found = []
        for b in boxes:
            w, h = b[2] - b[0], b[3] - b[1]
            for _ in range(rng.choice(4, p=[0.15, 0.55, 0.2, 0.1])):
                q = 0.0 if rng.random() < 0.15 else rng.uniform(0, 0.25)  # how loose the box is
                jitter = np.rint(rng.normal(0, 1, 4) * q * np.array([w, h, w, h]))
                score = np.clip(0.92 - 2.2 * q + rng.normal(0, 0.12), 0.01, 0.99)
                found.append((score, clip_box(np.array(b) + jitter)))
        for _ in range(rng.poisson(fp_mean)):
            found.append((rng.uniform(0.01, 0.7), random_box(rng)))
        for _ in range(rng.poisson(0.1 * len(found))):  # the same box reported twice
            found.append((rng.uniform(0.01, 0.99), found[rng.integers(len(found))][1]))
        found = [] if rng.random() < blind else found[:max_det]
        gts += [(image, *b) for b in boxes]
        dets += [(image, s, *b) for s, b in found]
    gts = [gts[i] for i in rng.permutation(len(gts))]
    dets = [dets[i] for i in rng.permutation(len(dets))]
    t = case(gts, dets, thresholds)
    if decimals is not None:
        t["det_scores"] = np.round(t["det_scores"], decimals)
    return settle(t)


def tests():
    rng = np.random.default_rng(71)
    t = [
        # 0: the statement's example
        case(
            [(0, 0, 0, 10, 10), (0, 20, 0, 30, 10), (1, 0, 0, 10, 10), (1, 20, 20, 40, 40)],
            [(0, 0.7, 20, 0, 30, 6), (0, 0.8, 0, 1, 10, 10), (0, 0.9, 0, 0, 10, 10), (1, 0.6, 0, 0, 10, 10), (1, 0.5, 20, 0, 30, 10)],
            [0.5, 0.75],
        ),
        # 1: every object found exactly once, exactly
        case([(0, 0, 0, 10, 10), (0, 5, 5, 30, 40), (7, 100, 100, 300, 200)], [(7, 0.3, 100, 100, 300, 200), (0, 0.6, 5, 5, 30, 40), (0, 0.2, 0, 0, 10, 10)], [0.5, 0.95]),
        # 2: no ground truth at all
        case([], [(0, 0.9, 0, 0, 10, 10), (1, 0.8, 5, 5, 20, 20), (1, 0.1, 0, 0, 3, 3)], [0.5, 0.75]),
        # 3: no detections
        case([(0, 0, 0, 10, 10), (2, 5, 5, 20, 20)], [], [0.5]),
        # 4: nothing at all
        case([], [], [0.3, 0.5, 0.7]),
        # 5: IoU exactly 0.5 and exactly 0.75
        case([(0, 0, 0, 20, 10), (0, 30, 0, 50, 10)], [(0, 0.9, 0, 0, 10, 10), (0, 0.8, 30, 0, 45, 10)], [0.5, 0.75]),
        # 6: three detections of one object, one of another, one object missed
        case(
            [(4, 10, 10, 60, 60), (4, 100, 10, 150, 60), (9, 0, 0, 40, 40)],
            [(4, 0.6, 10, 10, 60, 60), (4, 0.9, 12, 10, 60, 58), (4, 0.7, 10, 12, 58, 60), (4, 0.5, 100, 10, 150, 55)],
            [0.5, 0.9],
        ),
        # 7: equal scores, the false alarm has the smaller index
        case([(0, 0, 0, 10, 10)], [(0, 0.8, 50, 50, 60, 60), (0, 0.8, 0, 0, 10, 10)], [0.5]),
        # 8: the right place in the wrong image
        case([(3, 0, 0, 10, 10)], [(5, 0.9, 0, 0, 10, 10), (3, 0.5, 0, 0, 10, 9), (999, 0.4, 0, 0, 10, 10)], [0.5]),
        # 9: the best object is taken, the second best is still good enough (at 0.5, not at 0.8)
        case([(0, 0, 0, 10, 10), (0, 2, 0, 12, 10)], [(0, 0.9, 0, 0, 10, 10), (0, 0.8, 0, 0, 11, 10)], [0.5, 0.8]),
        # 10: the first object above the threshold is not the best one
        case([(0, 0, 0, 10, 10), (0, 4, 0, 14, 10)], [(0, 0.9, 4, 0, 14, 10), (0, 0.8, 0, 0, 8, 10)], [0.4]),
        # 11: a detection halfway between two objects (IoU 1/3 with both) takes the smaller index
        case([(0, 0, 0, 10, 10), (0, 10, 0, 20, 10)], [(0, 0.9, 5, 0, 15, 10), (0, 0.8, 10, 0, 20, 10)], [0.3]),
        # 12: precision recovers after early false alarms; recall stops at 3/7
        case(
            [(0, 0, 0, 10, 10), (0, 20, 0, 30, 10), (0, 40, 0, 50, 10), (1, 0, 0, 10, 10), (1, 20, 0, 30, 10), (1, 40, 0, 50, 10), (1, 60, 0, 70, 10)],
            [(0, 0.95, 100, 100, 110, 110), (1, 0.9, 100, 100, 110, 110), (0, 0.85, 0, 0, 10, 10), (1, 0.8, 0, 0, 10, 10), (1, 0.75, 20, 0, 30, 10), (0, 0.3, 200, 200, 210, 210)],
            [0.5],
        ),
        # 13: objects and detections, and not one match: too loose, the wrong image, an image without objects
        case([(0, 0, 0, 10, 10), (1, 50, 50, 90, 90)], [(0, 0.9, 0, 0, 10, 30), (0, 0.8, 50, 50, 90, 90), (2, 0.7, 0, 0, 10, 10)], [0.5]),
    ]
    for c in t:  # the hand-made cases mean what their comments say only if settle() drops nothing
        assert len(settle(dict(c))["det_scores"]) == len(c["det_scores"])
    # 14: a small scene, the second sample
    t.append(scene(rng, 3, 2, [0.5, 0.75], fp_mean=1.0, empty=0.0, blind=0.0))
    t.append(scene(rng, 10, 3, [0.5], decimals=1))
    t.append(scene(rng, 40, 4, [0.3, 0.5, 0.7]))
    t.append(scene(rng, 150, 5, COCO, decimals=None))
    t.append(scene(rng, 400, 3, [0.5, 0.75], crowd=0.6, decimals=1))
    t.append(scene(rng, 30, 28, COCO, crowd=0.5, fp_mean=10.0))  # crowded images
    t.append(scene(rng, 300, 4, COCO, fp_mean=5.0, decimals=3))
    # the largest: two thresholds keep it quick, and it is the test where comparing every detection
    # with every object of the whole set (a Python loop, or one numpy row per detection) runs out of time
    t.append(scene(rng, 4000, 3.1, [0.5, 0.75], crowd=0.4, fp_mean=4.0))
    return t
