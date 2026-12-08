---
title: Count the Coins
tier: 2
libraries: [opencv]
rating: 1300
tags: [pipeline, segmentation, thresholding, connected-components]
similar: [otsu-threshold, connected-components]
skills: [foreground-mask, connected-components, noise-rejection]
gist: Count bright coins on an unevenly lit table with noise and small crumbs.
composer: Opus 5.5
samples: [0]
---
A camera looks down at a table with some coins on it. Count them.

Each image shows bright, round, non-overlapping coins on a darker table. The lighting is uneven (the table is brighter on one side), there is sensor noise, and a few crumbs: tiny bright specks a few pixels wide that are **not** coins. Coins are discs with a radius of 8 to 20 pixels.

## Task

```python
def solve(images: np.ndarray) -> np.ndarray
```

- `images` has shape `(B, H, W)`, values in $[0, 1]$, $1 \le B \le 40$, $128 \le H, W \le 512$.
- Return a `(B,)` integer array: the number of coins in each image (0 to 15).

## Judging

A test passes if the count is exact on at least 95% of its images.

## Note

A typical pipeline: threshold (a global one works here, but think about why uneven lighting could break it), label connected components, then reject components too small to be a coin. The tier-1 problems `otsu-threshold` and `connected-components` are the building blocks.
