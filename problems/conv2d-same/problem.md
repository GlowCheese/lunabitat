---
title: Same-Size 2D Convolution
tier: 1
rating: 900
tags: [filtering, convolution, vectorization]
skills: [cross-correlation, border-handling, shifted-slices]
gist: Same-size 2D cross-correlation with an odd kernel and zero padding.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 9]
---
What computer vision and deep learning call "convolution" is really **cross-correlation**: slide the kernel over the image, multiply element-wise and sum, **without flipping the kernel**. It is the operation inside every Conv layer of a CNN.

For an image $I$ of shape `(H, W)` and a kernel $K$ of shape `(k, k)` with odd $k$, let $r = \lfloor k / 2 \rfloor$:

$$
\texttt{out}[y, x] = \sum_{d_y=0}^{k-1} \sum_{d_x=0}^{k-1} K[d_y, d_x] \cdot I[y + d_y - r,\ x + d_x - r]
$$

Pixels outside the image count as 0 (zero padding), so the output has the same size as the input.

## Task

```python
def solve(image: np.ndarray, kernel: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, real values, $1 \le H, W \le 512$. `kernel` has shape `(k, k)`, $k$ odd, $1 \le k \le 9$.
- Return an `(H, W)` array.

## Example

```python
image = np.array([[1, 2], [3, 4]], float)
kernel = np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]], float)
solve(image, kernel)  # [[2, 0], [4, 0]]: each pixel takes the value of its right neighbour
```

## Note

Four nested loops are too slow for a 512×512 image. Loop over the $k \times k$ kernel positions instead, adding a whole shifted slice of the image each time.
