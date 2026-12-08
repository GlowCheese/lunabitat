---
title: Blob Centroid and Orientation
tier: 1
rating: 1200
tags: [moments, shape, geometry]
similar: [connected-components]
skills: [image-moments]
gist: Centroid and major-axis angle of a binary shape from its moments.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 3]
---
**Image moments** summarise a shape in a few numbers: its area, where its centre is, and which way it points. They are the cheapest shape descriptors there are, and the basis of many classical recognisers.

For a binary mask, use `x` for the column index and `y` for the row index of each foreground pixel. With `N` foreground pixels:

```
cx = mean(x)            cy = mean(y)
μ20 = Σ (x − cx)²        μ02 = Σ (y − cy)²        μ11 = Σ (x − cx)(y − cy)
θ = ½ · atan2(2 μ11, μ20 − μ02)
```

`θ` is the angle (radians, in `(−π/2, π/2]`) of the shape's major axis measured from the x axis, positive towards increasing `y` (downwards in the image).

## Task

```python
def solve(mask: np.ndarray) -> np.ndarray
```

- `mask` has shape `(H, W)`, dtype `bool`, with at least 2 foreground pixels and a well-defined major axis, `1 ≤ H, W ≤ 2048`.
- Return `[cx, cy, θ]` as a `(3,)` array.

## Example

```python
mask = np.zeros((5, 5), bool)
mask[2, 0:5] = True          # a horizontal bar
solve(mask)                  # [2.0, 2.0, 0.0]
```

## Note

Mixing up rows and columns is the classic bug here: `np.nonzero` returns `(rows, cols)`, that is `(y, x)`.
