---
title: Bilinear Resize
tier: 1
rating: 1400
tags: [geometry, interpolation, resampling]
skills: [bilinear-interpolation, pixel-centres, inverse-mapping, fancy-indexing]
gist: Resize a grey image with bilinear interpolation under the half-pixel-centre convention.
composer: Opus 5.5
tolerance: 1e-6
samples: [0, 8]
---
Resizing an image means asking, for every output pixel, "where does this pixel come from in the input?" and interpolating there. This problem uses the **half-pixel centre** convention of OpenCV's `INTER_LINEAR` and PyTorch's `align_corners=False`.

For an input of shape `(H, W)` and an output of shape `(out_h, out_w)`, output pixel $(i, j)$ maps to the input position

$$
y = \operatorname{clip}\!\left(\frac{(i + 0.5)\,H}{\texttt{out\_h}} - 0.5,\ 0,\ H - 1\right)
$$

$$
x = \operatorname{clip}\!\left(\frac{(j + 0.5)\,W}{\texttt{out\_w}} - 0.5,\ 0,\ W - 1\right)
$$

With $y_0 = \lfloor y \rfloor$, $y_1 = \min(y_0 + 1, H - 1)$, $f_y = y - y_0$ (and the same for $x$), the output value is

$$
(1 - f_y)(1 - f_x)\, I[y_0, x_0] + (1 - f_y)\, f_x\, I[y_0, x_1] + f_y (1 - f_x)\, I[y_1, x_0] + f_y f_x\, I[y_1, x_1]
$$

## Task

```python
def solve(image: np.ndarray, out_h: int, out_w: int) -> np.ndarray
```

- `image` has shape `(H, W)`, real values, $1 \le H, W \le 1024$; $1 \le \texttt{out\_h}, \texttt{out\_w} \le 2048$.
- Return an `(out_h, out_w)` array.

## Example

```python
image = np.array([[0, 10]], float)
solve(image, 1, 4)  # [[0, 2.5, 7.5, 10]]
```

## Note

Another common convention, `align_corners=True`, maps the corner pixels of the output exactly onto the corner pixels of the input. It gives a different answer here. Why do most libraries default to half-pixel centres?
