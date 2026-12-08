---
title: Bilinear Bayer Demosaicing
tier: 1
rating: 1500
tags: [color, camera, interpolation]
similar: [conv2d-same]
skills: [demosaicing, normalized-convolution, cross-correlation]
gist: Rebuild an RGB image from an RGGB Bayer mosaic by weighted averaging of each colour's measured neighbours.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 6]
---
A camera sensor sees one colour per pixel through a **Bayer** filter. Rebuilding a full RGB image means filling in the two missing colours at every pixel: **demosaicing**. The bilinear version averages the nearest pixels of the missing colour.

The mosaic uses the **RGGB** pattern: red at (even row, even column), blue at (odd row, odd column), green elsewhere.

For each channel `c`, let `mask_c` be 1 where the sensor measured `c`. With the kernel `K = [[1, 2, 1], [2, 4, 2], [1, 2, 1]]` and zero padding outside the image:

```
out_c = corr(mosaic · mask_c, K) / corr(mask_c, K)       where mask_c is 0
out_c = mosaic                                          where mask_c is 1
```

(`corr` is the 3×3 cross-correlation from `conv2d-same`). This is exactly "average the measured neighbours", weighted by `K`.

## Task

```python
def solve(mosaic: np.ndarray) -> np.ndarray
```

- `mosaic` has shape `(H, W)`, values in `[0, 1]`, `H` and `W` even, `2 ≤ H, W ≤ 2048`.
- Return an `(H, W, 3)` RGB image.

## Example

```python
mosaic = np.array([[0.8, 0.5], [0.5, 0.2]])
solve(mosaic)[0, 0]   # [0.8, 0.5, 0.2]: red measured, green and blue from neighbours
```

## Note

Dividing by `corr(mask_c, K)` is what makes the borders work: near the edge fewer neighbours exist, and the weights renormalise by themselves.
