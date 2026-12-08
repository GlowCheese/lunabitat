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

For a threshold $t$, class 0 is the pixels with value $\le t$ and class 1 the rest. With $\omega_0, \omega_1$ the fractions of pixels in each class and $\mu_0, \mu_1$ their mean values, the between-class variance is

$$
\sigma_b^2(t) = \omega_0 \cdot \omega_1 \cdot (\mu_0 - \mu_1)^2
$$

(0 if either class is empty). Return a $t$ in $[0, 255]$ that maximises $\sigma_b^2(t)$.

## Task

```python
def solve(image: np.ndarray) -> int
```

- `image` has shape `(H, W)`, dtype `uint8`, $1 \le H, W \le 2048$.
- Return an integer threshold.

## Judging

Any $t$ whose $\sigma_b^2(t)$ is within a relative $10^{-9}$ of the maximum is accepted, so ties may be broken either way.

## Example

```python
image = np.array([[10, 10, 200, 200]], np.uint8)
solve(image)  # any t in [10, 199] gives the maximum; 10 is a fine answer
```

## Note

All 256 values of $\sigma_b^2$ come from the histogram's cumulative sums: no loop over pixels, and no loop over thresholds either.
