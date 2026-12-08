---
title: Binary Opening
tier: 1
rating: 1200
tags: [morphology, separable]
similar: [box-filter, median-filter]
skills: [morphology, separable-filter, border-handling]
gist: Open a binary mask (erosion then dilation) with a square element, ignoring positions outside the image.
composer: Opus 5.5
tolerance: 0
tl_min: 0.05
samples: [0, 7]
---
Morphological **opening** removes specks smaller than a structuring element while keeping larger shapes. It is an **erosion** followed by a **dilation**, both with the same $(2r+1) \times (2r+1)$ square.

- **Erosion**: a pixel is 1 if *every* pixel of its window is 1.
- **Dilation**: a pixel is 1 if *any* pixel of its window is 1.

In both, window positions outside the image are **ignored** (they neither veto an erosion nor feed a dilation).

## Task

```python
def solve(mask: np.ndarray, r: int) -> np.ndarray
```

- `mask` has shape `(H, W)`, dtype `bool`, $1 \le H, W \le 1024$; $0 \le r \le 12$.
- Return the opened `(H, W)` boolean mask.

## Example

```python
mask = np.array([[0, 0, 0, 0, 0],
                 [0, 1, 1, 1, 0],
                 [0, 1, 1, 1, 0],
                 [0, 1, 1, 1, 1],
                 [0, 0, 0, 0, 1]], bool)
solve(mask, 1)   # the 3×3 block survives, the 1-pixel tail on the right does not
```

## Note

A square window is the product of a row window and a column window, so a min (or max) over the square is a 1D min over rows followed by a 1D min over columns: $2(2r+1)$ operations per pixel instead of $(2r+1)^2$.
