---
title: A network in PyTorch
kind: code
libraries: [torch]
needs: [gpu]
time_budget: 20
mem_mb: 6144
samples: [0]
---
The same ten glyphs, drawn the same way. Three things change:

- the canvas is 48×48 and the glyph is **anywhere** on it (always completely inside);
- there is **clutter**: 4 to 8 stray strokes, each 3 to 8 pixels long, scattered over the picture and sometimes across the glyph;
- there are only **250** training pictures, 25 of each class.

## Try what you already have

Before you write anything new, find out what these changes do to the classifier you have just passed with. Download this checkpoint's sample test: its `.npz` holds the 250 training pictures, 2000 test pictures and, as `_test_labels`, the labels of those. Train your checkpoint 1 solution on it as it is ($D$ is now 2304), then:

1. measure its accuracy twice, on the pictures it was trained on and on the test pictures;
2. draw the columns of $W$ as 48×48 pictures, the way the result page drew them for you.

What did one weight mean when the glyph was always in the middle, and what can it mean now?

<!-- page -->

If you ran the experiment, you saw it: every training picture right, and about one test picture in ten, which is what guessing gets. The templates are noise with the ghosts of a few training glyphs in it. Each weight has learnt that its pixel was bright in some training picture of the class, and in a test picture the glyph is somewhere else.

The glyph can be in hundreds of places, and you have 25 examples of each class. A model that must learn every glyph at every place separately will never see enough of them. You need a model that learns what a stroke, a corner or an arrowhead looks like **once** and finds it wherever it turns up, and then answers "which glyph?" without caring where.

## Task

```python
def solve(train_images: np.ndarray, train_labels: np.ndarray, test_images: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(250, 48, 48)`, dtype `uint8`: 25 pictures of each class, shuffled. `train_labels` has shape `(250,)`: their class ids, `0..9`.
- `test_images` has shape `(2000, 48, 48)`, dtype `uint8`, drawn the same way.
- Train a model inside `solve` and return a `(2000,)` integer array: the class of every test picture.

numpy and PyTorch (`torch`, without torchvision) are available. The judge has an RTX 5060 Ti with 16 GB: train on `torch.device("cuda")`.

## Judging

A test passes when at least **97%** of its 2000 test pictures are right. `solve` gets **20 seconds** per test, on the wall clock, for everything: moving the data to the GPU, training and predicting. The memory limit is 6 GB of RAM. There are 3 tests, run one after the other in the same process.

Training on a GPU is not exactly repeatable: the same code scores a few tenths of a percent differently from one run to the next. Leave yourself a margin.

## Note

- The reference takes a second or two per test and scores about 99%. Twenty seconds are plenty for a plain training loop on the GPU. They are not enough to train on the CPU, or to search for hyperparameters inside `solve`.
- A convolution applies the same weights at every position, so its output says *where* each pattern was found, and moves when the picture moves. Somewhere between the last feature map and the ten scores, the *where* has to be thrown away.
- With 25 pictures per class there is little to hold back for validation. Measure on the sample's 2000 labelled test pictures instead, and compare with the accuracy on the pictures you train on: 100% against 85% is a model that memorises pictures, and more epochs make that worse, not better. One run is one draw: train again with another seed before you trust a number, good or bad.
- The cheapest cure for too few examples is to make more out of the ones you have. Which changes to a picture leave its class alone here, and which do not? (A quarter turn makes an arrow pointing up an arrow pointing right.)
- If a network with the right ending and enough variety in its training pictures still stalls around 95–96%, look at how the scale of its activations changes from one layer to the next, and from the first training step to the last. What would keep it steady?
- 250 pictures of 48×48 fit on the GPU as one tensor: index your batches out of it rather than feeding them from the CPU one at a time.
