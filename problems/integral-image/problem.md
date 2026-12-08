---
title: Integral Image
tier: 1
rating: 800
tags: [integral-image, prefix-sums]
skills: [integral-image]
gist: Build a summed-area table with a leading row and column of zeros.
composer: Opus 5.5
tolerance: 1e-9
tl_factor: 3
samples: [0, 6]
---
The **integral image** (summed-area table) stores, at each position, the sum of everything above and to the left. Once you have it, the sum of any rectangle takes four lookups, which is the trick behind box filters, fast template matching and the Viola–Jones face detector.

Build it with one extra row and column of zeros, so that

$$
S[y, x] = \sum_{i=0}^{y-1} \sum_{j=0}^{x-1} \texttt{image}[i, j] \qquad \text{for } 0 \le y \le H,\ 0 \le x \le W
$$

## Task

```python
def solve(image: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, values in $[0, 1]$, $1 \le H, W \le 2048$.
- Return the `(H + 1, W + 1)` table.

## Example

```python
image = np.array([[1, 2], [3, 4]], float)
solve(image)
# [[0, 0, 0],
#  [0, 1, 3],
#  [0, 4, 10]]
```

## Note

A 2D prefix sum is a prefix sum along rows followed by one along columns. Next, use it in `rectangle-sums` and `box-filter`.
