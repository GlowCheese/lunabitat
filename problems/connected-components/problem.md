---
title: Connected Components
tier: 1
rating: 1500
tags: [segmentation, graphs, bfs]
skills: [connected-components]
gist: Label the 4-connected components of a binary mask, numbered by first pixel in raster order.
composer: Opus 5.5
label_maps: [expected]
samples: [0, 9]
---
After thresholding, the next step is almost always "find the separate blobs". Label every **4-connected** component of foreground pixels: two foreground pixels are connected if they share an edge (up, down, left, right), not just a corner.

- Background pixels get label 0.
- Components get labels $1, 2, \dots, K$ in the order their **first pixel** appears in raster order (row by row, left to right).

## Task

```python
def solve(mask: np.ndarray) -> np.ndarray
```

- `mask` has shape `(H, W)`, dtype `bool`, $1 \le H, W \le 512$.
- Return an `(H, W)` integer array of labels.

## Example

```python
mask = np.array([[1, 1, 0, 1],
                 [0, 0, 0, 1],
                 [1, 0, 1, 0]], bool)
solve(mask)
# [[1, 1, 0, 2],
#  [0, 0, 0, 2],
#  [3, 0, 4, 0]]      (the diagonal neighbours 2 and 4 are not connected)
```

## Note

A breadth-first search from each unlabelled foreground pixel works. Scanning pixels in raster order and starting a new label at each unlabelled one gives the required numbering for free. Keep the queue in a `collections.deque` and the labels in a Python list of lists if numpy indexing per pixel feels slow.
