---
title: Along the Line and Away from It
subject: linalg
rating: 1000
tags: [linear-algebra, geometry]
similar: [ransac-line]
skills: [vector-projection, dot-product]
gist: Projection of a vector onto a non-unit direction, its orthogonal remainder, a point-to-line distance and a mirror image, by hand in 2D or 3D.
composer: Fable 5.2
reviewer: Opus 5.5
---
Fit a line to edge points, and each point is judged by how far it lies from the line. Shade a surface, and its brightness is how much of the light arrives along the normal. Look for a highlight, and it sits where the light, mirrored about that normal, meets the eye. All three are one move: taking a vector apart into the piece **along** a direction and the piece **away from** it.

Here you make that move by hand. An attempt gives you a vector and a direction, then a point and a line, in 2D or in 3D, all with small integer coordinates. Another attempt gives other numbers, and sometimes turns a question around.

There are three checkpoints, each a short form of numbers and vectors:

1. **Checkpoint 1**: the part of a vector that lies along a direction.
2. **Checkpoint 2**: the part that is left over, and how far a point is from a line.
3. **Checkpoint 3**: a vector and a point, seen from the other side of the line.

A checkpoint opens once the one before it is accepted. After each, a page looks back at what your numbers mean and where vision uses them.

Vectors are written as columns, points by their coordinates, such as $(x, y)$. Paper and a pencil are enough: every answer comes out as a fraction or a square root.
