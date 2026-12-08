---
title: Harris Corner Response
tier: 1
rating: 1500
tags: [features, corners, gradient]
similar: [sobel-magnitude, box-filter]
skills: [harris-corners, structure-tensor, image-gradient]
gist: Harris corner response map from Sobel gradients summed over 3x3 windows.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 6]
---
A corner is a spot where the image changes strongly in **two** directions. The Harris detector measures this with the structure tensor of the gradients around each pixel.

1. Compute $I_x$, $I_y$ with the Sobel kernels exactly as in `sobel-magnitude` (cross-correlation, replicate padding).
2. Sum $I_x^2$, $I_y^2$ and $I_x \cdot I_y$ over the 3×3 window around each pixel; window positions outside the image contribute 0. Call the sums $S_{xx}$, $S_{yy}$, $S_{xy}$.
3. The response is $R = S_{xx} \cdot S_{yy} - S_{xy}^2 - k \cdot (S_{xx} + S_{yy})^2$.

Corners give large positive $R$, edges negative $R$, flat regions $R \approx 0$.

## Task

```python
def solve(image: np.ndarray, k: float) -> np.ndarray
```

- `image` has shape `(H, W)`, values in $[0, 1]$, $1 \le H, W \le 1024$; $0.04 \le k \le 0.06$.
- Return the `(H, W)` response $R$.

## Example

```python
image = np.zeros((7, 7)); image[3:, 3:] = 1.0     # one corner at (3, 3)
R = solve(image, 0.05)
np.unravel_index(R.argmax(), R.shape)             # near (3, 3)
```

## Note

The window sum is what makes this a corner detector rather than an edge detector: at a single pixel, $I_x^2 \cdot I_y^2 - (I_x \cdot I_y)^2$ is always exactly 0.
