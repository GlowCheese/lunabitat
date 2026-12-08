---
title: Twenty new runes
kind: code
time_budget: 20
mem_mb: 6144
samples: [0]
sample_expected: false
---
Twenty runes the backbone has never seen, in chalk, and **five pictures of each**: 100 training pictures. That is all the labelled data there is.

## Try what you already have

Before you touch the backbone, find out what 100 pictures are worth without it. Download this checkpoint's sample test: its `.npz` holds the 100 training pictures and, as `_test_images` and `_test_labels`, 1000 labelled test pictures to measure on.

Train a CNN on the 100 pictures **from scratch**, the way `linear-to-cnn` taught it:

- the network: the backbone's own architecture with fresh weights as PyTorch draws them (four blocks of `Conv2d(…, 3, padding=1, bias=False)`, `BatchNorm2d` and ReLU with 16, 32, 64 and 128 channels, a 2×2 max pool after each of the first three, a global max pool) and an `nn.Linear(128, 20)` on top;
- the training: `AdamW` with a `OneCycleLR` schedule up to 0.002, batches of 32, 100 epochs, every batch rolled by a random shift of up to 4 pixels each way.

Then:

1. measure its accuracy on the 100 training pictures and on the 1000 test pictures;
2. train it once more without the shifts, and measure again;
3. try to do better: more epochs, a wider network, another learning rate.

<!-- page -->

If you ran the experiment, you saw something like this.

- **It knows its 100 pictures and little else.** Every training picture right, and about 60% to 70% of the test pictures, depending on the test.
- **Without the shifts it has learnt nothing that carries over**: 15% to 19%, where guessing gets 5%.
- **Pushing helps, and it takes a lot of pushing.** Three times the epochs, batches of 16, a learning rate of 0.01 and a weight decay of 0.3, thirty times PyTorch's usual, reach 89% to 92%. Five such networks averaged get 94%. That is the best we found from scratch.

The network has about 100 000 weights and 100 pictures to set them by. Nothing in 100 pictures says that a rune with its corner a little out of place is the same rune, that a stray stroke is not part of it, or that a thick stroke and a thin one mean the same. A network can only learn that from examples of it, and 100 pictures hold few.

The backbone has seen it happen. It was trained on 560 000 pictures, and what it had to learn from them was not only its 200 runes: it was what a stroke is, how strokes meet, and what to ignore. None of that is about those 200 runes in particular.

## A classifier on borrowed features

So leave the backbone exactly as it is, and train only what comes after it. The judge has this network:

```python
f = backbone(image)        # the 128 features, computed as the overview says, with the weights you were given
z = f @ W + c              # 20 class scores; the prediction is argmax(z)
```

`W` has shape `(128, 20)` and `c` has shape `(20,)`. They are the only numbers the judge does not have, and you hand them in. This is the linear classifier of `linear-to-cnn`, with 128 features in the place of 400 pixels. Papers call a linear layer trained on the features of a frozen network a **linear probe**.

## Task

```python
def solve(backbone: np.ndarray, train_images: np.ndarray, train_labels: np.ndarray) -> np.ndarray
```

- `backbone` has shape `(97872,)`, dtype `float32`: the backbone's weights, laid out as the overview says.
- `train_images` has shape `(100, 32, 32)`, dtype `uint8`: 5 pictures of each class, shuffled. `train_labels` has shape `(100,)`: their class ids, `0..19`.
- Return one real array of shape `(129, 20)`: rows `0..127` are `W`, the last row is `c`.

numpy and PyTorch (`torch`, without torchvision) are available. The judge has an RTX 5060 Ti with 16 GB, though this checkpoint hardly needs it.

## Judging

Every test has 1000 hidden test pictures, 50 of each of its runes, drawn the same way as its training pictures. The judge computes the features `f` of each with the backbone, in numpy and float64, then

```python
z = f @ weights[:128] + weights[128]
```

and takes `argmax(z)`. A test passes when at least **93%** of the 1000 are right. There are 3 tests, each with its own twenty runes, and `solve` gets **20 seconds** for each. The memory limit is 6 GB of RAM.

The sample's `.npz` holds more than a hidden test shows you: besides `_test_images` and `_test_labels`, the judge's own features of the sample's pictures, `_train_features` of shape `(100, 128)` and `_test_features` of shape `(1000, 128)`.

## Example

One value through a normalisation layer of the backbone. With $\gamma = 1.5$, $\beta = 0.1$, a running mean of $0.5$ and a running variance of $0.25$, the value $z = 2$ becomes

$$1.5 \cdot \frac{2 - 0.5}{\sqrt{0.25 + 0.00001}} + 0.1 = 4.59991$$

and the ReLU after it leaves that as it is. Had the layer used the mean and variance of the batch in front of it instead, the answer would depend on the other pictures of the batch.

## Note

- **Check the loading before you train anything.** Build the backbone as a PyTorch module, copy the numbers into it, and compare its features of the sample's training pictures with `_train_features`. They must agree to three or four digits (the judge works in float64, PyTorch in float32). If they do not, look at three things: the scaling of the picture, `image / 51 - 1` and no other; the order of the four vectors of a normalisation layer; and whether the model is in `eval()` mode.
- A module is in training mode until you call `model.eval()`. In training mode a `BatchNorm2d` ignores the running mean and variance you loaded, normalises with the statistics of the batch in front of it, and moves its record towards them (a tenth of the way per batch, PyTorch's default momentum). On these pictures the features it then puts out happen to stay close to the right ones, and the slip costs little here; do not count on that anywhere else. The second checkpoint comes back to it.
- The features never change, so compute them once: everything this checkpoint trains, it trains on an array of shape `(100, 128)`. With all 100 rows in every step that takes a fraction of a second.
- `nn.Linear(128, 20)` keeps its weights as `(20, 128)`. The judge wants `W` as `(128, 20)`: transpose, do not reshape.
- **What gets over the bar.** The judge sees 2580 numbers, not how you found them. Softmax regression from zero weights on the features as they come is what the reference does: about 98%. Ridge regression on one-hot labels does as well with a strong penalty ($\lambda$ around 100 here; at $\lambda = 1$ it gets 86%, since 128 features and 100 pictures leave least squares free to fit noise). Scaling every feature to mean 0 and spread 1 first, and folding that into `W` and `c` afterwards, costs about two points here and still passes. Classifying by the nearest class mean of the features (also a linear layer) lands between 90% and 94%: over the bar on some tests and under it on others.
- The result page draws the sample test: the test pictures your layer got wrong, class by class, and two rows that compare the pixels of a picture with its features. Look at those two rows also when you pass.
