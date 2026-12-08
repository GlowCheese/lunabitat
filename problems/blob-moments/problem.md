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

For a binary mask, use $x$ for the column index and $y$ for the row index of each foreground pixel. With $N$ foreground pixels, sums running over them:

$$
c_x = \frac{1}{N}\sum x \qquad c_y = \frac{1}{N}\sum y
$$

$$
\mu_{20} = \sum (x - c_x)^2 \qquad \mu_{02} = \sum (y - c_y)^2 \qquad \mu_{11} = \sum (x - c_x)(y - c_y)
$$

$$
\theta = \tfrac{1}{2}\operatorname{atan2}\!\left(2\mu_{11},\ \mu_{20} - \mu_{02}\right)
$$

$\theta$ is the angle (radians, in $(-\pi/2, \pi/2]$) of the shape's major axis measured from the $x$ axis, positive towards increasing $y$ (downwards in the image).

## Task

```python
def solve(mask: np.ndarray) -> np.ndarray
```

- `mask` has shape `(H, W)`, dtype `bool`, with at least 2 foreground pixels and a well-defined major axis, $1 \le H, W \le 2048$.
- Return $[c_x, c_y, \theta]$ as a `(3,)` array.

## Example

```python
mask = np.zeros((5, 5), bool)
mask[2, 0:5] = True          # a horizontal bar
solve(mask)                  # [2.0, 2.0, 0.0]
```

## Note

Mixing up rows and columns is the classic bug here: `np.nonzero` returns `(rows, cols)`, that is `(y, x)`.
