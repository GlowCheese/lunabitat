---
title: A class and a box
kind: code
libraries: [torch]
needs: [gpu]
time_budget: 60
mem_mb: 6144
samples: [0]
sample_expected: false
---
Every picture of this checkpoint holds exactly **one** glyph. The answer for a picture is then five numbers: the class of the glyph and the four sides of its box. Train a network that outputs them.

You have built both halves of it before.

- **Which glyph?** In `linear-to-cnn` the class came out of a global pool. A plus is a plus wherever it stands, so the *where* was thrown away on purpose.
- **Where?** In checkpoint 1 of `keypoint-heatmaps` the coordinates came out of a flattened feature map and linear layers. A global pool keeps no place on purpose: whatever it still knows of the position, it owes to the zero padding at the borders of the picture.

One network can end both ways: the same convolutions, then two heads, one pooled and one flattened, and a loss that adds a classification loss and a regression loss.

## Task

```python
def solve(train_images: np.ndarray, train_boxes: np.ndarray, train_classes: np.ndarray, test_images: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(1000, 96, 96)`, dtype `uint8`: one glyph in each.
- `train_boxes` has shape `(1000, 4)`, dtype `float32`: the box `[x1, y1, x2, y2]` of the glyph of every training picture.
- `train_classes` has shape `(1000,)`: its class id, `0..4`.
- `test_images` has shape `(400, 96, 96)`, dtype `uint8`, drawn the same way.
- Train a network inside `solve` and return a real array of shape `(400, 5)`: for every test picture a row `[class, x1, y1, x2, y2]`.

numpy and PyTorch (`torch`, without torchvision) are available. The judge has an RTX 5060 Ti with 16 GB: train on `torch.device("cuda")`.

## Judging

A test picture is **right** when your class is the true one and your box has an IoU of at least **0.5** with the true box. A test passes when at least **60%** of its 400 pictures are right.

`solve` gets **60 seconds** per test, on the wall clock, for everything: moving the data to the GPU, training and predicting. The memory limit is 6 GB of RAM. There are 2 tests, run one after the other in the same process.

Training on a GPU is not exactly repeatable: the same code scores a few points differently from one run to the next. Leave yourself a margin.

The sample's `.npz` also holds the answers for its test pictures, as `_test_boxes` and `_test_classes`, so you can measure your network before you submit.

## Example

The measure, on one box:

```python
truth = np.array([20.0, 30.0, 44.0, 50.0])    # 24 wide, 20 high: area 480
yours = np.array([23.0, 32.0, 47.0, 54.0])    # 24 wide, 22 high: area 528
```

They share the rectangle from `(23, 32)` to `(44, 50)`, 21 wide and 18 high: area 378. Together they cover `480 + 528 − 378 = 630`.

$$\mathrm{IoU} = \frac{378}{630} = 0.6$$

With the right class, this picture is right.

## Note

- `x` is the column and `y` is the row, while numpy indexes a picture as `image[y, x]`. A network trained on the two in the wrong order learns without complaint and hands back every box mirrored in the diagonal of the picture. Draw a few predictions on their pictures before you trust a number.
- Normalise the pictures before the first layer. Give the network targets of a size its outputs start out with, for example the box in fractions of the picture, and return pixels.
- The two losses are on different scales. A box loss on fractions of the picture is a few hundredths when the class loss is still above one: weigh it up, or the boxes are learnt last and least.
- An IoU of 0.5 asks for more than it seems to. Shift a 12×12 box by 2 pixels each way and the IoU is down to 0.53.
- How much of the map the linear layers get matters. Flattened at 12×12, the reference is right on about half the test pictures. With one more pool before the flatten, at 6×6, it has a quarter of the weights to fit from the same 1000 pictures, and is right on about three in four.
- The bar is loose on purpose. This checkpoint is about getting a class and a box out of one network, from end to end. The reference takes about 7 seconds per test.
- The result page draws your boxes on the test pictures, the worst first. Look at them even when you pass.
