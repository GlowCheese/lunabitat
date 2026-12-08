---
title: Blur Detection by Laplacian Variance
tier: 1
rating: 1000
tags: [quality, filtering, edges]
similar: [sobel-magnitude, conv2d-same]
skills: [focus-measure, laplacian, shifted-slices]
gist: Variance of the Laplacian of each image of a batch, as a focus measure.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 6]
---
Is this photo in focus? A sharp image has strong edges everywhere, a blurry one does not. The classic one-number answer, used for autofocus and to throw away blurry frames: apply the **Laplacian** and measure how much the result varies.

Use the 3×3 Laplacian kernel `[[0, 1, 0], [1, −4, 1], [0, 1, 0]]` on the **interior** pixels only (rows $1, \dots, H-2$, columns $1, \dots, W-2$, no padding), and return the population variance (divide by the count) of the responses.

## Task

```python
def solve(images: np.ndarray) -> np.ndarray
```

- `images` has shape `(B, H, W)`, values in $[0, 1]$, $1 \le B \le 50$, $3 \le H, W \le 1024$.
- Return a `(B,)` array: the Laplacian variance of each image.

## Example

```python
flat = np.full((5, 5), 0.5)
checker = (np.indices((5, 5)).sum(0) % 2).astype(float)
solve(np.stack([flat, checker]))   # [0, 15.802…]: the responses are ±4, five of one sign and four of the other
```

## Note

The response at an interior pixel is $\text{up} + \text{down} + \text{left} + \text{right} - 4 \cdot \text{centre}$: four shifted slices of the image, no loops.
