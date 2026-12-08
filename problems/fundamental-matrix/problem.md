---
title: Fundamental Matrix from Point Matches
tier: 1
rating: 1700
tags: [geometry, stereo, linear-algebra, svd]
similar: [homography-dlt, camera-projection]
skills: [epipolar-geometry, svd-least-squares, point-normalization]
gist: Estimate the fundamental matrix from 8 to 500 noisy point matches with the normalised 8-point algorithm, rank 2 enforced.
composer: Fable 5.2
reviewer: Opus 5.5
samples: [0, 1]
---
Take two photos of the same scene from two different places. A point $x$ of the first photo does not tell you where it appears in the second (that depends on its depth), but it does confine it to a line there: its **epipolar line**. One 3×3 matrix holds this whole relation between the two views, the **fundamental matrix** $F$. For every match $x \leftrightarrow x'$, written in homogeneous pixel coordinates $[x, y, 1]^\top$,

$$
x'^\top F x = 0
$$

- $F x$ is the epipolar line of $x$ in image 2: a triple $(a, b, c)$ meaning $a \cdot x + b \cdot y + c = 0$, and $x'$ lies on it. $F^\top x'$ is the line of $x'$ in image 1.
- All the epipolar lines of an image meet in one point, the **epipole** (where the other camera would appear). That makes $F$ singular: it has **rank 2**.
- $F$ has no fixed scale: any multiple of it describes the same geometry.

$F$ is where stereo, structure from motion and the rejection of false matches all start, and it needs no knowledge of the cameras, only matches. The **normalised 8-point algorithm** estimates it from $N \ge 8$ of them:

1. **Normalise** each image's points on their own, as for a homography: $T$ moves the centroid of `pts1` to the origin and scales them so that their mean distance to the origin is $\sqrt{2}$; $T'$ does the same for `pts2`. Work with $\hat{x} = T x$ and $\hat{x}' = T' x'$.
2. **Solve linearly.** Each match gives one linear equation $\hat{x}'^\top \hat{F} \hat{x} = 0$ in the 9 entries of $\hat{F}$. Stack them into an $N \times 9$ matrix $A$ and take the unit vector $f$ minimising $\lVert A f \rVert$: the right singular vector of the smallest singular value.
3. **Enforce rank 2.** With noise, that $\hat{F}$ has full rank. Replace it by the closest rank-2 matrix: in its SVD $\hat{F} = U \operatorname{diag}(\sigma_1, \sigma_2, \sigma_3) V^\top$, set $\sigma_3 = 0$.
4. **Denormalise**, so that the result works on the original pixel coordinates.

## Task

```python
def solve(pts1: np.ndarray, pts2: np.ndarray) -> np.ndarray
```

- `pts1`, `pts2` have shape `(N, 2)`, $8 \le N \le 500$: `pts1[i] = (x, y)` in image 1 matches `pts2[i]` in image 2. Coordinates are pixels, from about 0 to 4000.
- The matches come from two pinhole cameras at different places, possibly with different intrinsics, looking at a scene that is not flat, so $F$ exists and is unique up to scale. Some tests add noise to both images, with a standard deviation of up to 2 pixels. There are no false matches.
- Return $F$ as a `(3, 3)` float64 array, at any non-zero scale, with image 1 on the right: $x'^\top F x = 0$ for $x$ from `pts1` and $x'$ from `pts2`.

## Judging

The entries of $F$ are not compared, since its scale is free. Your $F$ is accepted if both hold:

- **Rank 2.** Take your $F$ back to the normalised coordinates of step 1, $\hat{F} = T'^{-\top} F T^{-1}$. Its singular values $\sigma_1 \ge \sigma_2 \ge \sigma_3$ must satisfy $\sigma_3 \le 10^{-9} \cdot \sigma_1$. (In pixel coordinates the entries of $F$ differ by many orders of magnitude, and so would its singular values whatever its rank.)
- **Epipolar distance.** For a match $x \leftrightarrow x'$, let $l' = F x$, $l = F^\top x'$ and

  $$
  d = \tfrac{1}{2} \cdot \left( \frac{|x'^\top F x|}{\sqrt{{l'_1}^2 + {l'_2}^2}} + \frac{|x'^\top F x|}{\sqrt{l_1^2 + l_2^2}} \right)
  $$

  the distance in pixels from $x'$ to its epipolar line and from $x$ to its own, averaged. The mean of $d$ over the given matches must be at most $1.1 \times$ that of the reference solution plus $10^{-6}$ pixels.

The reference follows the four steps literally. With few noisy matches the result depends on details such as the normalisation; the 1.1× margin absorbs another sound normalisation, not a skipped or misplaced step.

## Example

```python
pts1 = np.array([[2, 1], [6, 1], [9, 2], [4, 4], [8, 5], [1, 6], [5, 7], [9, 8]], float)
pts2 = np.array([[1, 1], [3, 1], [7, 2], [0, 4], [7, 5], [-1, 6], [2, 7], [8, 8]], float)
solve(pts1, pts2)  # a multiple of [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
```

Every point keeps its row and only moves sideways: a rectified stereo pair. Indeed $x'^\top F x = y' - y$, and the epipolar line of $(x, y)$ is $F x = (0, 1, -y)$, the row $y' = y$.

## Note

- The denormalisation is not the homography's. Substitute $\hat{x} = T x$ and $\hat{x}' = T' x'$ into $\hat{x}'^\top \hat{F} \hat{x} = 0$ and read off what stands between $x'^\top$ and $x$.
- In the example `F[2, 2] = 0`. Fixing one entry to 1 and solving ordinary least squares for the other 8 breaks whenever that entry is zero or small; the unit-norm constraint treats all 9 alike.
- With exactly 8 matches $A$ is $8 \times 9$: make sure the vector you take is its null vector.
