---
title: Box Filter in Linear Time
tier: 1
rating: 1000
tags: [filtering, integral-image, prefix-sums]
similar: [conv2d-same]
skills: [integral-image, border-handling]
gist: Mean filter of any radius in O(HW), averaging only the part of each window inside the image.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 8]
---
A box filter replaces each pixel by the mean of the $(2r+1) \times (2r+1)$ window around it. Near the border, the window is cut by the image edge and the mean is taken **only over the pixels inside the image**.

Summing every window directly costs $O(H \cdot W \cdot r^2)$, far too slow for large radii. The **integral image** (2D prefix sums) gives the sum of any rectangle in $O(1)$, so the whole filter runs in $O(H \cdot W)$, whatever $r$ is. The same trick powers the Viola–Jones face detector.

## Task

```python
def solve(image: np.ndarray, r: int) -> np.ndarray
```

- `image` has shape `(H, W)`, values in $[0, 1]$, $1 \le H, W \le 2000$; $0 \le r \le 200$.
- Return the `(H, W)` filtered image.

## Example

```python
image = np.array([[1, 2, 3], [4, 5, 6]], float)
solve(image, 1)  # [[3, 3.5, 4], [3, 3.5, 4]]
```

## Note

Pad the prefix-sum array with one row and one column of zeros: the four-corner formula then needs no special cases.
