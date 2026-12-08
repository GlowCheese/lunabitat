---
title: Gaussian Kernel
tier: 1
rating: 900
tags: [filtering, gaussian]
skills: [gaussian-kernel]
gist: Build a normalised 2D Gaussian kernel of odd size.
composer: Opus 5.5
tolerance: 1e-9
samples: [0, 3]
---
The Gaussian kernel is the workhorse of smoothing: it blurs noise while treating every direction the same. Build one.

For an odd `size` and $r = \lfloor \texttt{size} / 2 \rfloor$, the unnormalised kernel is

$$
g[i, j] = \exp\!\left(-\frac{(i - r)^2 + (j - r)^2}{2\sigma^2}\right) \qquad \text{for } i, j \in [0, \texttt{size})
$$

Return it **normalised** so that its entries sum to 1.

## Task

```python
def solve(size: int, sigma: float) -> np.ndarray
```

- `size` is odd, $1 \le \texttt{size} \le 101$; $0.1 \le \sigma \le 50$.
- Return a `(size, size)` array.

## Example

```python
solve(3, 1.0)
# [[0.0751, 0.1238, 0.0751],
#  [0.1238, 0.2042, 0.1238],
#  [0.0751, 0.1238, 0.0751]]   (rounded)
```

## Note

The 2D Gaussian is the outer product of two 1D Gaussians. That is why a Gaussian blur can be done as two cheap 1D passes (see `gaussian-blur`).
