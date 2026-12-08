---
title: Template Matching by ZNCC
tier: 1
rating: 1500
tags: [matching, correlation, fft]
similar: [template-ssd, ssim]
skills: [ncc, integral-image, convolution-theorem]
gist: Zero-mean normalised cross-correlation of a template with every valid window of an image, 0 where either is flat.
composer: Fable 5.2
reviewer: Opus 5.5
tolerance: 1e-6
tl_factor: 40
samples: [0, 15]
---
The sum of squared differences (`template-ssd`) assumes the object looks in the scene exactly as it does in the template. Let a shadow fall on it, or the camera change its exposure, and its pixels become $a \cdot T + b$: the squared differences are now large at the right place, and SSD prefers any dull region that merely has the template's average brightness. **Zero-mean normalised cross-correlation** (ZNCC, OpenCV's `TM_CCOEFF_NORMED`) compares the pattern instead of the values: it subtracts from each side its own mean, then divides by the energy of both.

For a template $T$ of shape `(h, w)` and the window $P[i, j] = I[y + i, x + j]$ of the image at $(y, x)$:

$$
\mathrm{zncc}[y, x] = \frac{\sum (P[i, j] - \mu_P) \cdot (T[i, j] - \mu_T)}{\sqrt{\sum (P[i, j] - \mu_P)^2 \cdot \sum (T[i, j] - \mu_T)^2}}
$$

- Every sum runs over $i < h,\ j < w$. $\mu_T$ is the mean of the template and $\mu_P$ the mean of **this window**, not of the whole image.
- The score lies in $[-1, 1]$. It is 1 when the window is $a \cdot T + b$ with $a > 0$, whatever $a$ and $b$ are, and −1 when $a < 0$.
- **Flat**: when the window is constant, or the template is, the denominator is 0 and there is no pattern to compare. The score is then defined as 0.

Compute the score at every position where the template fits entirely inside the image.

## Task

```python
def solve(image: np.ndarray, template: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, `template` has shape `(h, w)` with $1 \le h \le H \le 1024$, $1 \le w \le W \le 1024$, float64 values in $[0, 1]$.
- Return an `(H − h + 1, W − w + 1)` array of scores.
- In every test a window is either exactly constant or clearly not: $\sum (P - \mu_P)^2$ is 0 or at least 0.01. The same holds for the template.

## Judging

Every score must be within $10^{-6}$ of the reference.

## Example

```python
image = np.array([[0.1, 0.3, 0.5, 0.5],
                  [0.7, 0.7, 0.7, 0.3]])
template = np.array([[0.0, 0.5, 1.0]])
solve(image, template)
# [[1.0,  0.8660],
#  [0.0, -0.8660]]
```

`[0.1, 0.3, 0.5]` is $0.4 \cdot T + 0.1$, so it scores 1. `[0.7, 0.7, 0.7]` is flat: 0. `[0.7, 0.7, 0.3]` falls where the template rises: negative. For `[0.3, 0.5, 0.5]` the deviations are `[−2, 1, 1] / 15` against `[−0.5, 0, 0.5]`: $0.1 / \sqrt{2/75 \cdot 0.5} = 0.8660$.

## Note

- $\mu_P$ changes from one window to the next, which seems to rule out a single correlation. Expand the numerator and look at what $\sum (T - \mu_T)$ is; then the FFT can give it at every position at once, as in `template-ssd`.
- $\sum (P - \mu_P)^2$ can be written with the window sums of $P$ and $P^2$ alone.
- That formula subtracts two nearly equal numbers. On a constant window it does not return 0 but a rounding residue of either sign, around $10^{-10}$: a test `== 0` misses it, and the square root of a negative one is NaN. Compare with a threshold instead; any between $10^{-6}$ and $10^{-3}$ separates the two kinds of window in the tests. And stay in float64: float32 keeps about 7 digits, too few for the $10^{-6}$ asked, and over a million-pixel running sum it keeps none for the difference.
