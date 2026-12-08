---
title: RGB to HSV
tier: 1
rating: 1200
tags: [color, vectorization]
similar: [rgb-to-gray]
skills: [hsv, vector-branches]
gist: Convert an RGB image to HSV, hue in degrees.
composer: Opus 5.5
samples: [0, 6]
---
RGB mixes colour and brightness together. **HSV** separates them: hue (which colour), saturation (how pure), value (how bright). Thresholding on hue is the standard way to pick out "everything green" under changing light.

For a pixel with $R, G, B$ in $[0, 1]$, let $\mathrm{mx} = \max(R, G, B)$, $\mathrm{mn} = \min(R, G, B)$, $d = \mathrm{mx} - \mathrm{mn}$:

- $V = \mathrm{mx}$
- $S = d / \mathrm{mx}$, or 0 if $\mathrm{mx} = 0$
- $H$ (degrees, in $[0, 360)$) is 0 if $d = 0$; otherwise, taking the first of $R, G, B$ that equals $\mathrm{mx}$:
  - $R$: $H = 60 \cdot \left(\frac{G - B}{d} \bmod 6\right)$
  - $G$: $H = 60 \cdot \left(\frac{B - R}{d} + 2\right)$
  - $B$: $H = 60 \cdot \left(\frac{R - G}{d} + 4\right)$

## Task

```python
def solve(image: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W, 3)`, RGB, values in $[0, 1]$, $1 \le H, W \le 2048$.
- Return an `(H, W, 3)` array with channels $H, S, V$.

## Judging

Saturation and value must match within $10^{-6}$; hue within $10^{-6}$ degrees, measured around the circle (so 359.9999999 and 0 count as equal).

## Example

```python
solve(np.array([[[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [0.5, 0.5, 0.5]]]))
# hue 0, 120, 240, 60, 0;  saturation 1, 1, 1, 1, 0;  value 1, 1, 1, 1, 0.5
```

## Note

Compute all three hue formulas for every pixel, then choose with `np.where` (or boolean masks). Python's `%` and numpy's `np.mod` return a non-negative result for a positive divisor, which is exactly what the R case needs.
