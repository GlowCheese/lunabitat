---
title: A Backbone Someone Else Trained
tier: 3
rating: 1700
tags: [learning, cnn]
similar: [linear-to-cnn, batchnorm-deep-net]
skills: [transfer-learning, generalization, cnn-training, normalization-layers]
composer: Fable 5.2
reviewer: Opus 5.5
gist: Use a small pretrained CNN, given as an array of weights, on runes it has never seen, first as frozen features with a linear layer trained on five chalk pictures per rune and handed in as weights (93%), then on runes drawn with a hollow pen from eight pictures each, where the frozen backbone falls short and the whole network is fine-tuned in PyTorch and handed in as weights, running statistics included (87% within a GPU time budget).
libraries: [torch]
needs: [gpu]
---
Almost no vision system you will read about starts from nothing. A detector, a segmentation network, a model that reads X-rays: each begins as a **backbone**, a network that somebody has already trained on a large task (most often on the million photographs of ImageNet), and carries on from its weights. Using what one task taught a network for another task is called **transfer learning**. This problem hands you a backbone small enough to take apart and lets you measure what it is worth.

## The pictures

Every picture is 32×32 and grey and shows one **rune**: a figure of 4 to 6 straight strokes, each joining two neighbouring points of a 3×3 grid of points (side by side, one above the other, or diagonal). The strokes of a rune hang together, every rune reaches from one side of the grid to the other both across and down, and any two runes differ in at least four strokes.

A rune is drawn in chalk, bright on dark, and no two drawings of it are alike:

- every point of the grid is a little out of place, differently in every drawing, as in handwriting;
- the rune is between 8 and 17 pixels across, stretched by up to 15% along each axis and turned by up to 15° either way;
- it lies anywhere near the middle of the canvas, its centre at least 10 pixels from every edge;
- the stroke width, the brightness and the contrast vary, the light falls unevenly across the picture, and there is sensor noise;
- 2 to 5 short stray strokes lie around it, sometimes across it.

## The backbone

Somebody has trained a small CNN to tell **200 runes** apart, on 560 000 pictures of them, 2800 of each. It gets 99.2% of new pictures of those runes right. Its last layer, the one with a score for each of the 200 runes, has been cut off. What remains is the backbone: it turns a picture into 128 numbers, its **features**.

```python
x = image / 51 - 1                        # a uint8 picture (32, 32) as one channel: this scaling, no other
for l in 1, 2, 3, 4:
    x = relu(bn[l](conv3x3(x, K[l])))
    if l < 4:
        x = max_pool_2x2(x)               # 32 → 16 → 8 → 4
f = the largest value of each channel     # a global max pool: 128 numbers
```

- `conv3x3(x, K)` is PyTorch's `Conv2d` with a 3×3 kernel, padding 1 and no bias: a cross-correlation that keeps the size of the map. `K[1]` has shape `(16, 1, 3, 3)`, `K[2]` has `(32, 16, 3, 3)`, `K[3]` has `(64, 32, 3, 3)` and `K[4]` has `(128, 64, 3, 3)`.
- `bn[l]` is a batch normalisation layer as it is *used*, not as it is trained (`batchnorm-deep-net`). It has four numbers per channel: a scale $\gamma$, a shift $\beta$, and the running mean $\mu$ and running variance $\sigma^2$ it recorded while the backbone was trained. For a value $z$ of a channel:

$$\mathrm{bn}(z) = \gamma \, \frac{z - \mu}{\sqrt{\sigma^2 + 10^{-5}}} + \beta$$

That is `nn.BatchNorm2d` in `eval()` mode, with $\gamma$ as its `.weight`, $\beta$ as its `.bias`, $\mu$ as `.running_mean` and $\sigma^2$ as `.running_var`.

You get the backbone as one flat `float32` array of 97 872 numbers, `backbone`. For each block in order it holds `K[l]` flattened in row-major order (PyTorch's own layout, so `conv.weight` as it is), then $\gamma$, $\beta$, $\mu$ and $\sigma^2$ of the block:

```python
np.concatenate([K[1].ravel(), gamma[1], beta[1], mean[1], var[1], K[2].ravel(), gamma[2], beta[2], mean[2], var[2], ..., K[4].ravel(), gamma[4], beta[4], mean[4], var[4]])
```

The four blocks take 208, 4736, 18 688 and 74 240 numbers.

## Checkpoints

In both checkpoints you get the backbone and a handful of labelled pictures of **20 runes it has never seen**: none of them is among its 200. The class ids `0..19` are dealt anew in every test, and so is the choice of runes: each test picks its twenty from 60 that the backbone has never seen.

1. **Checkpoint 1**: five pictures of each rune. You hand in a classifier that stands on the backbone, and the judge runs it on pictures you have not seen.
2. **Checkpoint 2**: twenty runes again, on new pictures, eight of each. Again the judge runs what you hand in on pictures you have not seen.

The second checkpoint opens once the first is accepted. Both run on the judge's GPU within a time budget, with numpy and PyTorch (`torch`, without torchvision). Between the checkpoints and at the end, a page or two look back at what you have just built: what a backbone knows, and why nearly everybody starts from one.
