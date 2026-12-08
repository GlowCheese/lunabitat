---
title: IoU of Two Box Sets
tier: 1
rating: 800
tags: [detection, geometry, vectorization]
skills: [iou, broadcasting]
gist: Pairwise IoU matrix between two sets of axis-aligned boxes.
composer: Opus 5.5
tolerance: 1e-6
tables: [a, b]
samples: [0, 4]
---
**IoU** (Intersection over Union) measures how much two boxes overlap: the area of their intersection divided by the area of their union. It is the basic yardstick of object detection: it scores predictions, matches predictions to labels, and drives NMS.

Each box is $[x_1, y_1, x_2, y_2]$ with $x_1 \le x_2$ and $y_1 \le y_2$ (real coordinates of the top-left and bottom-right corners). The area of a box is $(x_2 - x_1)(y_2 - y_1)$.

## Task

```python
def solve(a: np.ndarray, b: np.ndarray) -> np.ndarray
```

- `a` has shape `(N, 4)`, `b` has shape `(M, 4)`, $1 \le N, M \le 2000$.
- Return an `(N, M)` array whose element `[i, j]` is the IoU of `a[i]` and `b[j]`.
- If the union has zero area, the IoU is 0.

## Example

```python
a = np.array([[0, 0, 2, 2]])
b = np.array([[1, 1, 3, 3], [5, 5, 6, 6]])
solve(a, b)  # [[0.142857..., 0.0]]  (intersection 1, union 7)
```

## Note

When two boxes do not overlap, the width or height of their "intersection" comes out negative. With $N$ and $M$ up to 2000, two Python loops are far too slow: use numpy broadcasting.
