---
title: Average Precision
tier: 1
rating: 1500
tags: [detection, metrics, sorting]
similar: [nms, box-iou, confusion-matrix]
skills: [average-precision, iou]
gist: Average precision of one class of detections over a set of images, at several IoU thresholds, by all-point interpolation.
composer: Fable 5.2
reviewer: Opus 5.5
tolerance: 1e-9
tl_factor: 15
samples: [0, 14]
---
A detector returns boxes with a confidence score. Keep only the confident ones and it makes few false alarms but misses objects; keep them all and it finds more objects among more false alarms. **Average Precision (AP)** scores the detector at every cut-off at once: it is the area under its precision–recall curve. The mAP of detection papers is this number averaged over classes, and for COCO also over IoU thresholds.

This problem scores the detections of **one class** over a set of images. Every ground-truth box and every detection carries the index of its image. For one IoU threshold $t$:

1. **Rank.** Sort the detections of all images together by score, highest first. Equal scores keep their index order (smaller index first).
2. **Match.** Go down the ranking. A detection looks only at the ground-truth boxes **of its own image** that no earlier detection has taken, and among them picks the one with the highest IoU (ties: the smallest index). If that IoU is $\ge t$, the detection is a **true positive** and takes the box. Otherwise it is a **false positive** and takes nothing. So a second detection of an object that is already taken is a false positive, unless another free object also fits it.
3. **Curve.** With $G$ ground-truth boxes in total and $\mathrm{TP}_k$ true positives among the first $k$ detections of the ranking:

   $$
   \text{precision}_k = \frac{\mathrm{TP}_k}{k} \qquad \text{recall}_k = \frac{\mathrm{TP}_k}{G}
   $$
4. **Area.** Precision zigzags as $k$ grows, so the curve is first replaced by its envelope, the best precision available at recall $r$ or more:

   $$
   p(r) = \max \{\, \text{precision}_k : \text{recall}_k \ge r \,\} \qquad (0 \text{ when no } k \text{ reaches recall } r)
   $$

   $$
   \mathrm{AP} = \int_0^1 p(r)\, dr
   $$

With no ground truth at all ($G = 0$) recall is undefined; AP is then **0** by convention here. With no detections, $p(r)$ is 0 everywhere and so is AP.

Boxes are $[x_1, y_1, x_2, y_2]$ and IoU is defined as in `box-iou`: a box's area is $(x_2 - x_1)(y_2 - y_1)$, without the $+1$ of the old VOC devkit.

## Task

```python
def solve(gt_boxes: np.ndarray, gt_image: np.ndarray, det_boxes: np.ndarray, det_image: np.ndarray, det_scores: np.ndarray, iou_thresholds: np.ndarray) -> np.ndarray
```

- `gt_boxes` has shape `(G, 4)` and `gt_image` shape `(G,)`: the boxes of the objects and the image each one is in, $0 \le G \le 15\,000$.
- `det_boxes` has shape `(D, 4)`, `det_image` and `det_scores` shape `(D,)`: the detections, their images and their scores in $[0, 1]$, $0 \le D \le 40\,000$.
- Image indices are integers in $[0, 4000)$. Boxes come in no particular order. An image may have objects and no detections, or detections and no objects; it has at most 50 objects and at most 100 detections.
- Coordinates are whole numbers in $[0, 1000]$ stored as float64, with $x_1 < x_2$ and $y_1 < y_2$. Intersections and unions are therefore exact integers: computed as one division, an IoU compares with $t$ without rounding trouble.
- `iou_thresholds` has shape `(T,)`, $1 \le T \le 10$, each $0 < t < 1$.
- Return a `(T,)` float array: the AP at each threshold.

## Judging

Every value must be within `1e-9` of the reference.

## Example

Two images, four objects, five detections:

```python
gt_boxes   = np.array([[0, 0, 10, 10], [20, 0, 30, 10], [0, 0, 10, 10], [20, 20, 40, 40]], float)
gt_image   = np.array([0, 0, 1, 1])
det_boxes  = np.array([[20, 0, 30, 6], [0, 1, 10, 10], [0, 0, 10, 10], [0, 0, 10, 10], [20, 0, 30, 10]], float)
det_image  = np.array([0, 0, 0, 1, 1])
det_scores = np.array([0.7, 0.8, 0.9, 0.6, 0.5])
solve(gt_boxes, gt_image, det_boxes, det_image, det_scores, np.array([0.5, 0.75]))   # [0.625, 0.375]
```

At $t = 0.5$, down the ranking:

```
rank  det  score  image  best free object   IoU        precision  recall
  1    2    0.9     0    gt 0               1.0   TP      1/1       1/4
  2    1    0.8     0    gt 1 (0 is taken)  0.0   FP      1/2       1/4
  3    0    0.7     0    gt 1               0.6   TP      2/3       2/4
  4    3    0.6     1    gt 2               1.0   TP      3/4       3/4
  5    4    0.5     1    gt 3               0.0   FP      3/5       3/4
```

The envelope is $p(r) = 1$ up to recall 1/4, then $3/4$ up to recall 3/4 (the dip to 2/3 is covered by the 3/4 reached later), then 0: gt 3 is never found. $\mathrm{AP} = 1/4 \cdot 1 + 2/4 \cdot 3/4 = 0.625$.

At $t = 0.75$, detection 0 (IoU 0.6) becomes a false positive, which leaves precision 1 at recall 1/4 and 2/4 at recall 2/4: $\mathrm{AP} = 1/4 \cdot 1 + 1/4 \cdot 2/4 = 0.375$. Detection 4 lies exactly on gt 1, which is now free, but gt 1 is in the other image.

## Note

- Match in ranking order, not in input order: detection 1 comes before detection 2 in the input, and would take gt 0 from it.
- $p(r)$ is a staircase that only steps where recall does, and a running maximum taken from the end of the ranking gives its heights.
- The scores repeat a lot. `np.argsort` is not stable unless you pass `kind="stable"`; Python's `sorted(..., reverse=True)` is.
- An IoU of exactly $t$ is a match. No box is empty, so the IoU needs no epsilon in its denominator, and one would turn such a match into a miss.
- This is the *all-point* AP of Pascal VOC since 2010. VOC 2007 averaged $p(r)$ at the 11 recalls 0, 0.1, …, 1, which gives another number. COCO reads $p(r)$ at 101 recalls and averages the AP over the thresholds 0.50, 0.55, …, 0.95, which is why the thresholds come as an array.
- Toolkits differ in step 2 as well. The VOC devkit compares a detection with its best object, taken or not, and calls it a false positive when that object is taken. The rule here, the best among the free ones, is COCO's, except that COCO breaks an IoU tie towards the larger index.
- Speed is not the point here and the time limit is generous. Still, a detection only ever meets the objects of its own image: comparing each detection with every object of the whole set is too slow, even as one numpy row per detection, and a full $D \times G$ IoU matrix does not fit in memory. Group the boxes by image; the IoUs do not depend on $t$.
