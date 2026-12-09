---
title: Eight numbers per picture
kind: code
time_budget: 90
mem_mb: 6144
samples: [0]
sample_expected: false
---
The most direct way to get coordinates out of a network is to ask for them. In **coordinate regression**, convolution layers turn the picture into feature maps, the last feature map is flattened into one long vector, and linear layers turn that vector into eight numbers: $x$ and $y$ of the four corners. The loss compares the eight outputs with the eight true numbers. The first deep networks for body pose and for face landmarks worked this way.

It is almost the classifier of `linear-to-cnn`, with coordinates where the class scores were and one difference in the ending. That classifier pooled its last feature map into one number per feature, because it was asked *which glyph* and not *where*. Here the last feature map is flattened whole, so every cell of it gets weights of its own in the linear layer that follows.

## Task

```python
def solve(train_images: np.ndarray, train_points: np.ndarray, test_images: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(1000, 96, 96)`, dtype `uint8`.
- `train_points` has shape `(1000, 4, 2)`, dtype `float32`: the four corners of every training picture, in the order top-left, top-right, bottom-right, bottom-left, each as `(x, y)`.
- `test_images` has shape `(500, 96, 96)`, dtype `uint8`, drawn the same way.
- Train a network inside `solve` and return a real array of shape `(500, 4, 2)`: the corners of every test picture, in the same order, each as `(x, y)`.

numpy and PyTorch (`torch`, without torchvision) are available. The judge has an RTX 5060 Ti with 16 GB: train on `torch.device("cuda")`.

## Judging

A corner is found when your point is within **6 pixels** of the true one, measured as a straight-line distance. A test passes when at least **85%** of its 2000 corners are found. `solve` gets **90 seconds** per test, on the wall clock, for everything: moving the data to the GPU, training and predicting. The memory limit is 6 GB of RAM. There are 3 tests, run one after the other in the same process.

Training on a GPU is not exactly repeatable: the same code scores a few tenths of a percent differently from one run to the next. Leave yourself a margin.

The sample's `.npz` also holds the true corners of its test pictures, as `_test_points`, so you can measure your network before you submit.

## Example

The measure, on one picture:

```python
truth = np.array([[20.0, 30.0], [50.0, 28.0], [52.0, 60.0], [18.0, 62.0]])
yours = np.array([[23.0, 34.0], [50.5, 27.0], [59.0, 60.0], [18.0, 62.0]])
np.hypot(*(yours - truth).T)    # [5.0, 1.118, 7.0, 0.0]
```

Three of the four corners are found: 7.0 is not within 6 pixels.

## Note

- $x$ is the column and $y$ is the row, while numpy indexes a picture as `image[y, x]`. A network trained on the two in the wrong order learns without complaint and hands back every corner mirrored in the diagonal of the picture. Draw a few predictions on their pictures before you trust a number.
- Normalise the pictures before the first layer: subtract the mean of the training pixels and divide by their standard deviation. Whatever scale you train the coordinates on, return pixels.
- This is a regression: the last layer has no activation after it, and the loss is a distance between numbers. L1, smooth L1 and the squared error all get past this bar.
- The reference takes about 12 seconds per test on an idle GPU and finds about 97% of the corners. The bar is loose on purpose: this checkpoint is about getting a training pipeline for points to work from end to end.
- The result page draws your errors: every test corner as a dot at (your $x$ − true $x$, your $y$ − true $y$), and close-ups of the corners of three test pictures. Look at them even when you pass.
