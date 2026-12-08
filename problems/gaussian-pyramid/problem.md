---
title: Gaussian Pyramid
tier: 1
rating: 1100
tags: [multiscale, filtering, resampling]
similar: [gaussian-blur, nearest-resize]
skills: [image-pyramid, separable-filter, border-handling]
gist: Reduce an image several levels with the 5-tap blur and 2x subsampling (pyrDown).
composer: Opus 5.5
tolerance: 1e-9
samples: [0, 7]
---
Many algorithms (feature detection, optical flow, blending) look at an image at several scales. The **Gaussian pyramid** builds them by repeatedly blurring and halving. Halving without blurring first would alias: fine stripes turn into fake coarse patterns.

One level of reduction:

1. Blur with the separable 5-tap kernel `[1, 4, 6, 4, 1] / 16`, first along rows, then along columns, with **reflect** padding without repeating the edge (`np.pad(…, mode="reflect")`, OpenCV's `BORDER_REFLECT_101`).
2. Keep the pixels with even row and even column indices: `blurred[::2, ::2]`.

Apply it `levels` times and return the final image. (This matches OpenCV's `pyrDown`.)

## Task

```python
def solve(image: np.ndarray, levels: int) -> np.ndarray
```

- `image` has shape `(H, W)`, real values; $1 \le \texttt{levels} \le 6$; every image being reduced is at least 3 pixels on each side; $H, W \le 2048$.
- Return the image after `levels` reductions, of shape `(ceil(H / 2^levels), ceil(W / 2^levels))` (rounding up at every level).

## Example

```python
image = np.zeros((5, 5)); image[2, 2] = 256.0
solve(image, 1)
# [[ 4, 12,  4],
#  [12, 36, 12],
#  [ 4, 12,  4]]
```

The centre is $256 \cdot (6/16)^2$. The corners are 4 rather than 1 because reflect padding folds the spike back in at the border: count where the mirrored samples land.
