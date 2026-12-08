---
title: Canny Edges
tier: 1
rating: 1700
tags: [edges, gradient, hysteresis]
similar: [sobel-magnitude, harris-response, connected-components]
skills: [canny, image-gradient]
gist: Exact Canny edge map of a uint8 image from Sobel gradients, non-maximum suppression in four direction sectors and 8-connected hysteresis, without the blur.
composer: Fable 5.2
reviewer: Opus 5.5
samples: [0, 28]
tl_factor: 8
---
Thresholding the Sobel magnitude makes poor edges. A soft boundary lights up as a band several pixels thick, and no single threshold is right: a low one lets noise through, a high one cuts every edge where its contrast dips. The **Canny** detector repairs both with two ideas. **Non-maximum suppression** thins each band to its ridge, and **hysteresis** uses two thresholds, so that a faint stretch of an edge is kept when it hangs on to a clear one.

**1. Gradient.** Compute $g_x$ and $g_y$ with the Sobel kernels exactly as in `sobel-magnitude` (cross-correlation, replicate padding), and the magnitude $M = \sqrt{g_x^2 + g_y^2}$. $x$ is the column, $y$ the row.

$$
G_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix} \qquad G_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}
$$

**2. Non-maximum suppression.** A pixel survives only if it is a maximum of $M$ along its gradient direction, that is, across the edge. The direction is the angle $\theta = \operatorname{atan2}(g_y, g_x)$ taken modulo 180° (a gradient and its opposite cross the edge along the same line), rounded to the nearest of 0°, 45°, 90°, 135°. Since $y$ points down, 45° points right and **down**. Each sector names two neighbours of the pixel $(y, x)$:

```
θ                                sector   first neighbour   second neighbour
[0°, 22.5°) or [157.5°, 180°)      0°     (y,   x-1)        (y,   x+1)
[22.5°, 67.5°)                    45°     (y-1, x-1)        (y+1, x+1)
[67.5°, 112.5°)                   90°     (y-1, x)          (y+1, x)
[112.5°, 157.5°)                 135°     (y-1, x+1)        (y+1, x-1)
```

The pixel survives when $M > M(\text{first})$ and $M \ge M(\text{second})$: of two equal pixels facing each other across an edge, only the one that comes first in raster order survives. A neighbour outside the image has magnitude 0. A pixel with $M = 0$ has no direction and never survives.

**3. Hysteresis.** Given two thresholds $\texttt{low} \le \texttt{high}$, a surviving pixel is **strong** if $M \ge \texttt{high}$ and **weak** if $\texttt{low} \le M < \texttt{high}$; survivors below `low` are dropped. The edge map holds every strong pixel, and every weak pixel that is joined to a strong one by a chain of weak pixels, each step of the chain going to one of the 8 neighbours. In other words: of the 8-connected components formed by the weak and strong pixels together, keep those that contain a strong pixel.

A real Canny detector blurs the image with a Gaussian before step 1. On a raw photo, sensor noise gives every pixel a small gradient in a random direction, so nearly every neighbourhood has its own little ridge and thinning would keep a dust of false edges; the blur removes them, and its $\sigma$ sets how fine an edge can be. This problem leaves the blur out, so that it is about steps 2 and 3: start from the image as given.

## Task

```python
def solve(image: np.ndarray, low: int, high: int) -> np.ndarray
```

- `image` has shape `(H, W)`, dtype `uint8`, $1 \le H, W \le 1024$. Convert it before you subtract: `uint8` arithmetic wraps around.
- `low` and `high` are integers, $1 \le \texttt{low} \le \texttt{high} \le 1000$.
- Return the `(H, W)` boolean edge map. It must match exactly.

## Example

```python
image = np.zeros((5, 9), np.uint8)
image[2:, :4] = 10     # a faint step below row 1, in the left part
image[:, 4:] = 200     # a clear step between columns 3 and 4
image[:, 7:] = 210     # a faint step between columns 6 and 7
solve(image, 30, 150).astype(int)
# [[0, 0, 0, 1, 0, 0, 0, 0, 0],
#  [1, 1, 1, 1, 0, 0, 0, 0, 0],
#  [0, 0, 0, 1, 0, 0, 0, 0, 0],
#  [0, 0, 0, 1, 0, 0, 0, 0, 0],
#  [0, 0, 0, 1, 0, 0, 0, 0, 0]]
```

- The clear step gives $M$ between 760 and 800 in columns 3 and 4. Thinning keeps column 3, which is larger or wins the tie in every row; all five pixels are strong.
- The faint horizontal step gives $M = 40$ in rows 1 and 2 of columns 0 to 2, and row 1 survives. These three pixels are weak, and they are kept: the chain `(1, 0)`, `(1, 1)`, `(1, 2)` ends next to the strong pixel `(1, 3)`.
- The faint vertical step also gives $M = 40$, and column 6 survives thinning. It is just as weak, but it touches nothing strong, so it is dropped.

## Note

- $g_x$ and $g_y$ are integers here, so $M^2 = g_x^2 + g_y^2$ is an exact integer: compare squares (with $\texttt{low}^2$ and $\texttt{high}^2$) and no rounding can bite. Sector boundaries are harmless for the same reason: $\tan 22.5^\circ = \sqrt{2} - 1$ is irrational, so an integer gradient never lies exactly on one. $\theta$ is within 22.5° of the $x$ axis exactly when $|g_y| < (\sqrt{2} - 1)\,|g_x|$. (`np.hypot` is not exact to the last bit: two pixels with the same $g_x^2 + g_y^2$ can come out one unit apart, which decides a tie. The squares, or `np.sqrt` of them, are safe.)
- Thinning needs no loop over pixels: every pixel compares itself with one of four pairs of shifted copies of $M$.
- Hysteresis is a search, not one look at the neighbours. A faint edge can run for tens of thousands of pixels from its only strong stretch, upwards and to the left as easily as downwards. Start from the strong pixels and visit edge pixels only, as in `connected-components`; passing over the whole image once per step of the chain is far too slow.
