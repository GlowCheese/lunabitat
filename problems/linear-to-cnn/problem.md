---
title: From a Linear Classifier to a CNN
tier: 3
rating: 1700
tags: [learning, cnn, classification]
similar: [classify-shapes, max-pool]
skills: [linear-classifier, training-loop, cnn-training, pooling, normalization-layers, generalization]
gist: Softmax regression by hand in numpy on centred glyphs (95%), then a small CNN in PyTorch on glyphs placed anywhere among clutter (97% within a GPU time budget).
---
Every vision model you will read about convolves. This problem lets you find out why, by first building the model that does not.

Each picture shows one of ten **glyphs**: a plus, a cross, a ring, a square, a triangle, two bars lying, two bars standing, an arrow pointing up, an arrow pointing right, a corner. They are bright strokes on a darker background, and no two drawings are alike: the size, the stroke width, the brightness and the contrast vary, the glyph is turned by up to 12° either way, the light falls unevenly across the picture, and there is sensor noise.

1. **Checkpoint 1**: the glyph sits in the middle of a small canvas. You train a linear classifier by hand, in numpy, and return its weights.
2. **Checkpoint 2**: the glyph sits anywhere on a larger canvas, among stray strokes, and there are far fewer examples. You train a model in PyTorch on the GPU, within a time budget.

The class ids `0..9` are dealt to the ten glyphs anew in every test, so a model has to be trained on the pictures it is handed.
