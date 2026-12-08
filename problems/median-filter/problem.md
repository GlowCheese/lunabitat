---
title: Median Filter
tier: 1
rating: 1200
tags: [filtering, nonlinear, denoising]
similar: [box-filter]
skills: [rank-filter, border-handling, sliding-windows]
gist: Median filter of radius 1 or 2 with replicate padding.
composer: Opus 5.5
tolerance: 1e-9
samples: [0, 8]
---
A mean filter smears salt-and-pepper noise around; a **median** filter removes it while keeping edges sharp, because one extreme pixel cannot move the median of its window.

Replace every pixel by the median of the $(2r+1) \times (2r+1)$ window around it. Pixels outside the image take the value of the nearest border pixel (replicate padding). The window always has an odd number of values, so the median is one of them.

## Task

```python
def solve(image: np.ndarray, r: int) -> np.ndarray
```

- `image` has shape `(H, W)`, real values, $1 \le H, W \le 1024$; $r \in \{1, 2\}$.
- Return the `(H, W)` filtered image.

## Example

```python
image = np.array([[1, 1, 1], [1, 9, 1], [1, 1, 1]], float)
solve(image, 1)  # all ones: the outlier is gone
```

## Note

Calling `np.median` once per pixel is far too slow for a 1024×1024 image. Stack the $(2r+1)^2$ shifted copies of the image and take the median along the new axis in one call.
