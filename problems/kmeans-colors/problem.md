---
title: K-Means Colour Quantisation
tier: 1
rating: 1200
tags: [segmentation, clustering, color]
similar: [color-histogram, otsu-threshold, box-iou]
skills: [kmeans, broadcasting]
gist: Lloyd's k-means on the RGB pixels of an image, from given centres for a fixed number of iterations; each pixel painted with the mean colour of its cluster.
composer: Fable 5.2
reviewer: Opus 5.5
tables: [centers]
samples: [0, 17]
tl_factor: 30
---
A photo holds tens of thousands of different colours, yet a handful of them is often enough to tell its regions apart. **K-means** finds such a palette: $K$ colours, each one the mean of the pixels that are nearer to it than to any other. Painting every pixel with its palette colour is **colour quantisation**, the way a GIF gets down to 256 colours. The map of which pixel took which colour is the simplest segmentation there is: where `otsu-threshold` cuts a grey histogram in two, k-means cuts a cloud of colours in $K$.

The pixels are $N = H \cdot W$ points $x_i$ of RGB space, and the palette starts as the given centres $c_0, \dots, c_{K-1}$. One **iteration** of Lloyd's algorithm has two steps.

**Assign.** Every pixel joins its nearest centre, by squared Euclidean distance over the three channels:

$$\ell_i = \arg\min_k \lVert x_i - c_k \rVert^2$$

If several centres are equally near, the pixel joins the one with the **smallest index** $k$.

**Update.** Every centre moves to the mean colour of the pixels that have just joined it. With $S_k$ the set of pixels whose label is $k$:

$$c_k = \frac{1}{|S_k|} \sum_{i \in S_k} x_i$$

A centre that no pixel joined **stays where it is**: at its current position, which need not be the initial one. It is neither dropped nor moved elsewhere, and it may win pixels in a later iteration.

Run exactly `iters` iterations, then **paint**: output pixel $i$ is the centre $c_k$ of its label $k = \ell_i$, with the labels of the last assign step and the centres of the last update step. So every pixel gets the mean colour of the cluster it ended in. No assign step follows the last update.

**Why these two steps.** Both work on the same cost, the total squared error of painting each pixel with its centre:

$$J = \sum_i \lVert x_i - c_k \rVert^2 \quad \text{with } k = \ell_i$$

With the centres fixed, the nearest centre is the best label for a pixel. With the labels fixed, the mean is the point with the smallest sum of squared distances to a set. Neither step can raise $J$, and there are finitely many ways to label the pixels, so the labels stop changing after some iteration. From then on nothing moves: stopping early at that point gives the same answer as running all `iters` iterations.

## Task

```python
def solve(image: np.ndarray, centers: np.ndarray, iters: int) -> np.ndarray
```

- `image` has shape `(H, W, 3)`, dtype `uint8`, $1 \le H, W \le 1024$.
- `centers` has shape `(K, 3)`, dtype `float64`, $1 \le K \le 256$: the initial centres. Their values are whole numbers in `[0, 255]`. They are often colours of the image, but need not be, and two of them may be equal.
- $1 \le$ `iters` $\le 10$, and $H \cdot W \cdot K \le 2.3 \cdot 10^7$.
- Return the painted image: shape `(H, W, 3)`, dtype `float64`, not rounded. Do all the arithmetic in `float64`.

## Judging

Every value must be within $10^{-6} \cdot \max(1, |v|)$ of the reference value $v$.

Rounding never decides an assignment in the tests, so the formula above and any rearrangement of it give the same labels in `float64`. Whenever centres are exactly equally near a pixel, their coordinates are whole numbers, and `float64` computes such distances exactly: the tie is a real tie, and the smallest index wins. In every other case the nearest centre beats the second nearest by more than $10^{-4}$ in squared distance, while rounding errors here stay below $10^{-9}$.

## Example

```python
image = np.array([[[0, 0, 0], [20, 40, 0], [60, 120, 0], [100, 200, 0]]], np.uint8)   # 1 × 4 pixels
centers = np.array([[0, 0, 0], [20, 40, 0]], float)
solve(image, centers, 2)
# [[[10, 20, 0], [10, 20, 0], [80, 160, 0], [80, 160, 0]]]
```

Iteration 1: only pixel 0 is nearest to centre 0, so the labels are `[0, 1, 1, 1]` and the centres move to `(0, 0, 0)` and `(60, 120, 0)`.

Iteration 2: pixel 1 is now at squared distance `20² + 40² = 2000` from centre 0 and `40² + 80² = 8000` from centre 1, and changes sides. The labels are `[0, 0, 1, 1]` and the centres move to `(10, 20, 0)` and `(80, 160, 0)`, the colours of the output.

With `iters = 1` the answer would be `[[[0, 0, 0], [60, 120, 0], [60, 120, 0], [60, 120, 0]]]`.

## Note

- A Python loop over the pixels is far too slow: the tests reach a million pixels assigned ten times, and about 90 000 pixels against 256 centres. Compute the distances from all pixels to all centres at once, an `(N, K)` matrix, as `box-iou` does for boxes.
- Mind the memory. Broadcasting pixels against centres channel by channel builds an `(N, K, 3)` array of differences: 24 bytes per pixel and centre, 526 MB at the largest $H \cdot W \cdot K$, and their squares take as much again. The memory limit is 1024 MB. The `(N, K)` matrix of distances is three times smaller: each `(N, K)` array of `float64` takes up to 175 MB, so keep no more than five of them alive at once. The square expands into terms that never need the third axis: $\lVert x - c \rVert^2 = \lVert x \rVert^2 - 2 x \cdot c + \lVert c \rVert^2$. The middle term, for all pairs at once, is one matrix product. Look at what the other two depend on. This is how libraries compute pairwise distances, as much for speed as for memory.
- The time limit is generous (30 times the reference), so a memory-safe detour can pass too: the pixels in blocks, or one centre at a time while keeping a running minimum. Filling an `(N, K)` matrix one column per centre is 15 to 20 times slower than the matrix product with 256 centres, close to the limit.
- The expanded form subtracts large numbers that nearly cancel, so it is less accurate than the direct one, and it can even come out slightly negative for a pixel that sits on a centre. In `float64` the error is far below the gaps of these tests. In `float32` it is not, and a cluster's sum over a million pixel values does not fit in the 24 bits of a `float32` either.
- An empty cluster has no mean. Dividing by its count of zero gives NaN. Clamping the count to 1 avoids the NaN and silently sends the centre to black, `(0, 0, 0)`, where it starts stealing dark pixels. Libraries usually re-seed an empty centre on some far pixel; here it stays put, so that the answer is unique.
- K-means only finds a local minimum of $J$, and which one depends on the initial centres. That is why they are given here; in practice they are drawn at random with care (k-means++), often several times over.
