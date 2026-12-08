---
title: Lucas–Kanade Flow
tier: 1
rating: 1600
tags: [motion, gradient, least-squares]
similar: [harris-response, image-shift]
skills: [optical-flow, structure-tensor, least-squares, image-gradient, integral-image]
gist: Optical flow at given points by one Lucas-Kanade step, (0, 0) where the structure tensor's smallest eigenvalue is too small.
composer: Fable 5.2
reviewer: Opus 5.5
tolerance: 1e-6
tl_factor: 7
tl_min: 1
tables: [points, expected]
samples: [0, 2]
---
Between two video frames, where did each point go? That displacement, the **optical flow**, is what trackers, video stabilisers and visual odometry are built on. The Lucas–Kanade method estimates it from gradients alone, with no search.

Suppose the patch around a point keeps its brightness while it moves by a small `(u, v)`: `frame2[y + v, x + u] ≈ frame1[y, x]`. To first order this gives one equation per pixel, the **brightness constancy** equation

```
Ix·u + Iy·v + It = 0
```

with the derivatives taken exactly as

```
Ix[y, x] = (frame1[y, x+1] − frame1[y, x−1]) / 2
Iy[y, x] = (frame1[y+1, x] − frame1[y−1, x]) / 2
It[y, x] =  frame2[y, x]   − frame1[y, x]
```

One equation cannot give two unknowns. So take every pixel of the `(2r+1) × (2r+1)` window centred on the point, assume they all share the same `(u, v)`, and solve their equations by least squares. With `Sab` the sum of `Ia·Ib` over the window (every pixel weighs 1), the normal equations are

```
| Sxx  Sxy | | u |     | Sxt |
| Sxy  Syy | | v | = − | Syt |
```

The matrix is the structure tensor of `harris-response`, and it decides whether the answer can be trusted. Its smallest eigenvalue is

```
λmin = (Sxx + Syy) / 2 − sqrt(((Sxx − Syy) / 2)² + Sxy²)
```

- If `λmin < min_eig`, the window does not pin the motion down: the flow of that point is `(0, 0)`.
- Otherwise the flow is the solution `(u, v)` of the system: one step, no iteration, no pyramid.

## Task

```python
def solve(frame1: np.ndarray, frame2: np.ndarray, points: np.ndarray, r: int, min_eig: float) -> np.ndarray
```

- `frame1`, `frame2` have the same shape `(H, W)`, finite real values, `2r + 3 ≤ H, W ≤ 1024`.
- `1 ≤ r ≤ 10`, `min_eig > 0`.
- `points` has shape `(N, 2)`, `1 ≤ N ≤ 400 000`. Each row is an integer pixel `(x, y)`, `x` being the column, with `r + 1 ≤ x ≤ W − r − 2` and `r + 1 ≤ y ≤ H − r − 2`: every pixel of the window has its four neighbours inside the image. Points may repeat.
- Return an `(N, 2)` array: row `i` is the flow `(u, v)` of `points[i]`, `u` along `x` (columns) and `v` along `y` (rows).

## Judging

Each value must be within `1e-6` of the reference (relative to it when it is larger than 1). In every test, `λmin` of every point differs from `min_eig` by more than 2%, so rounding never decides which case a point falls in.

## Example

```python
x, y = np.meshgrid(np.arange(7.0), np.arange(7.0))

frame1 = x * y                # brightness changes along x and along y
frame2 = (x - 0.5) * y        # the same pattern, 0.5 pixel to the right
solve(frame1, frame2, np.array([[3, 3], [2, 4]]), 1, 1.0)   # [[0.5, 0], [0.5, 0]]

frame1 = 2 * x                # a ramp: brightness changes along x only
frame2 = 2 * (x - 0.5)        # 0.5 pixel to the right... or that and any amount up or down
solve(frame1, frame2, np.array([[3, 3]]), 1, 1.0)           # [[0, 0]]
```

In the first call `Ix = y`, `Iy = x` and `It = −0.5·y`: every pixel's equation `y·u + x·v = 0.5·y` is satisfied by `(0.5, 0)`, and around `(3, 3)` the matrix `[[87, 81], [81, 87]]` has `λmin = 6 ≥ 1`. In the second call `Ix = 2`, `Iy = 0`: the matrix is `[[36, 0], [0, 0]]`, `λmin = 0`, and no value of `v` is better than another.

## Note

That second case is the **aperture problem**. Through a small window, a straight edge shows only the part of its motion that is across the edge; sliding along itself changes nothing. Only a window holding gradients in two directions, a corner or some texture, fixes both `u` and `v`. This is why trackers choose their points with the very same eigenvalue ("good features to track").

Summing each point's window in a Python loop is too slow at 400 000 points, and so is gathering every window at once (at r = 10 that is 441 values per point). Each of the five sums is a box filter of one whole image, computed with running sums so that its cost does not grow with `r`; the points only have to pick their values out of the result.
