---
title: RGB to Grayscale
tier: 1
rating: 800
tags: [color, intensity]
skills: [luma, dtype-care]
gist: BT.601 luma of a uint8 RGB image in exact integer arithmetic.
composer: Opus 5.5
tolerance: 0
samples: [0, 7]
---
Most classic algorithms work on a single channel, so the first step of many pipelines is turning a colour image into grey. The standard ITU-R BT.601 luma weights the channels by how sensitive the eye is to them: green most, blue least.

For a pixel with channels $R, G, B$ (integers 0–255), the grey value is

```
Y = (299 * R + 587 * G + 114 * B + 500) // 1000
```

(integer arithmetic: this is $0.299 R + 0.587 G + 0.114 B$ rounded half up).

## Task

```python
def solve(image: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W, 3)`, dtype `uint8`, channels in **RGB** order, $1 \le H, W \le 2048$.
- Return an `(H, W)` `uint8` array.

## Example

```python
image = np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255]]], np.uint8)
solve(image)  # [[76, 150, 29]]
```

## Note

`299 * R` does not fit in `uint8`. Convert to a wider integer type before multiplying.
