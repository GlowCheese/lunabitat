---
title: The corners, a second time
kind: code
time_budget: 90
mem_mb: 6144
samples: [0]
sample_expected: false
---
The same cards, drawn the same way: 1000 new training pictures and 500 new test pictures. One thing changes, and it is the bar:

- a corner is now found only when your point is within **half a pixel** of the true one, and **85%** of the corners have to be.

Nobody asks for this out of pedantry. A scanner app flattens the page with a homography computed from the four corners, and two pixels of error at the corners of a card 30 pixels wide bend every line of text on it. Measuring an object, calibrating a camera, lining up two photographs: wherever something is computed from the points afterwards, a pixel is a large error.

## Try what you already have

Before you write anything new, find out how far the network of checkpoint 1 is from this bar. Download this checkpoint's sample test (its `.npz` holds the true corners of its test pictures as `_test_points`) and train your solution on it as it is. Then:

1. count the test corners it puts within 0.5 pixels;
2. compare its median error on the test pictures with its median error on the pictures it was trained on;
3. train it for twice as many epochs, and compare the two again.

<!-- page -->

If you ran the experiment, you saw something like this. About one test corner in 25 is within half a pixel. The median error is 2 pixels on the test pictures and half a pixel on the training pictures, and with twice the epochs the second number falls to 0.15 while the first does not move. The network gets to know its 1000 pictures by heart, and what it knows about them does not carry over to new ones.

Regression can be pushed. Shown mirrored copies of the pictures and copies shifted by a few pixels, for five times as many epochs, it brings about half the corners within half a pixel, and even ten times as many stay short of the bar. The trouble is not what the convolutions see. It is how the answer is read out of them.

## A map for every corner

The last feature map of your network was already a map of the picture. A feature that responds to a top-left corner responds *in the cell where that corner is*. The flatten and the linear layers then had to turn "this feature, in this cell" into a number, with separate weights for every cell.

Spare them the work. Let the output be a map as well: one per corner, high where the corner is and low everywhere else. Such a map is called a **heatmap**. A 1×1 convolution turns the last feature maps into four heatmaps, and the network is convolutions from end to end.

What remains is reading a position off a heatmap $h$ with $H$ rows and $W$ columns. The cell with the largest value is only a whole cell. The **soft-argmax** uses the whole map:

$$
p[i, j] = \frac{\exp(h[i, j])}{\sum_{k, l} \exp(h[k, l])} \qquad \text{a softmax over all } H \cdot W \text{ cells of the one map}
$$

$$
\hat{x} = \sum_{i, j} p[i, j] \cdot j \qquad \hat{y} = \sum_{i, j} p[i, j] \cdot i \qquad \text{both sums over all cells}
$$

$p$ is a probability for every cell ($i$ is the row, $j$ the column) and $(\hat{x}, \hat{y})$ is the mean position under it, which is rarely a pair of whole numbers. Every step can be differentiated, so the loss may compare $(\hat{x}, \hat{y})$ with the true corner directly, and its gradient reaches every cell of the heatmap.

A heatmap may be coarser than the picture, when the network has pooled on the way. Cell $j$ of a map at stride $s$ covers the pixels $s \cdot j \ldots s \cdot j + s - 1$, so its centre is at the pixel coordinate $s \cdot j + (s - 1)/2$.

## Task

```python
def solve(train_images: np.ndarray, train_points: np.ndarray, test_images: np.ndarray) -> np.ndarray
```

Exactly as in checkpoint 1:

- `train_images` has shape `(1000, 96, 96)`, dtype `uint8`.
- `train_points` has shape `(1000, 4, 2)`, dtype `float32`: the four corners of every training picture, in the order top-left, top-right, bottom-right, bottom-left, each as `(x, y)`.
- `test_images` has shape `(500, 96, 96)`, dtype `uint8`, drawn the same way.
- Train a network inside `solve` and return a real array of shape `(500, 4, 2)`: the corners of every test picture, in the same order, each as `(x, y)`.

numpy and PyTorch (`torch`, without torchvision) are available. Train on `torch.device("cuda")`.

## Judging

A corner is found when your point is within **0.5 pixels** of the true one. A test passes when at least **85%** of its 2000 corners are found. `solve` gets **90 seconds** per test, on the wall clock, for everything. The memory limit is 6 GB of RAM. There are 3 tests, run one after the other in the same process.

Training on a GPU is not exactly repeatable: the same code scores up to a percent differently from one run to the next. Leave yourself a margin.

## Example

A 3×3 heatmap, small enough to do by hand. Take $h = \log(w)$ with

```
w = [[1, 1, 1],
     [1, 4, 2],
     [1, 1, 1]]
```

The softmax of $h$ is $p = w / 13$. The columns of $p$ sum to $3/13, 6/13, 4/13$ and the rows to $3/13, 7/13, 3/13$, so

$$
\hat{x} = \frac{0 \cdot 3 + 1 \cdot 6 + 2 \cdot 4}{13} = 1.0769 \qquad \hat{y} = \frac{0 \cdot 3 + 1 \cdot 7 + 2 \cdot 3}{13} = 1.0
$$

The largest cell is row 1, column 1. The soft-argmax answers a little to the right of its centre, because the cell on its right is heavier than the cell on its left. If this were a heatmap at stride 2, the point in the picture would be $(2 \cdot 1.0769 + 0.5, 2 \cdot 1.0 + 0.5) = (2.654, 2.5)$.

## Note

- A hard argmax cannot pass, however good the heatmap. A whole pixel is within half a pixel of the true corner only when the corner lies in the circle of radius 0.5 around the pixel's centre, and that circle is $\pi/4$ = 78.5% of the pixel.
- How fine does the heatmap have to be? The soft-argmax can place a point between cells, but only as well as the values of the cells allow. Swap the linear layers of checkpoint 1 for a 1×1 convolution and a soft-argmax over its 12×12 map: far better than before, and still far from the bar. A heatmap at half the resolution of the picture is fine enough.
- Yet a cell must also see far. Whether a corner belongs to the card or to a pen, and whether it is the top-left or the top-right one, is decided by what lies around it. Pooling gives a cell a wide view and a coarse map. You can have both: after pooling, upsample again, and before the next convolution join each upsampled map with the map of the same size from the way down, along the channels.
- The softmax runs over the cells of each map separately: $p$ must sum to 1 for every picture and every corner. Run it along the wrong axis and nothing fails, the points are just wrong.
- 1000 pictures are not many. A mirrored card is still a card, but its top-left corner has become its top-right one.
- The reference takes about 17 seconds per test on an idle GPU and finds about 93% of the corners.
- Compare the soft-argmax's point with the true corner by an L1 loss, in pixels. A squared error pushes a corner less the closer it gets, and its push fades just where this bar begins: the reference trained that way finds about three corners in four.
