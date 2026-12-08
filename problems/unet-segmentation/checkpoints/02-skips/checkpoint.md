---
title: New scenes, same task
kind: code
libraries: [torch]
needs: [gpu]
time_budget: 180
mem_mb: 6144
samples: [0]
sample_expected: false
---
The same scenes, with two more kinds of thing in them:

- **wires**, class `4`: thin strokes of one to three straight pieces, between 1 and 2 pixels wide;
- **specks**, class `5`: dots 2 to 4 pixels across.

They lie on top of everything else, and like the shapes they are at least 20% of the grey range lighter or darker than whatever they cross. A scene has up to 3 wires (one scene in twenty has none) and 3 to 7 specks. Together they cover 2.6% of the pixels.

The judge still asks for the mean IoU, now over six classes. The wires count for a sixth of the score, exactly as much as the background does with forty times as many pixels.

## Try what you already have

Before you change anything, find out what the network you have just passed with makes of these scenes. Download this checkpoint's sample test: its `.npz` holds 800 training scenes with their masks, 200 test scenes and, as `_test_masks`, the true masks of those. Give your checkpoint 1 solution six outputs instead of four, train it on the sample as it is, then:

1. compute the IoU of each of the six classes on the test scenes;
2. draw a few of its masks beside the true ones, and look at the wires.

A wire is 1 or 2 pixels wide. How wide is one cell of your bottleneck?

<!-- page -->

If you ran the experiment, you saw it. Trained on these scenes, the reference of checkpoint 1 still gets an IoU of 0.95 on discs. It gets 0.59 on wires and 0.48 on specks, and its mean is 0.80. Its wires wobble and break, many specks are missing, and the points of its stars are still rounded.

The brief of checkpoint 1 named two needs, and pooling serves only one of them. Three pools let a cell of the 8×8 bottleneck see the whole scene, enough to know *what* is there. They also leave that cell standing for a patch of 8×8 pixels, and the decoder has to draw a stroke one pixel wide through that patch from a description. It mostly knows there is a wire; it no longer knows *exactly where*.

Pooling less is a poor way out. Every pool you drop gives back some of the "where" and takes away some of the "what"; on these small scenes it can be pushed over the bar with several times the computing, but networks for real photographs need far more pooling than this one, not less: there, a thing can be hundreds of pixels across.

So keep the encoder as it is, three pools and all. The exact "where" was never missing from your network: the first block of the encoder computes it, at 64×64, before anything is pooled. That block just has no idea what it is looking at. The bottleneck knows what, and the first block knows where. **Change the network so that the decoder has both.**

## Task

```python
def solve(train_images: np.ndarray, train_masks: np.ndarray, test_images: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(800, 64, 64)`, dtype `uint8`; `train_masks` has shape `(800, 64, 64)`, dtype `uint8`: classes `0` background, `1` disc, `2` square, `3` star, `4` wire, `5` speck, so `K = 6`.
- `test_images` has shape `(200, 64, 64)`, dtype `uint8`, made the same way.
- Train a network inside `solve` and return an integer array of shape `(200, 64, 64)`: the class of every pixel of every test scene.

As before, every pixel belongs wholly to one thing, and the thing drawn last lies on top: specks over wires over shapes. A wire stays inside the picture from end to end.

## Judging

The IoU of each class is taken over the 200 test scenes of a test together, as in checkpoint 1. A test passes when the **mean of the six IoUs is at least 0.96**; the score on the result page is that mean in thousandths, shown the same way as in checkpoint 1.

`solve` gets **180 seconds** per test on the wall clock, and 6 GB of RAM. There are 3 tests, run one after the other in the same process.

## Note

- Nothing has to be computed twice, and nothing new has to be learnt, to hand the decoder a finer map: the encoder made one of every size on its way down. `torch.cat([a, b], dim=1)` joins two maps of the same height and width along the channel axis; the convolution that takes the result then needs as many input channels as `a` and `b` have together.
- The reference is the reference of checkpoint 1 with three such lines added, trained for 60 epochs instead of 40: about 25 seconds per test on an idle GPU. It scores about 0.985. The bar is high on purpose: the outlines have to be right, not roughly right. At 30 epochs the same network scores about 0.97; at 20, about 0.95, below the bar.
- Specks are under one percent of the pixels, and a network that never says "speck" loses almost nothing on the loss. It is the last class to be learnt: with too small a network or too short a training its IoU can sit at 0 while everything else looks finished. If the judge's message shows that, train longer before you doubt the design.
- When a submission falls short, the judge's message lists the IoU of every class, and the result page shows the wrong pixels of the test scenes you got most wrong.
