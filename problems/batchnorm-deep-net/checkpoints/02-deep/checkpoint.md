---
title: Twenty layers
kind: code
libraries: [torch]
needs: [gpu]
time_budget: 40
mem_mb: 6144
samples: [0]
sample_expected: false
---
The pictures are the glyphs of `linear-to-cnn`: a plus, a cross, a ring, a square, a triangle, two bars lying, two bars standing, an arrow pointing up, an arrow pointing right, a corner. Each is a drawing in bright strokes on a darker 28×28 canvas. It lies anywhere on the canvas, among 2 to 4 short stray strokes, under uneven light and sensor noise, and no two drawings are alike in size, stroke width, brightness or tilt. There are 4000 training pictures, 400 of each class, and the class ids `0..9` are dealt to the glyphs anew in every test.

## The network is given

This time you do not design the network. The judge has one, and you hand in its weights. For one picture it computes:

```python
x = image / 51 - 1                            # a uint8 picture (28, 28) as one channel: mean about 0, spread about 1
for l in 1, 2, ..., 20:
    x = relu(a[l] * conv3x3(x, K[l]) + b[l])
    if l == 6 or l == 13:
        x = max_pool_2x2(x)                   # 28 → 14 → 7
f = the largest value of each channel         # a global max pool: 16 numbers
z = f @ W + c                                 # 10 class scores; the prediction is argmax(z)
```

- `conv3x3(x, K)` is PyTorch's `Conv2d` with a 3×3 kernel, padding 1 and no bias: a cross-correlation that keeps the size of the map. `K[1]` has shape `(16, 1, 3, 3)` and the other nineteen have shape `(16, 16, 3, 3)`.
- `a[l]` and `b[l]` have shape `(16,)`: after the convolution, every channel is multiplied by a number of its own and has a number of its own added.
- `W` has shape `(16, 10)` and `c` has shape `(10,)`.

Twenty convolutions in a row with sixteen channels each: 44 730 numbers. Nothing leads around a layer, and there is no normalisation layer anywhere. What you see is the whole network.

## Try it plain first

Before anything else, build exactly this network in PyTorch and train it the way that has worked before.

- The layers: `nn.Conv2d(c_in, 16, 3, padding=1)` and a ReLU, twenty times, with the two pools, the global max and `nn.Linear(16, 10)`. In the judge's terms `a` is 1 and `b` is the convolution's own bias. Leave the initial weights as PyTorch makes them.
- The training: the recipe of the reference of `linear-to-cnn`. Scale the pictures as the judge does, take batches of 64, and use `AdamW` with a `OneCycleLR` schedule, here up to a learning rate of 0.01, for 20 epochs. That is a few seconds on a GPU.

Download this checkpoint's sample test: its `.npz` holds the 4000 training pictures and 1000 labelled test pictures (`_test_images`, `_test_labels`) to measure on. Then:

1. Watch the loss from epoch to epoch.
2. Feed one batch through the untrained network and print, after every layer, how much the layer's output differs from picture to picture: `h.std(dim=0).mean()` for an output `h` of shape `(64, 16, H, W)`.
3. Change the learning rate by a factor of 10, up and down, and train again. Try plain SGD as well.
4. Take fourteen of the twenty layers out, keeping two in front of each pool and two after the last, and train those six.

<!-- page -->

If you ran the experiment, you saw something like this.

- **The loss does not move.** It sits at 2.303 from the first epoch to the last. That is $\ln 10$, the loss of answering "one in ten" for every picture, and one test picture in ten is what the network gets right.
- **The pictures stop differing.** After the first layer of the untrained network, its output for one picture differs from its output for another by about 0.2 on average. After the fourth layer it is under 0.01, after the tenth 0.00002, and from the fifteenth on about a millionth, which is where the rounding noise of 32-bit numbers takes over. The numbers themselves are not small: the biases keep them near 0.04. They are just the same for every picture, to four or five digits. The last layer has nothing to classify.
- **No learning rate cures it.** With SGD, nothing between 0.001 and 1 moves the loss. With AdamW, every run at 0.01 and above ends at one in ten; lower rates sometimes crawl out late, but none comes near a trained network.
- **Six layers train.** The same layers with the same recipe, six deep instead of twenty, get between 98.0% and 99.6% of the test pictures right.

No single layer is broken. As PyTorch initialises it, each one hands on about a third of the difference between pictures that it receives. Four times in a row that is harmless. Twenty times in a row it is $0.35^{20} \approx 10^{-9}$. The same happens on the way back: the gradient is multiplied by a factor of that kind at every layer, and in the untrained network the gradient of the first layer's weights is millions of times smaller than that of the last layer's. The first layers are told nothing, so they never change, so nothing ever arrives.

A scale that is a little off at every layer, compounded over many layers: that is the trouble a deep network has that a shallow one does not, and it does not end with the first step. Even when the initial weights are chosen so that every layer hands on all of what it gets, training moves them, and nothing keeps the product of twenty factors near 1.

The layer you built in checkpoint 1 does. Whatever the layers in front of it did to a channel, it comes out with mean $\beta$ and standard deviation $|\gamma|$. Put an `nn.BatchNorm2d(16)` between every convolution and its ReLU, change nothing else, and train again.

## Handing it in

The judge's network has no normalisation layers, and it will not grow any. It has `a[l]` and `b[l]`: one multiplication and one addition per channel after every convolution.

That is enough. The second page after checkpoint 1 said what a batch normalisation layer is once the network is *used* rather than trained. Work out what `a[l]` and `b[l]` must be, so that the judge's network computes exactly what your trained network computes in `model.eval()`.

## Task

```python
def solve(train_images: np.ndarray, train_labels: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(4000, 28, 28)`, dtype `uint8`: 400 pictures of each class, shuffled. `train_labels` has shape `(4000,)`: their class ids, `0..9`.
- Train inside `solve` and return the judge's network as one flat real array of 44 730 numbers. For each layer in order: `K[l]` flattened in row-major order (PyTorch's own layout, so `conv.weight` as it is), then `a[l]`, then `b[l]`. After the twenty layers: `W` flattened row by row, then `c`. That is

```python
np.concatenate([K[1].ravel(), a[1], b[1], K[2].ravel(), a[2], b[2], ..., K[20].ravel(), a[20], b[20], W.ravel(), c])
```

numpy and PyTorch (`torch`, without torchvision) are available. The judge has an RTX 5060 Ti with 16 GB: train on `torch.device("cuda")`.

## Judging

Every test has 1000 hidden test pictures, drawn the same way as its training pictures. The judge runs the network above on them with your numbers, in float64, and a test passes when at least **97%** of the predictions are right. `solve` gets **40 seconds** per test, on the wall clock, for everything: moving the data to the GPU, training and packing the weights. The memory limit is 6 GB of RAM. There are 3 tests, run one after the other in the same process.

Training on a GPU is not exactly repeatable: the same code scores a few tenths of a percent differently from one run to the next. Leave yourself a margin.

## Note

- An `nn.BatchNorm2d` keeps $\gamma$ as `.weight`, $\beta$ as `.bias`, its record as `.running_mean` and `.running_var`, and $\varepsilon$ as `.eps`.
- **Check the hand-in before you submit.** Write the judge's forward pass yourself, in numpy or with `F.conv2d`, run it on your flat array for a few hundred of the sample's test pictures, and compare its scores with those of your `model.eval()`. They must agree to four or five digits. If they do and the accuracy is still poor, compare `model.eval()` with `model.train()` on the same pictures.
- `nn.Linear(16, 10)` keeps its weights as `(10, 16)`. The judge wants `W` as `(16, 10)`.
- A convolution in front of a batch normalisation needs no bias (the first page after checkpoint 1 said why). If you keep one, it is part of what `b[l]` has to reproduce (here it barely matters: a bias in front of a normalisation never trains).
- The reference adds twenty `nn.BatchNorm2d` to the plain network above, drops the biases of its convolutions and changes nothing else: the same optimiser, the same schedule up to 0.01, the same 20 epochs. It takes 4 to 6 seconds per test on an idle GPU and gets about 99.5% of the test pictures right (98.9% in its worst run of nine).
- **Other ways over the bar.** The judge sees 44 730 numbers and not how you got them, so batch normalisation is not the only way to pass; the pages after this checkpoint put the alternatives side by side. Pass it with the layer you built: half of what this checkpoint has to teach is in the hand-in.
- The result page draws the sample test: how much the pictures still differ after each of the twenty layers of the network you handed in, and the test pictures it got wrong.
