---
title: Distance Transform
tier: 1
rating: 1800
tags: [morphology, separable, geometry]
similar: [binary-opening, connected-components]
skills: [distance-transform]
gist: Exact squared Euclidean distance from every pixel of a mask to the nearest background pixel.
composer: Fable 5.2
reviewer: Opus 5.5
tolerance: 0
samples: [0, 20]
tl_factor: 10
---
The **distance transform** tells every pixel of a binary mask how far it is from the background. It turns a flat shape into a landscape: thresholding it erodes the shape by a disk of any radius in one comparison, its ridges are the skeleton, and its peaks sit at the centres of touching objects, which is where a watershed starts when it splits them.

`mask` is `True` on the foreground and `False` on the background. For every pixel (row $y$, column $x$), compute the **squared Euclidean distance** to the nearest background pixel:

$$
D[y, x] = \min_{\text{background pixels } (y', x')} \left[ (y - y')^2 + (x - x')^2 \right]
$$

A background pixel is its own nearest, so $D$ is 0 there. The squared distance is an integer, so the answer is exact: no square root, no rounding. Every mask has at least one background pixel, so the minimum always exists; a single row or column may well have none.

**Why two passes are enough.** All the background pixels of one row $y'$ share the term $(y - y')^2$, so the best of them is simply the nearest in $x$. Let $G[y', x]$ be the distance from column $x$ to the nearest background pixel **of row $y'$**, infinite if that row has none. Then

$$
D[y, x] = \min_{\text{rows } y'} \left[ (y - y')^2 + G[y', x]^2 \right]
$$

The 2D search has become a pass along every row, which gives $G$, followed by a pass along every column, which only reads that column of $G$. The second pass is not the first one repeated: the squares add up, the distances do not.

## Task

```python
def solve(mask: np.ndarray) -> np.ndarray
```

- `mask` has shape `(H, W)`, dtype `bool`, $1 \le H, W \le 2048$, and at least one background (`False`) pixel.
- Return the `(H, W)` integer array $D$. Every value must match exactly.

## Example

```python
mask = np.array([[1, 1, 1, 0],
                 [1, 1, 1, 1],
                 [0, 1, 1, 1]], bool)
solve(mask)
# [[4, 4, 1, 0],
#  [1, 2, 2, 1],
#  [0, 1, 4, 4]]
```

Row 1 has no background, so its $G$ is infinite and its pixels get their answer from the other rows: $D[1, 1] = 1^2 + G[2, 1]^2 = 1 + 1 = 2$. In row 0, $D[0, 1] = 4$ comes from its own row ($G[0, 1] = 2$), which beats row 2 ($2^2 + 1^2 = 5$).

## Note

- In one column, row $y'$ offers the parabola $(y - y')^2 + G[y', x]^2$ as a function of $y$: always the same shape, moved to $y'$ and lifted by $G^2$. $D$ is the **lower envelope** of these parabolas. Trying every $y'$ for every $y$ costs $O(H)$ per pixel, about $8.6 \cdot 10^9$ steps on the largest test; written as a numpy loop over the offset $y - y'$, it runs 6 to 20 times slower than the envelope on the largest tests, depending on the machine, which is at the edge of the time limit: it may pass on one judging machine and not on another.
- Two parabolas of the same shape cross exactly once. So down the column the envelope takes its parabolas in the order of their rows, each on one stretch, and some never. One sweep over the rows can maintain it: keep the parabolas of the envelope so far and the row where each takes over; a new one may hide the most recent ones completely before it settles. Each parabola enters once and leaves at most once, which makes the column $O(H)$ (Felzenszwalb and Huttenlocher).
- The sweep is sequential: a Python loop down each column. Keep the column and the envelope in Python lists, as in `connected-components`; indexing numpy arrays one element at a time is about 5 times slower.
- Simpler sweeps are not exact. The city-block and chamfer distances only approximate the Euclidean one, and passing the nearest background pixel from neighbour to neighbour gets a few pixels wrong.
