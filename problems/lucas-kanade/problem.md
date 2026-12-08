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

Suppose the patch around a point keeps its brightness while it moves by a small $(u, v)$: $\texttt{frame2}[y + v, x + u] \approx \texttt{frame1}[y, x]$. To first order this gives one equation per pixel, the **brightness constancy** equation

$$
I_x \cdot u + I_y \cdot v + I_t = 0
$$

with the derivatives taken exactly as

$$
I_x[y, x] = \frac{\texttt{frame1}[y, x+1] - \texttt{frame1}[y, x-1]}{2}
$$

$$
I_y[y, x] = \frac{\texttt{frame1}[y+1, x] - \texttt{frame1}[y-1, x]}{2}
$$

$$
I_t[y, x] = \texttt{frame2}[y, x] - \texttt{frame1}[y, x]
$$

One equation cannot give two unknowns. So take every pixel of the $(2r+1) \times (2r+1)$ window centred on the point, assume they all share the same $(u, v)$, and solve their equations by least squares. With $S_{ab}$ the sum of $I_a \cdot I_b$ over the window (every pixel weighs 1), the normal equations are

$$
\begin{bmatrix} S_{xx} & S_{xy} \\ S_{xy} & S_{yy} \end{bmatrix} \begin{bmatrix} u \\ v \end{bmatrix} = -\begin{bmatrix} S_{xt} \\ S_{yt} \end{bmatrix}
$$

The matrix is the structure tensor of `harris-response`, and it decides whether the answer can be trusted. Its smallest eigenvalue is

$$
\lambda_\text{min} = \frac{S_{xx} + S_{yy}}{2} - \sqrt{\left(\frac{S_{xx} - S_{yy}}{2}\right)^2 + S_{xy}^2}
$$

- If $\lambda_\text{min} < \texttt{min\_eig}$, the window does not pin the motion down: the flow of that point is $(0, 0)$.
- Otherwise the flow is the solution $(u, v)$ of the system: one step, no iteration, no pyramid.

## Task

```python
def solve(frame1: np.ndarray, frame2: np.ndarray, points: np.ndarray, r: int, min_eig: float) -> np.ndarray
```

- `frame1`, `frame2` have the same shape `(H, W)`, finite real values, $2r + 3 \le H, W \le 1024$.
- $1 \le r \le 10$, $\texttt{min\_eig} > 0$.
- `points` has shape `(N, 2)`, $1 \le N \le 400\,000$. Each row is an integer pixel $(x, y)$, $x$ being the column, with $r + 1 \le x \le W - r - 2$ and $r + 1 \le y \le H - r - 2$: every pixel of the window has its four neighbours inside the image. Points may repeat.
- Return an `(N, 2)` array: row $i$ is the flow $(u, v)$ of `points[i]`, $u$ along $x$ (columns) and $v$ along $y$ (rows).

## Judging

Each value must be within $10^{-6}$ of the reference (relative to it when it is larger than 1). In every test, $\lambda_\text{min}$ of every point differs from `min_eig` by more than 2%, so rounding never decides which case a point falls in.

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

In the first call $I_x = y$, $I_y = x$ and $I_t = -0.5 \cdot y$: every pixel's equation $y \cdot u + x \cdot v = 0.5 \cdot y$ is satisfied by $(0.5, 0)$, and around `(3, 3)` the matrix `[[87, 81], [81, 87]]` has $\lambda_\text{min} = 6 \ge 1$. In the second call $I_x = 2$, $I_y = 0$: the matrix is `[[36, 0], [0, 0]]`, $\lambda_\text{min} = 0$, and no value of $v$ is better than another.

## Note

That second case is the **aperture problem**. Through a small window, a straight edge shows only the part of its motion that is across the edge; sliding along itself changes nothing. Only a window holding gradients in two directions, a corner or some texture, fixes both $u$ and $v$. This is why trackers choose their points with the very same eigenvalue ("good features to track").

Summing each point's window in a Python loop is too slow at 400 000 points, and so is gathering every window at once (at $r = 10$ that is 441 values per point). Each of the five sums is a box filter of one whole image, computed with running sums so that its cost does not grow with $r$; the points only have to pick their values out of the result.
