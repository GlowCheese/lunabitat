---
title: Normals, Areas and Lines Through Points
subject: linalg
rating: 1200
tags: [linear-algebra, geometry]
similar: [convex-hull, camera-projection]
skills: [cross-product, homogeneous-coordinates]
gist: "Cross products by hand: the unit normal and area of a 3D triangle for a vertex order, the signed area and on-screen side of three pixels, then lines and their meeting points as homogeneous 3-vectors."
composer: Fable 5.2
reviewer: Opus 5.5
---
Which way does a surface face? How large is a triangle? Is a pixel to the left of an edge or to the right of it? Which line passes through two pixels, and where do two lines cross? These read like five questions with five formulas. One operation answers them all: the **cross product**, which takes two vectors with three entries and returns a third.

The dot product of two vectors is a number that says how far they agree. Their cross product is a vector perpendicular to both. Its length is the area the two span between them, and its direction depends on which of the two comes first. Vision uses each of those three facts every day, on surfaces, on pixels and on the lines of a photograph.

Here you use them by hand. There are three checkpoints, each a short form of numbers and vectors, and every attempt draws other numbers:

1. **Checkpoint 1**: a triangle in space.
2. **Checkpoint 2**: three pixels of an image.
3. **Checkpoint 3**: pixels and lines of an image, each written as three numbers.

A checkpoint opens once the one before it is accepted. After each, a page looks back at what your numbers mean and at where vision uses them.

Each checkpoint explains what it needs, the cross product itself included. You should already be at ease with the dot product, with the length of a vector, and with the fact that two vectors are perpendicular exactly when their dot product is 0. Pencil and paper are enough: every answer comes out as an integer, a fraction or a square root.
