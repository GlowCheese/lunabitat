---
title: Boxes Around Glyphs
tier: 3
rating: 1800
tags: [detection, cnn, learning]
similar: [average-precision, nms, keypoint-heatmaps]
skills: [detection-head, box-encoding, average-precision, nms, cnn-training]
gist: Find glyphs among clutter with boxes and classes, first one glyph per picture by regressing its box with a CNN (60% right at IoU 0.5), then none to six per picture, decoding a grid detector's raw output with NMS in numpy and training a one-stage grid detector in PyTorch within a GPU time budget (mean of mAP at IoU 0.5 and 0.75 at least 0.85).
composer: Fable 5.2
reviewer: Opus 5.5
---
A classifier says *what* is in a picture. A **detector** also says *where*: it draws a box around what it has found and names it. A camera needs such a box to focus on a face and a car needs one to brake for a pedestrian, and nearly every system that reads a whole scene starts with one. In this problem you go from a network that classifies to one that detects, and find out on the way why detectors are built as they are.

The pictures are 96×96 and grey. They show **glyphs**, drawn as bright strokes on a darker background, of five kinds:

- class `0`: a plus;
- class `1`: a cross;
- class `2`: a ring;
- class `3`: a square;
- class `4`: a triangle.

No two drawings are alike. A glyph is between 10 and 42 pixels wide and as much high, its width and height stretched separately, by up to a quarter each. It is turned by up to 12° either way, and its stroke width and its brightness vary. Around it there is clutter: 4 to 9 stray strokes, each 3 to 9 pixels long, sometimes across a glyph. The light falls unevenly over the picture, and there is sensor noise.

## Boxes

The **box** of a glyph is the smallest upright rectangle around its ink, written `[x1, y1, x2, y2]`: its left, top, right and bottom side.

- `x` runs along the columns and `y` along the rows, in pixels, and both are real numbers: `[17.3, 40.9, 38.0, 66.2]` is a box.
- The top-left corner of the picture is `(0, 0)` and its bottom-right corner is `(96, 96)`. Pixel `image[r, c]` is the square from `(c, r)` to `(c + 1, r + 1)`.
- Every box lies at least one pixel inside the picture.

Two boxes are compared by their **IoU**, as in `box-iou`: the area they share, divided by the area they cover together.

$$\mathrm{IoU}(A, B) = \frac{|A \cap B|}{|A \cup B|}$$

## Checkpoints

There are three, and each opens once the one before it is accepted:

1. **Checkpoint 1**: a network, trained in PyTorch, that says which glyph a picture shows and where it is.
2. **Checkpoint 2**: no training. A function in numpy turns numbers into boxes.
3. **Checkpoint 3**: a second network, trained in PyTorch.

The two networks are trained inside `solve`, on the GPU and within a time budget, and are judged on pictures they have not seen. Each checkpoint names its measure and its bar. The judge checks only the boxes and classes, so a pipeline made by hand, a threshold and connected components with a classifier per blob, would be judged the same way; the lesson is in the network.

Between the checkpoints and at the end, a page or two look back at what you have just built: what it can do, what it cannot, and why the detectors in the papers look the way they do.
