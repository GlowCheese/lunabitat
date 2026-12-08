---
title: Homography from Point Matches
tier: 1
rating: 1600
tags: [geometry, homography, linear-algebra, svd]
skills: [homography, svd-least-squares, point-normalization, homogeneous-coordinates]
gist: Estimate a homography from 4 to 500 noisy point matches with the normalised DLT.
composer: Opus 5.5
tables: [src, dst, expected]
samples: [0, 1]
---
A **homography** is a 3×3 matrix $H$ that maps points of one plane to another seen from a different viewpoint: a document photographed at an angle, a football pitch seen from the stands, two photos stitched into a panorama. In homogeneous coordinates, $[x', y', w']^\top = H\,[x, y, 1]^\top$, and the image point is $(x'/w', y'/w')$.

Given $N \ge 4$ matched points $\texttt{src}[i] \to \texttt{dst}[i]$, estimate $H$ with the **Direct Linear Transform**: each match gives two linear equations in the 9 entries of $H$; stack them into a $2N \times 9$ matrix $A$ and take the unit vector $h$ minimising $\lVert A h \rVert$ (the right singular vector of the smallest singular value). Normalising the points first (Hartley normalisation) makes the result far more stable.

## Task

```python
def solve(src: np.ndarray, dst: np.ndarray) -> np.ndarray
```

- `src`, `dst` have shape `(N, 2)`, $4 \le N \le 500$, coordinates up to a few thousand pixels. Some tests add small noise to `dst`. No three of the first four points are collinear.
- Return a `(3, 3)` array, scaled so that `H[2, 2] = 1`.

## Judging

Your $H$ is accepted if its reprojection RMSE on the given matches, $\sqrt{\operatorname{mean} \lVert \operatorname{project}(H, \texttt{src}) - \texttt{dst} \rVert^2}$, is at most $1.01 \times$ that of the reference solution plus $10^{-6}$ pixels, and `H[2, 2] = 1` within $10^{-6}$.

## Example

```python
src = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
dst = np.array([[0, 0], [2, 0], [2, 2], [0, 2]], float)
solve(src, dst)  # [[2, 0, 0], [0, 2, 0], [0, 0, 1]]
```

## Note

An affine transform (6 parameters) cannot represent perspective: parallel lines stay parallel. Which entries of $H$ make lines converge?
