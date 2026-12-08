---
title: Template Matching by SSD
tier: 1
rating: 1300
tags: [matching, correlation, fft]
similar: [conv2d-same, rectangle-sums]
skills: [template-matching, convolution-theorem, integral-image]
gist: Sum of squared differences between a template and the image at every valid position.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 6]
---
**Template matching** slides a small patch over an image and scores every position; the best score is where the patch most likely is. The simplest score is the **sum of squared differences**:

$$
\mathrm{ssd}[y, x] = \sum_{i < h,\ j < w} \left(I[y + i, x + j] - T[i, j]\right)^2
$$

for every position where the template fits entirely inside the image ("valid" positions).

## Task

```python
def solve(image: np.ndarray, template: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, `template` has shape `(h, w)` with $1 \le h \le H \le 512$, $1 \le w \le W \le 512$, values in $[0, 1]$.
- Return an `(H − h + 1, W − w + 1)` array.

## Example

```python
image = np.array([[0, 1, 2], [3, 4, 5]], float)
template = np.array([[4, 5]], float)
solve(image, template)  # [[32, 18], [2, 0]]
```

## Note

Expand the square: $\sum (I - T)^2 = \sum I^2 - 2 \cdot \sum I \cdot T + \sum T^2$. The first term is a box sum (integral image), the last is a constant, and the middle one is a cross-correlation, which the FFT computes for all positions at once.
