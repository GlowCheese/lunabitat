---
title: Where the Basis Lands
subject: linalg
rating: 800
tags: [linear-algebra, geometry, color]
similar: [rgb-to-gray, mix-two-colours]
skills: [matrix-vector, transforms-2d]
gist: "A matrix read by hand as a map: a matrix times a vector, the 2x2 matrix of a map of the plane, what a 3x3 colour-correction matrix does to one input and for one output, and the matrix of a drawing from space to paper."
composer: Fable 5.2
reviewer: Opus 5.5
---
Rotate a photo, correct the colours of a raw sensor, project a scene onto an image, run one layer of a network: each of these is a **matrix** times a vector, done once per pixel or once per point. Vision code is full of matrices, and most of them are easier to read than to compute. You can tell what a matrix does by looking at it, once you know where to look.

This problem is about where to look. It is the first problem on matrices of the linear-algebra track, and it builds on two things from the vector problems: linear combinations (*Mixing Two Colours*) and the dot product. Everything is done by hand, on small whole numbers.

There are four short checkpoints. Each asks for a few numbers, which you type into a form, and every attempt draws other numbers.

1. **Checkpoint 1**: a matrix and a vector, and what the one does to the other.
2. **Checkpoint 2**: a map of the plane, and the matrix that performs it.
3. **Checkpoint 3**: the matrix with which a camera corrects its colours.
4. **Checkpoint 4**: a drawing of a box.

A checkpoint opens once the one before it is accepted. After each, a short page looks back at what your numbers mean, and the last one shows where vision reads matrices in the same way.

Vectors are written as columns, and points by their coordinates, such as $(x, y)$, with $x$ to the right and $y$ up. Pencil and squared paper are enough.
