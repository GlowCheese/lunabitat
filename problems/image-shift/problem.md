---
title: Find the Shift
tier: 2
rating: 1300
tags: [pipeline, registration, fft, correlation]
similar: [template-ssd]
skills: [phase-correlation, fft]
gist: Recover the exact integer translation between two noisy shifted images.
composer: Opus 5.5
tolerance: 0
samples: [0, 7]
---
Two photos of the same scene were taken a moment apart and the camera moved a little. Before you can stitch, stabilise or compare them, you need the translation between them.

`b` is `a` shifted by an integer offset, plus noise: $b[y, x] \approx a[y + d_y, x + d_x]$ wherever both are inside the image. Find $(d_y, d_x)$.

## Task

```python
def solve(a: np.ndarray, b: np.ndarray) -> np.ndarray
```

- `a`, `b` have the same shape `(H, W)`, values in $[0, 1]$, $64 \le H, W \le 1024$.
- $|d_y| \le H / 4$ and $|d_x| \le W / 4$.
- Return $[d_y, d_x]$ as integers; it must be exact.

## Example

```python
big = np.random.default_rng(0).uniform(0, 1, (80, 80))
a, b = big[10:74, 10:74], big[13:77, 5:69]
solve(a, b)   # [3, -5]
```

## Note

**Phase correlation**: the normalised cross-power spectrum $F_a \cdot \overline{F_b} \,/\, |F_a \cdot \overline{F_b}|$ of two shifted images is a pure phase ramp, and its inverse FFT is a sharp peak at the shift. Mind the sign, and remember the FFT wraps around: a peak at index $H - 3$ means a shift of $-3$.
