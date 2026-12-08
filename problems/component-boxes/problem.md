---
title: Bounding Boxes of Labels
tier: 1
rating: 1100
tags: [segmentation, vectorization, detection]
similar: [connected-components]
skills: [region-stats, scatter-add]
gist: Inclusive bounding box of every label of a label map, all in one pass.
composer: Opus 5.5
tolerance: 0
tables: [expected]
samples: [0, 7]
---
After labelling connected components, you usually want each one's **bounding box**: to crop it, filter it by size, or report a detection.

Label 0 is background; the other labels are exactly $1, \dots, K$ (every one appears at least once). For label $k$, return $[x_0, y_0, x_1, y_1]$: the smallest and largest column and row containing it, **inclusive**.

## Task

```python
def solve(labels: np.ndarray) -> np.ndarray
```

- `labels` has shape `(H, W)`, non-negative integers, $1 \le H, W \le 2048$, $1 \le K \le 20\,000$.
- Return a `(K, 4)` integer array; row $k - 1$ is the box of label $k$.

## Example

```python
labels = np.array([[1, 1, 0],
                   [0, 2, 2],
                   [0, 0, 2]])
solve(labels)   # [[0, 0, 1, 0],
                #  [1, 1, 2, 2]]
```

## Note

Scanning the image once per label (`labels == k`) is $K$ full passes: with 20 000 labels, far too slow. One pass is enough: `np.minimum.at` and `np.maximum.at` (or sorting the pixels by label) gather every box at once.
