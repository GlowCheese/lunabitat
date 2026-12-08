---
title: Non-Maximum Suppression
tier: 1
rating: 1200
tags: [detection, greedy]
similar: [box-iou]
skills: [nms, iou]
gist: Greedy non-maximum suppression of scored boxes, returning the kept indices in order.
composer: Opus 5.5
tables: [boxes]
samples: [0, 5]
---
An object detector usually returns many overlapping boxes for the same object. **NMS** keeps the best box and drops the boxes that overlap it too much.

The standard greedy algorithm:

1. Sort the boxes by `scores` in descending order. Boxes with equal scores keep their index order (smaller index first).
2. Take the first box that has not been removed and keep it.
3. Remove every remaining box whose IoU with the kept box is **strictly greater** than `iou_threshold`.
4. Repeat from step 2 until no boxes are left.

Boxes are $[x_1, y_1, x_2, y_2]$; IoU is defined as in `box-iou` (zero-area union gives IoU 0).

## Task

```python
def solve(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float) -> np.ndarray
```

- `boxes` has shape `(N, 4)`, `scores` has shape `(N,)`, $1 \le N \le 3000$, $0 \le \texttt{iou\_threshold} \le 1$.
- Return an integer array with the **indices** of the kept boxes, in the order they were kept (descending score).

## Example

```python
boxes = np.array([[0, 0, 10, 10], [1, 1, 11, 11], [20, 20, 30, 30]])
scores = np.array([0.9, 0.8, 0.7])
solve(boxes, scores, 0.5)  # [0, 2]  (IoU of boxes 0 and 1 is 81/119 > 0.5)
```

## Note

Mind "strictly greater": a box whose IoU equals the threshold is **not** removed.
