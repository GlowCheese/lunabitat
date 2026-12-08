---
title: From a Linear Classifier to a CNN
tier: 3
rating: 1700
tags: [learning, cnn, classification]
similar: [classify-shapes, max-pool]
skills: [linear-classifier, training-loop, cnn-training, pooling, normalization-layers, generalization]
gist: Softmax regression by hand in numpy on centred glyphs (95%), then a small CNN in PyTorch on glyphs placed anywhere among clutter (97% within a GPU time budget).
composer: Fable 5.2
reviewer: Opus 5.5
---
Every vision model you will read about convolves. This problem lets you find out why, by first building the model that does not.

Each picture shows one of ten **glyphs**: a plus, a cross, a ring, a square, a triangle, two bars lying, two bars standing, an arrow pointing up, an arrow pointing right, a corner. They are bright strokes on a darker background, and no two drawings are alike: the size, the stroke width, the brightness and the contrast vary, the glyph is turned by up to 12° either way, the light falls unevenly across the picture, and there is sensor noise.

You train two classifiers for these pictures, one per checkpoint, and each has to reach an accuracy bar on pictures it has not seen:

1. **Checkpoint 1**: a linear classifier, trained by hand in numpy. You hand in its weights.
2. **Checkpoint 2**: a network, trained in PyTorch. You hand in its predictions for a set of test pictures.

The second checkpoint opens once the first is accepted. Between them and at the end, a page or two look back at what you have just built: what it knows, and why the second model is designed the way it is.

The class ids `0..9` are dealt to the ten glyphs anew in every test, so a model has to be trained on the pictures it is handed.
