---
title: Sobel Gradient Magnitude
tier: 1
rating: 900
tags: [filtering, edges, gradient]
similar: [conv2d-same]
skills: [image-gradient, cross-correlation, border-handling]
gist: Sobel gradient magnitude with replicate padding.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 8]
---
Edges are where brightness changes quickly. The **Sobel** operator estimates the derivative in each direction with two 3×3 kernels:

$$
G_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix} \qquad G_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}
$$

Apply each kernel as **cross-correlation** (no flipping, as in `conv2d-same`), but pixels outside the image take the value of the **nearest border pixel** (replicate padding), not 0. The gradient magnitude at each pixel is $\sqrt{g_x^2 + g_y^2}$.

## Task

```python
def solve(image: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, real values, $1 \le H, W \le 1024$.
- Return the `(H, W)` gradient magnitude.

## Example

```python
image = np.array([[0, 0, 1, 1]] * 3, float)
solve(image)  # [[0, 4, 4, 0]] * 3
```

## Note

Why replicate padding? Try zero padding on a uniformly bright image and look at what happens along the border.
