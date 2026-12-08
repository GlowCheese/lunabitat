---
title: Locating Keypoints with a CNN
tier: 3
rating: 1700
tags: [keypoints, cnn, learning, localization]
similar: [document-corners, linear-to-cnn, unet-segmentation]
skills: [keypoint-heatmaps, cnn-training, generalization]
composer: Fable 5.2
reviewer: Opus 5.5
gist: Train CNNs in PyTorch that locate the four corners of a card among clutter, first by regressing the coordinates (85% within 6 px), then as heatmaps read with a soft-argmax (85% within 0.5 px), within a GPU time budget.
libraries: [torch]
needs: [gpu]
---
A classifier says *what* is in a picture. A great deal of vision asks *where* instead: the joints of a body, the landmarks of a face, the corners of the page a scanner app has to flatten. Such points are called **keypoints**, and in this problem you train networks that find them.

Each picture is 96×96 and grey, and shows one **card** lying on a desk: a bright quadrilateral with a few dark lines of "text" on it. It is seen at a slight angle, so its opposite sides are not quite parallel, it is turned by at most 25° either way, and it lies anywhere, completely inside the picture. There is clutter: stray strokes, bright and dark, over the desk and over the card; a few faint discs on the desk; a textured desk, uneven light, lens blur and sensor noise.

The keypoints are the card's four **corners**:

- A corner is a point $(x, y)$: $x$ runs along the columns and $y$ along the rows, in pixels. The centre of the top-left pixel is $(0, 0)$, and a corner is rarely at a pixel centre: $(17.31, 40.85)$ is a corner.
- The corners come in the order **top-left, top-right, bottom-right, bottom-left** of the card itself. The card is never turned by more than 25°, so its top-left corner is also the one you would call top-left in the picture.
- Every corner is at least 3 pixels inside the picture, and no stray stroke comes within 3 pixels of one.

In `document-corners` you found such corners with rules made by hand: a threshold, a mask, its extreme points. Here a network has to learn the rest: you get 1000 pictures with their corners. The judge checks only the points, so a pipeline made by hand would be judged the same way; the lesson is in the network.

There are two checkpoints. In each you train a network in PyTorch inside `solve`, on the GPU and within a time budget, and return the corners of 500 pictures it has not seen:

1. **Checkpoint 1**: a CNN that outputs the eight coordinates.
2. **Checkpoint 2**: a second network for new pictures of the same kind.

A corner counts as found when your point is within $r$ pixels of the true one, and a test passes when a large enough share of its 2000 corners are found. Papers call this measure **PCK**, the percentage of correct keypoints. Each checkpoint names its $r$ and its share.

The second checkpoint opens once the first is accepted. Between them and at the end, a page or two look back at what you have just built: where it errs, and why the networks in the papers end the way they do.
