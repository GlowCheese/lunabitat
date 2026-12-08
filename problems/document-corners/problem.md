---
title: Find the Document Corners
tier: 2
libraries: [opencv]
rating: 1500
tags: [pipeline, segmentation, geometry]
similar: [homography-dlt, count-coins]
skills: [foreground-mask, quad-corners]
gist: Find the four ordered corners of a sheet of paper on a textured desk, within 3 pixels.
composer: Opus 5.5
tables: [expected]
samples: [0]
---
A phone scanner app needs the four corners of the sheet of paper before it can flatten it (with a homography, see `homography-dlt`). Find them.

Each image shows one bright sheet of paper on a darker, textured desk, seen roughly from above: the sheet is rotated by at most 20° and slightly distorted by perspective. Return its corners as $(x, y)$ pixel coordinates ($x$ = column, $y$ = row), in this order:

1. **TL**: the corner with the smallest $x + y$
2. **TR**: the corner with the largest $x - y$
3. **BR**: the corner with the largest $x + y$
4. **BL**: the corner with the smallest $x - y$

## Task

```python
def solve(images: np.ndarray) -> np.ndarray
```

- `images` has shape `(B, H, W)`, values in $[0, 1]$, $1 \le B \le 20$, $200 \le H, W \le 600$.
- Return a `(B, 4, 2)` array of corners.

## Judging

An image counts as correct if all four corners are within 3 pixels of the true ones. A test passes if at least 95% of its images are correct.

## Note

Once you have a clean mask of the sheet, the order above is also a recipe: the extreme points of $x + y$ and $x - y$ over the mask are the corners, as long as the sheet is not rotated too far. Why does that break past 45°?
