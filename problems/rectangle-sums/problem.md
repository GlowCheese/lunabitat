---
title: Rectangle Sums
tier: 1
rating: 900
tags: [integral-image, prefix-sums, vectorization]
similar: [box-filter]
skills: [integral-image, fancy-indexing]
gist: Answer up to 200 000 rectangle-sum queries on one image.
composer: Opus 5.5
tolerance: 1e-6
tables: [rects]
samples: [0, 1]
---
Answer many "what is the sum of this rectangle?" queries on one image. With a 2D prefix-sum table (an **integral image**), each query costs four lookups whatever the rectangle's size.

Each query is $[y_0, x_0, y_1, x_1]$ and asks for the sum of `image[y0:y1, x0:x1]` (half-open, like Python slicing). Empty rectangles ($y_0 = y_1$ or $x_0 = x_1$) sum to 0.

## Task

```python
def solve(image: np.ndarray, rects: np.ndarray) -> np.ndarray
```

- `image` has shape `(H, W)`, values in $[0, 1]$, $1 \le H, W \le 2000$.
- `rects` has shape `(Q, 4)`, integers with $0 \le y_0 \le y_1 \le H$, $0 \le x_0 \le x_1 \le W$, $1 \le Q \le 200\,000$.
- Return a `(Q,)` array of sums.

## Example

```python
image = np.array([[1, 2], [3, 4]], float)
rects = np.array([[0, 0, 2, 2], [1, 0, 2, 2], [0, 1, 1, 2], [1, 1, 1, 2]])
solve(image, rects)  # [10, 7, 2, 0]
```

## Note

Answer all queries at once with fancy indexing into the table; a Python loop over 200 000 queries is too slow.
