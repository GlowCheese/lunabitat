---
title: Separable Gaussian Blur
tier: 1
rating: 1100
tags: [filtering, gaussian, separable]
similar: [gaussian-kernel, conv2d-same]
skills: [gaussian-kernel, separable-filter, border-handling]
gist: Gaussian blur as two 1D passes with radius ceil(3σ) and reflect-101 borders.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 7]
---
Blur an image with a Gaussian of standard deviation $\sigma$, the way real libraries do it: as **two 1D passes**, first along rows, then along columns.

- Radius $r = \lceil 3\sigma \rceil$, so the 1D kernel has $2r + 1$ taps: $k[i] = \exp\!\left(-(i - r)^2 / (2\sigma^2)\right)$, normalised to sum to 1.
- Borders use **reflect** padding without repeating the edge pixel (`dcba|abcd|dcba`… is wrong; `dcb|abcd|cba` is right). This is numpy's `mode="reflect"` and OpenCV's default `BORDER_REFLECT_101`.

## Task

```python
def solve(image: np.ndarray, sigma: float) -> np.ndarray
```

- `image` has shape `(H, W)`, real values; $0.3 \le \sigma \le 10$; $\lceil 3\sigma \rceil < \min(H, W)$ and $H, W \le 1024$.
- Return the `(H, W)` blurred image.

## Example

```python
image = np.zeros((5, 5)); image[2, 2] = 1.0
out = solve(image, 0.5)            # r = 2, 1D kernel ≈ [0.0003, 0.1065, 0.7866, 0.1065, 0.0003]
out[2]                             # ≈ [0.0004, 0.0837, 0.6187, 0.0837, 0.0004]
```

## Note

A full 2D convolution with a $(2r+1)^2$ kernel costs $(2r+1)^2$ multiply-adds per pixel; two 1D passes cost $2(2r+1)$. For $\sigma = 10$ that is 3721 against 122: the 2D version will not fit in the time limit.
