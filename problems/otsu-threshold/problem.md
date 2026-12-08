---
title: Otsu's Threshold
tier: 1
rating: 1300
tags: [segmentation, histogram, thresholding]
similar: [histogram-equalization]
skills: [otsu, histogram]
gist: "Otsu's threshold of a uint8 image: the one maximising between-class variance."
composer: Opus 5.5
samples: [0, 8]
---
To separate objects from background with one global threshold, **Otsu's method** picks the threshold that makes the two classes as distinct as possible.

For a threshold `t`, class 0 is the pixels with value `≤ t` and class 1 the rest. With `ω0, ω1` the fractions of pixels in each class and `μ0, μ1` their mean values, the between-class variance is

```
σ_b²(t) = ω0 · ω1 · (μ0 − μ1)²
```

(0 if either class is empty). Return a `t` in `[0, 255]` that maximises `σ_b²(t)`.

## Task

```python
def solve(image: np.ndarray) -> int
```

- `image` has shape `(H, W)`, dtype `uint8`, `1 ≤ H, W ≤ 2048`.
- Return an integer threshold.

## Judging

Any `t` whose `σ_b²(t)` is within a relative `1e-9` of the maximum is accepted, so ties may be broken either way.

## Example

```python
image = np.array([[10, 10, 200, 200]], np.uint8)
solve(image)  # any t in [10, 199] gives the maximum; 10 is a fine answer
```

## Note

All 256 values of `σ_b²` come from the histogram's cumulative sums: no loop over pixels, and no loop over thresholds either.
