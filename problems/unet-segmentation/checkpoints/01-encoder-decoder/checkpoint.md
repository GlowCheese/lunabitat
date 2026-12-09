---
title: An encoder-decoder
kind: code
libraries: [torch]
needs: [gpu]
time_budget: 120
mem_mb: 6144
samples: [0]
sample_expected: false
---
A segmentation network takes a picture and returns, for every pixel, one score per class. Two needs pull its design in opposite directions.

**It has to see far.** In the middle of a disc there is nothing to look at: a flat patch of grey, the same as in the middle of a square. Only the outline says which of the two it is, and the outline can be a dozen pixels away. A 3×3 convolution sees one pixel further than its input does, so a stack of them at full resolution widens its view slowly, and pays for every layer at all 4096 pixels.

**It has to answer at every pixel.** The output is as large as the input.

The classic design that does both is an **encoder-decoder**:

- the **encoder** is the body of a classifier (`linear-to-cnn`): blocks of convolutions with a 2×2 max pool between them. Every pool halves the map, 64 → 32 → 16 → 8, so the convolutions after it see twice as far for a quarter of the work. The number of channels grows on the way down;
- the **decoder** climbs back: double the side of the map (`nn.Upsample`, or a transposed convolution), convolve, and again, 8 → 16 → 32 → 64;
- a last 1×1 convolution turns the channels of each pixel into $K$ class scores.

Training is classification at every pixel: the loss is the cross-entropy between a pixel's $K$ scores and its true class, averaged over all the pixels of the batch. The predicted class of a pixel is the one with the highest score.

## Task

```python
def solve(train_images: np.ndarray, train_masks: np.ndarray, test_images: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(800, 64, 64)`, dtype `uint8`: 800 scenes.
- `train_masks` has shape `(800, 64, 64)`, dtype `uint8`: the class of every pixel. `0` is background, `1` disc, `2` square, `3` star, so $K = 4$.
- `test_images` has shape `(200, 64, 64)`, dtype `uint8`: scenes made the same way.
- Train a network inside `solve` and return an integer array of shape `(200, 64, 64)`: the class of every pixel of every test scene.

A scene holds up to 4 shapes (nearly always 2 or more), each roughly 13 to 30 pixels across; the edge of the picture may cut a little off one. Every pixel belongs wholly to one thing: a pixel is part of a shape when its centre is inside the outline, and it then has the grey of that shape, not a blend. Before the noise is added, a shape is at least 20% of the grey range lighter or darker than everything it touches, so every boundary can be seen. Shapes may touch and overlap a little; the one drawn later lies on top.

numpy and PyTorch (`torch`, without torchvision) are available. The judge has an RTX 5060 Ti with 16 GB: train on `torch.device("cuda")`.

## Judging

For each class $c$, over the 200 test scenes of a test taken together:

$$
\mathrm{IoU}_c = \frac{\text{pixels where yours and the truth both say } c}{\text{pixels where either says } c}
$$

A test passes when the **mean of the four IoUs is at least 0.93**. (A class that appears in neither yours nor the truth would count as 1; with 200 scenes that does not happen.) The result page shows each test's mean IoU in thousandths, as if it were a count: 0.957 appears as 957/1000 "right" (it is not a count of pixels), and the three tests together as, say, 2871/3000.

`solve` gets **120 seconds** per test, on the wall clock, for everything: moving the data to the GPU, training and predicting. The memory limit is 6 GB of RAM. There are 3 tests, run one after the other in the same process.

The sample's `.npz` also holds that test's true masks (`_test_masks`), so you can measure your network before you submit. Training on a GPU is not exactly repeatable: the same code scores a few thousandths differently from one run to the next. Leave yourself a margin.

## Note

- The reference pools three times, down to 8×8, and climbs back in three steps. On each level it has two 3×3 convolutions, each followed by batch normalisation and ReLU; it starts with 32 channels and doubles them at every pool. It trains for 40 epochs in about 15 seconds per test on an idle GPU and scores about 0.97.
- `F.cross_entropy` takes the scores as `(B, K, H, W)` and the masks as `(B, H, W)` class ids of dtype `long`, and averages over batch and pixels itself.
- What made the CNN of `linear-to-cnn` train fast holds here too: standardise the input, normalise inside the network, keep the 800 scenes on the GPU as one tensor and index your batches out of it.
- A mirrored scene is still a scene, and a disc in it still a disc. If you augment, whatever you do to a picture has to be done to its mask as well.
- The result page draws the sample test: the test scenes you got most wrong, your mask beside the true one, and every wrong pixel marked. Look at *where* the marks are, also when you pass.
