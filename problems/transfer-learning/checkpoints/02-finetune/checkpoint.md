---
title: Twenty runes, a second time
kind: code
time_budget: 20
mem_mb: 6144
samples: [0]
sample_expected: false
---
Twenty runes the backbone has never seen, and this time **eight pictures of each**: 160 training pictures. One thing has changed, and it is not the runes. It is the pen.

Every stroke is now **hollow**: where the chalk drew a solid stroke, this pen draws only its outline, a thin bright line around a dark middle, 2.4 to 3.6 pixels from one side of the outline to the other. Strokes that meet share one outline, so a rune is a single closed shape. The stray strokes are drawn with the same pen. Everything else is as before: the wobble, the sizes, the turning, the light and the noise.

## Try what you already have

Download this checkpoint's sample test. Its `.npz` holds the 160 training pictures and, as `_test_images` and `_test_labels`, 2000 labelled test pictures to measure on.

1. Run your checkpoint 1 solution on it as it is. It returns a linear layer for the backbone's features: compute the features of the test pictures yourself and measure that layer's accuracy.
2. Look at the nearest neighbours again: for a few test pictures, the training pictures whose features are closest.
3. Train the scratch network of the experiment in checkpoint 1 on the 160 pictures.

<!-- page -->

If you ran the experiment, you saw something like this.

- **The frozen backbone still knows something, and not enough.** The reference of checkpoint 1, as it is, gets 75% to 79% on the three tests here. In chalk it got 98% with fewer pictures.
- **A better layer on top does not rescue it.** Trained on shifted copies of the pictures, so that 160 of them go further, a linear layer on the frozen features reaches 81% to 84%. A stronger weight decay, or five such layers averaged into one: none of it gets past 85%.
- **From scratch, as before:** 67% to 73% with the recipe of the experiment.

The backbone learnt from chalk. A hollow stroke is two thin bright lines with dark between, and what it sets off in the network is not what a solid stroke sets off. A linear layer can weigh the 128 features differently. It cannot change what they respond to.

Yet most of what the backbone knows is still true. A rune is still strokes joined at the points of a grid, a wobble still does not matter, and a stray stroke is still not part of it. What is wrong sits inside the network, where a new last layer cannot reach.

## Fine-tuning

So do not freeze it. Build the backbone as a PyTorch module, load the weights you were given, put a new linear layer with 20 outputs on top, and then **train all of it** on the 160 pictures, by the same loss and the same kind of loop as any network. The pretrained weights are no longer the network. They are where its training starts. This is **fine-tuning**, and it is what most papers mean when they say a model was "initialised from ImageNet".

## Handing it in

The judge's network is the one of checkpoint 1, the backbone of the overview and then `z = f @ W + c`, but this time **every number in it is yours**: you hand the backbone back as well, in the layout it came in, with whatever your training has made of it.

That includes the normalisation layers as the judge uses them: $\gamma$, $\beta$, and the running mean and running variance that go into the overview's formula. The judge never sees a batch. Whatever statistics you hand in are the ones it normalises with.

## Task

```python
def solve(backbone: np.ndarray, train_images: np.ndarray, train_labels: np.ndarray) -> np.ndarray
```

- `backbone` has shape `(97872,)`, dtype `float32`: the same backbone, laid out as the overview says.
- `train_images` has shape `(160, 32, 32)`, dtype `uint8`: 8 pictures of each class, shuffled. `train_labels` has shape `(160,)`: their class ids, `0..19`.
- Return one flat real array of 100 452 numbers: first the 97 872 numbers of your backbone in the overview's layout (for each block `K`, $\gamma$, $\beta$, running mean, running variance), then `W` of shape `(128, 20)` flattened row by row, then `c` of shape `(20,)`:

```python
np.concatenate([your_backbone, W.ravel(), c])
```

numpy and PyTorch (`torch`, without torchvision) are available. Train on `torch.device("cuda")`.

## Judging

Every test has 2000 hidden test pictures, 100 of each of its runes, drawn the same way as its training pictures. The judge runs the network on them with your numbers, in numpy and float64: the picture scaled as `image / 51 - 1`, the four blocks exactly as the overview defines them, then `z = f @ W + c` and `argmax(z)`. A test passes when at least **87%** of the 2000 are right.

`solve` gets **20 seconds** per test, on the wall clock, for everything: loading the weights, moving the data to the GPU, training and packing. The memory limit is 6 GB of RAM. There are 3 tests, run one after the other in the same process.

Training on a GPU is not exactly repeatable: the same code scores up to a percent differently from one run to the next. Leave yourself a margin.

Besides the test pictures and their labels, the sample's `.npz` holds `_frozen_pred`: for each of its test pictures, the class that the backbone as it came says with a linear layer fitted to its features. The result page compares your network with it.

## Note

- **Two kinds of weights.** The new last layer starts from nothing and has everything to learn. The backbone's weights start from 560 000 pictures' worth of training and should move only as far as the new pen asks. One learning rate has to suit both, or each gets its own: an optimiser takes a list of groups, `[{"params": head.parameters(), "lr": ...}, {"params": body.parameters(), "lr": ...}]`. Either can pass. Measure what a rate ten times larger and ten times smaller than yours does before you settle.
- A pretrained start does not make 160 pictures many, and now every weight is free to fit them. What helped a network trained from scratch not to memorise its pictures still helps.
- A `BatchNorm2d` in a fine-tuned network can be run in two ways while it is trained: in `train()` mode it normalises with the statistics of each batch and moves its running mean and variance towards those of the new pictures; in `eval()` mode it keeps the statistics that came with the backbone while the weights around it change. Try both. Either way, what the judge uses is what is in `.running_mean` and `.running_var` when you pack.
- Those two are **buffers**, not parameters: `model.parameters()` does not list them, `model.state_dict()` does.
- **Check the hand-in before you submit.** Run the judge's forward pass yourself on your flat array, for the sample's test pictures (unpack it into a fresh module in `eval()` mode, or write the pass in numpy), and compare with the scores of the model you trained, in `eval()` mode. They must agree to about three digits (the judge works in float64, PyTorch in float32), and the predicted classes on all but a picture or two. If the accuracy of the model you trained is fine in `train()` mode and poor in `eval()` mode, look at the statistics.
- The reference trains everything with one learning rate, on shifted copies of the pictures, for 100 epochs. It takes one to three seconds per test and gets 92% to 94%.
- **Other ways over the bar.** The judge sees 100 452 numbers, not how you made them, and fine-tuning the whole backbone is not the only way to 87%. Fine-tuning only its last block gets 88% to 91%. Training from scratch passes as well, in nearly every run, once it is tuned: not with the recipe of the experiment, but with three times the epochs, batches of 16, a learning rate of 0.01 and thirty times PyTorch's usual weight decay it reaches 88% to 92%. In everything we tried, a backbone whose convolutions are handed back as they came stayed under the bar, 86% at best, whatever the last layer and whatever was done to the normalisation layers. The pages after this checkpoint put the numbers side by side.
- The result page draws the sample test: the test pictures your network got wrong, class by class, beside what the frozen backbone with a linear layer gets on the same pictures.
