---
title: Max Pooling
tier: 1
rating: 1000
tags: [cnn, pooling, vectorization]
similar: [median-filter]
skills: [pooling, sliding-windows]
gist: 2D max pooling with window k and stride s over valid windows only.
composer: Opus 5.5
tolerance: 0
samples: [0, 8]
---
**Max pooling** shrinks a feature map by keeping the strongest response in each window. It is how classic CNNs gain a little translation invariance and cut computation.

With window size $k$ and stride $s$, output pixel $(i, j)$ is the maximum of `x[i·s : i·s + k, j·s : j·s + k]`. Only windows that fit entirely inside the input are used, so the output has $\lfloor (H - k) / s \rfloor + 1$ rows and $\lfloor (W - k) / s \rfloor + 1$ columns.

## Task

```python
def solve(x: np.ndarray, k: int, s: int) -> np.ndarray
```

- `x` has shape `(H, W)`, real values, $1 \le H, W \le 2048$; $1 \le k \le \min(H, W)$, $1 \le s \le 8$.
- Return the pooled array.

## Example

```python
x = np.array([[1, 2, 3, 4],
              [5, 6, 7, 8],
              [9, 1, 2, 3]], float)
solve(x, 2, 2)   # [[6, 8]]       (the last row does not fill a window)
solve(x, 2, 1)   # [[6, 7, 8],
                 #  [9, 7, 8]]
```

## Note

Loop over the $k \times k$ offsets inside the window, not over the output pixels: each offset is one strided slice `x[dy : dy + s·oh : s, dx : dx + s·ow : s]`, and the answer is their element-wise maximum.
