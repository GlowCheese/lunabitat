---
title: Structural Similarity (SSIM)
tier: 1
rating: 1400
tags: [metrics, quality, filtering]
similar: [box-filter]
skills: [ssim, local-statistics]
gist: Mean SSIM of two images over every valid 7x7 uniform window.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 7]
---
Mean squared error says two images differ but not *how*. **SSIM** compares local brightness, contrast and structure, and agrees with human judgement much better. It is the standard quality metric for denoising, compression and super-resolution.

Use a `7 × 7` **uniform** window at every valid position (the window fully inside the image). For each window, with `x` and `y` the 49 pixels of the two images:

```
μx, μy  = means           σx², σy² = population variances (divide by 49)
σxy     = population covariance
C1 = (0.01 · L)²,  C2 = (0.03 · L)²,  L = 1 (pixel values are in [0, 1])

ssim = ((2 μx μy + C1)(2 σxy + C2)) / ((μx² + μy² + C1)(σx² + σy² + C2))
```

Return the mean of `ssim` over all valid windows.

## Task

```python
def solve(a: np.ndarray, b: np.ndarray) -> float
```

- `a` and `b` have the same shape `(H, W)`, values in `[0, 1]`, `7 ≤ H, W ≤ 1024`.
- Return a single number.

## Example

```python
a = np.random.default_rng(0).uniform(0, 1, (16, 16))
solve(a, a)        # 1.0
solve(a, 1 - a)    # strongly negative: the structure is inverted
```

## Note

Every term is a local mean of something (`x`, `y`, `x²`, `y²`, `x·y`), and each local mean is a box filter: five integral images and you are done.
