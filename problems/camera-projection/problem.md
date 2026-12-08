---
title: Pinhole Camera Projection
tier: 1
rating: 1100
tags: [geometry, camera, 3d]
skills: [pinhole-camera, homogeneous-coordinates]
gist: Project 3D world points to pixel coordinates through K (R X + t).
composer: Opus 5.5
tolerance: 1e-6
tables: [points, K, R, expected]
samples: [0, 1]
---
Every 3D vision method starts from the pinhole model: a world point $X$ is moved into the camera frame by a rotation $R$ and translation $t$, then projected through the intrinsic matrix $K$:

$$
[u', v', w']^\top = K (R X + t) \qquad \text{pixel} = \left(\frac{u'}{w'}, \frac{v'}{w'}\right)
$$

$K = \begin{bmatrix} f_x & s & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}$ holds the focal lengths, skew and principal point.

## Task

```python
def solve(points: np.ndarray, K: np.ndarray, R: np.ndarray, t: np.ndarray) -> np.ndarray
```

- `points` has shape `(N, 3)`, $1 \le N \le 1\,000\,000$; `K`, `R` are `(3, 3)` (`R` is a rotation), `t` is `(3,)`.
- Every point lies in front of the camera ($w' > 0$).
- Return an `(N, 2)` array of pixel coordinates $(u, v)$.

## Example

```python
K = np.array([[100, 0, 50], [0, 100, 40], [0, 0, 1]], float)
solve(np.array([[0, 0, 5], [1, 2, 10]], float), K, np.eye(3), np.zeros(3))
# [[50, 40], [60, 60]]
```

## Note

With `points` stored as rows, $R X$ for all points at once is `points @ R.T`.
