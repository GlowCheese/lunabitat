---
title: Circle, Square or Triangle
tier: 2
libraries: [opencv]
rating: 1400
tags: [pipeline, shape, moments, classification]
similar: [blob-moments]
skills: [shape-invariants, image-moments]
gist: Classify filled shapes as circle, square or triangle from invariant shape features (95% accuracy).
composer: Opus 5.5
samples: [0]
---
Each image contains one filled shape: a **circle** (class 0), a **square** (class 1) or an **equilateral triangle** (class 2), at a random position, size and rotation. Tell them apart.

No machine learning needed: a couple of hand-made shape features separate the three classes cleanly. Think about how much of the smallest enclosing circle (around the centroid) each shape fills.

## Task

```python
def solve(masks: np.ndarray) -> np.ndarray
```

- `masks` has shape `(B, H, W)`, dtype `bool`, one shape per image, $1 \le B \le 200$, $64 \le H, W \le 256$. Shapes are at least 20 pixels across.
- Return a `(B,)` integer array of class ids.

## Judging

A test passes with at least 95% accuracy.

## Note

Features that do not change with position, scale or rotation are what you want here. A ratio of two areas is one such feature.
