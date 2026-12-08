---
title: Robust Line Fitting
tier: 2
rating: 1400
tags: [pipeline, ransac, robust-estimation, geometry]
similar: [hough-lines]
skills: [ransac, total-least-squares]
gist: Fit a line to 2D points of which 30 to 60% are outliers, within 1 degree.
composer: Opus 5.5
tables: [points]
samples: [0]
---
Least squares is wrecked by a single far-away outlier. **RANSAC** is robust: repeatedly fit a model to a tiny random sample, count how many points agree with it, keep the best, then refine on the points that agreed.

You get 2D points. Between 40% and 70% of them lie close to one line (noise of about half a unit); the rest are scattered uniformly over the square $[0, 100]^2$. Find the line.

Return it as $(a, b, c)$ with $a^2 + b^2 = 1$, meaning the line $a \cdot x + b \cdot y + c = 0$. The sign of the triple does not matter.

## Task

```python
def solve(points: np.ndarray) -> np.ndarray
```

- `points` has shape `(N, 2)`, $50 \le N \le 5000$, coordinates $(x, y)$ in $[0, 100]$.
- Return a `(3,)` array.

## Judging

Accepted if the angle between your line and the true one is under 1°, and the true line's point nearest to $(50, 50)$ is within 1 unit of your line.

## Note

After RANSAC picks the inliers, refit with **total** least squares (the line through their mean along their main direction, the top eigenvector of the covariance) rather than $y = mx + q$, which cannot represent vertical lines.
