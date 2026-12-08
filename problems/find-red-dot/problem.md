---
title: Find the Laser Dot
tier: 2
rating: 1000
libraries: [opencv]
tags: [pipeline, color, segmentation, moments]
similar: [blob-moments, rgb-to-hsv]
skills: [color-segmentation, image-moments]
gist: Locate a small saturated red laser dot among white highlights and dull red patches, within 2 pixels.
composer: Opus 5.5
tables: [expected]
samples: [0]
---
A laser pointer is aimed at a cluttered wall. Find the dot.

Each RGB image shows a colourful, smoothly varying background, a few distractors (white highlights, and dull dark-red patches much larger than the dot), sensor noise, and exactly one **laser dot**: a small, bright, saturated red disc (radius 3 to 6 pixels). Return the dot's centre.

## Task

```python
def solve(images: np.ndarray) -> np.ndarray
```

- `images` has shape `(B, H, W, 3)`, RGB, values in $[0, 1]$, $1 \le B \le 30$, $120 \le H, W \le 480$.
- Return a `(B, 2)` array of centres $(x, y)$, $x$ = column, $y$ = row.

## Judging

An image counts as correct if your centre is within 2 pixels of the true one. A test passes if at least 95% of its images are correct.

## Note

"Bright" alone also catches the white highlights, "red" alone also catches the dull patches. Ask for both: how much redder than the other two channels a pixel is separates the dot from everything else. Then take the centroid of what is left (`blob-moments`).
