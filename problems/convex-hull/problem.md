---
title: Convex Hull of a Shape
tier: 1
rating: 1300
tags: [geometry, shape, sorting]
similar: [blob-moments, classify-shapes]
skills: [convex-hull]
gist: Vertices of the convex hull of a binary shape's pixels, no collinear points, counter-clockwise on screen from the leftmost.
composer: Fable 5.2
reviewer: Opus 5.5
samples: 3
tl_factor: 10
---
Stretch a rubber band around a shape and let go: that is its **convex hull**. Comparing a shape with its hull is a classic descriptor. The **solidity**, shape area ÷ hull area, is close to 1 for a disc or a square and far lower for a star or a hand with spread fingers; the gaps between the two (convexity defects) are how classical pipelines count those fingers.

Treat every foreground pixel of the mask as the point $(x, y)$ at its centre: $x$ is the column index, $y$ the row index. The convex hull of these points is the smallest convex polygon that contains them all. Its **vertices** are the points where the outline really turns: a point that lies on a hull edge, between two vertices, is not a vertex.

Return the vertices in this order:

- **Start** from the vertex with the smallest $x$; if several share it, the one with the smallest $y$ among them.
- Go round **counter-clockwise as the image appears on screen**, where $y$ grows downwards: from the start the outline heads down and to the right along the bottom of the shape (straight down first if the left side is a vertical edge), then comes back along the top.

In numbers, when the hull is a polygon: for any three consecutive vertices $a, b, c$ (the last is followed by the first),

$$
(b_x - a_x) \cdot (c_y - b_y) - (b_y - a_y) \cdot (c_x - b_x) < 0
$$

Two cases have no polygon:

- a single foreground pixel: the hull is that one point;
- all foreground pixels on one straight line, in any direction: the hull is a segment, return its two ends, starting as above.

## Task

```python
def solve(mask: np.ndarray) -> np.ndarray
```

- `mask` has shape `(H, W)`, dtype `bool`, $1 \le H, W \le 2048$, with at least 1 and at most 200 000 foreground pixels. They need not be connected.
- Return a `(K, 2)` integer array with one row $[x, y]$ per hull vertex, in the order above. It must match exactly.

## Example

```python
mask = np.array([[0, 1, 1, 0, 0],
                 [1, 1, 1, 1, 0],
                 [0, 1, 1, 1, 1],
                 [0, 0, 1, 0, 0]], bool)
solve(mask)
# [[0, 1],
#  [2, 3],
#  [4, 2],
#  [2, 0],
#  [1, 0]]
```

The leftmost pixel is `(0, 1)`. Going counter-clockwise on screen, the outline drops to `(2, 3)` at the bottom, climbs to `(4, 2)` on the right and returns along the top through `(2, 0)` and `(1, 0)`. The pixels `(1, 2)` and `(3, 1)` touch the outline too, but in the middle of an edge, so they are left out.

## Note

Gift wrapping (from each vertex, scan every pixel for the next one) costs $O(N \cdot K)$; in a Python loop over every pixel of a large disc, whose hull has hundreds of vertices, that is too slow. **Andrew's monotone chain** needs one sort: order the points by $x$ then $y$, sweep them once left to right and once right to left, each time keeping a stack and popping its top while the last three points do not turn the right way.

- The turn is the sign of the cross product above. Textbooks draw $y$ upwards, where counter-clockwise turns are positive; on screen the sign flips. OpenCV calls this order `clockwise=True`: its documentation assumes $y$ points up.
- Keep it in integers and compare with exactly zero. Angles, slopes and normalised vectors need a tolerance, and no tolerance is right: between two edges 1000 pixels long, a real turn can be as small as a millionth of a radian.
- A solid shape carries far more pixels than its hull can use: in each row, only the leftmost and the rightmost foreground pixel can be vertices.
- Run the sweep on Python ints (`.tolist()`): arithmetic on numpy scalars inside a Python loop is several times slower.

The sample pictures also give the solidity: foreground pixels ÷ pixels whose centre is inside the hull.
