---
title: Affine Warp
tier: 1
rating: 1500
tags: [geometry, interpolation, resampling]
similar: [bilinear-resize, homography-dlt]
skills: [affine-transform, inverse-mapping, bilinear-interpolation]
gist: Warp an image with a 2x3 affine matrix by inverse mapping and bilinear interpolation, zero outside.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 6]
---
Rotate, scale, shear or shift an image with one 2×3 matrix. The trick every library uses is **inverse mapping**: for each *output* pixel, ask where it comes from in the input and interpolate there. Mapping input pixels forward leaves holes.

$M$ maps input coordinates to output coordinates: $[x', y']^\top = M\,[x, y, 1]^\top$, with $x$ the column and $y$ the row, pixel centres at integer coordinates. The output has the same size as the input.

For each output pixel $(x', y')$, find its source $(x, y)$ with the inverse of $M$. If $x < 0$, $x > W - 1$, $y < 0$ or $y > H - 1$, the output is 0. Otherwise interpolate bilinearly from $x_0 = \lfloor x \rfloor$, $x_1 = \min(x_0 + 1, W - 1)$ and likewise for $y$, as in `bilinear-resize`.

## Task

```python
def solve(image: np.ndarray, M: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, values in $[0, 1]$, $1 \le H, W \le 1024$; `M` is `(2, 3)` and invertible.
- Return the `(H, W)` warped image.

## Example

```python
image = np.arange(9, dtype=float).reshape(3, 3)
M = np.array([[1, 0, 1], [0, 1, 0]], float)     # shift right by one pixel
solve(image, M)
# [[0, 0, 1],
#  [0, 3, 4],
#  [0, 6, 7]]
```

## Note

Invert $M$ by appending the row `[0, 0, 1]` to make it 3×3. Compute the source coordinates of all output pixels at once with `np.meshgrid`.
