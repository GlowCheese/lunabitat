---
title: Undistort Points
tier: 1
rating: 1500
tags: [camera, geometry, iterative]
similar: [camera-projection, homography-dlt]
skills: [lens-distortion, pinhole-camera]
gist: Invert the Brown–Conrady lens model (k1, k2, p1, p2, k3) for up to a million pixels, to a millionth of a pixel.
composer: Fable 5.2
reviewer: Opus 5.5
samples: [0, 3]
tl_factor: 10
---
The pinhole model of `camera-projection` draws straight lines as straight lines. A real lens does not: a wide-angle lens bulges the picture like a barrel, a long lens pinches it like a pincushion. Calibration measures that bending as five numbers, and every geometric method downstream (homographies, triangulation, pose) expects it to have been undone first.

The **Brown–Conrady model**, exactly as OpenCV defines it, goes forwards: from the ideal pixel $(u, v)$, where a perfect pinhole camera would see a point, to the distorted pixel $(u_d, v_d)$, where the lens really puts it. It works on *normalised* coordinates, so the pixel passes through $K$ on the way in and on the way out:

$$
x = \frac{u - c_x}{f_x} \qquad y = \frac{v - c_y}{f_y}
$$

$$
r^2 = x^2 + y^2
$$

$$
\mathrm{radial} = 1 + k_1 r^2 + k_2 r^4 + k_3 r^6
$$

$$
x_d = x \cdot \mathrm{radial} + 2 p_1 x y + p_2 (r^2 + 2 x^2)
$$

$$
y_d = y \cdot \mathrm{radial} + p_1 (r^2 + 2 y^2) + 2 p_2 x y
$$

$$
u_d = f_x \cdot x_d + c_x \qquad v_d = f_y \cdot y_d + c_y
$$

$K = \begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}$, without skew. $k_1, k_2, k_3$ are the radial coefficients (a negative $k_1$ makes a barrel), $p_1, p_2$ the tangential ones (a lens not quite parallel to the sensor). They come in OpenCV's order, with $k_3$ last: `dist = [k1, k2, p1, p2, k3]`.

You get the distorted pixels, the ones measured in the photo, and must return the ideal ones. The model is a polynomial of degree 7 in $x$ and $y$: its inverse has no formula, so the answer has to be approached step by step.

## Task

```python
def solve(points: np.ndarray, K: np.ndarray, dist: np.ndarray) -> np.ndarray
```

- `points` has shape `(N, 2)`, $1 \le N \le 1\,000\,000$: the distorted pixels $(u_d, v_d)$, float64.
- `K` is `(3, 3)` as above, for images up to 4000 pixels wide; `dist` is `(5,)` and may be all zeros.
- Return an `(N, 2)` array: the ideal pixel $(u, v)$ of each point.
- The answer is unique. The true points of a test all lie within some normalised radius $r \le R$ ($R$ is not given, and at most 1.5), and over that whole disc the lens never folds the picture back onto itself: the forward model is one-to-one there, so each given pixel comes from exactly one point of the disc. Started from the distorted point itself, the iterations of the Note converge to the true point.
- A million points have to be handled together: a Python loop over the points is too slow.

## Judging

Every returned point must be within $10^{-6}$ pixel of the true ideal point.

## Example

```python
K = np.array([[100, 0, 50], [0, 100, 40], [0, 0, 1]], float)
dist = np.array([-0.2, 0, 0, 0, 0])          # k1 only: a barrel
points = np.array([[50, 40], [130, 40], [50, 87.5], [98, 104]], float)
solve(points, K, dist)
# [[ 50,  40],
#  [150,  40],
#  [ 50,  90],
#  [110, 120]]
```

Check the last one forwards: $(110, 120)$ normalises to $(0.6, 0.8)$, so $r^2 = 1$ and $\mathrm{radial} = 1 - 0.2 = 0.8$; the lens pulls it in to $(0.48, 0.64)$, which is pixel $(98, 104)$. That forward check works on any answer of yours, with no reference needed.

## Note

- OpenCV's `undistortPoints` turns the forward model around, $x = (x_d - \text{tangential part}) / \mathrm{radial}$, with the right-hand side computed from the current guess of $(x, y)$, starting at $(x_d, y_d)$, and repeats. Every round shrinks the error by a factor that depends on the lens: on the strong lenses here (barrel or pincushion) it only about halves. OpenCV ran 5 rounds for years. How many take 100 px down to $10^{-6}$? Each round is a pass over every point, so stop when a round no longer moves anything rather than after a fixed count: a mild lens needs few rounds, a strong one many. The size of the last step is not the error that is left: when a round only halves the error, what remains is about as large as the step. Stop well below $10^{-6}$ px.
- Newton's method on the two equations gets there in a handful of rounds, for the price of a 2×2 Jacobian.
- Distorting once more with `−dist` is a popular shortcut. It is only the first-order term of the inverse.
