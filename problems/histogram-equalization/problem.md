---
title: Histogram Equalization
tier: 1
rating: 1300
tags: [intensity, histogram]
skills: [histogram-cdf, histogram, lookup-table]
gist: Histogram equalization of a uint8 image through its CDF, exact to the pixel.
composer: Opus 5.5
tolerance: 0
tl_min: 0.3
tl_factor: 10
samples: [0, 8]
---
Dark or washed-out images have their grey levels crammed into a narrow range. **Histogram equalization** spreads them over the full 0–255 range using the cumulative distribution function (CDF).

For a `uint8` image with $N$ pixels:

1. $\mathrm{hist}[v]$ is the number of pixels with value $v$; $\mathrm{cdf}[v] = \mathrm{hist}[0] + \dots + \mathrm{hist}[v]$.
2. $\mathrm{cdf}_\text{min}$ is the **smallest non-zero** value of $\mathrm{cdf}$.
3. Each pixel $v$ becomes $\operatorname{round}\!\left(\frac{\mathrm{cdf}[v] - \mathrm{cdf}_\text{min}}{N - \mathrm{cdf}_\text{min}} \cdot 255\right)$, where $\operatorname{round}(x)$ is $\lfloor x + 0.5 \rfloor$.
4. If all pixels are equal ($N = \mathrm{cdf}_\text{min}$), return the image unchanged.

## Task

```python
def solve(image: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, dtype `uint8`, $1 \le H, W \le 2048$.
- Return an `(H, W)` `uint8` array; every pixel must match exactly.

## Example

```python
image = np.array([[52, 55], [61, 52]], np.uint8)
solve(image)  # [[0, 128], [255, 0]]
```

## Note

Build a 256-entry lookup table once and apply it to the whole image with `lut[image]` instead of processing pixel by pixel.
