---
title: Nearest-Neighbour Resize
tier: 1
rating: 900
tags: [geometry, resampling]
similar: [bilinear-resize]
skills: [nearest-interpolation, pixel-centres, dtype-care]
gist: Nearest-neighbour resize with half-pixel centres, exact in integer arithmetic, any dtype.
composer: Opus 5.5
tolerance: 0
samples: [0, 7]
---
The simplest way to resize: every output pixel copies the input pixel its centre falls into. Fast, blocky, and still what you want for label masks, where averaging two class ids makes no sense.

With half-pixel centres, output row $i$ of `out_h` rows comes from input row

```
src_i = ((2i + 1) * H) // (2 * out_h)
```

(integer division), and likewise for columns. This is $\lfloor (i + 0.5) \cdot H / \texttt{out\_h} \rfloor$ computed without floating-point error.

## Task

```python
def solve(image: np.ndarray, out_h: int, out_w: int) -> np.ndarray
```

- `image` has shape `(H, W)`, any numeric dtype, $1 \le H, W \le 2048$; $1 \le \texttt{out\_h}, \texttt{out\_w} \le 4096$.
- Return an `(out_h, out_w)` array with the same dtype; values must match exactly.

## Example

```python
image = np.array([[1, 2], [3, 4]])
solve(image, 3, 4)
# [[1, 1, 2, 2],
#  [3, 3, 4, 4],
#  [3, 3, 4, 4]]
```

## Note

Build the row and column index arrays once and index with `image[rows][:, cols]` (or `np.ix_`), no loops needed.
