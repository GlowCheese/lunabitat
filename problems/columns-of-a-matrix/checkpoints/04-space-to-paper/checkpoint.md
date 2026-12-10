---
title: From space to paper
kind: answer
fields: [P, c]
shape_P: free
label_P: "The matrix $P$ of the drawing that puts $e_1$ at $({{ p1 | join(', ') }})$, $e_2$ at $({{ p2 | join(', ') }})$ and $e_3$ at $({{ p3 | join(', ') }})$: one row per line, entries separated by spaces"
label_c: "The point of the paper where the corner $({{ corner | join(', ') }})$ is drawn: its $x$ coordinate in the top box, its $y$ coordinate in the bottom box"
---
To draw a box on squared paper you need a map from space, where a point has three coordinates, to the paper, where it has two. The simplest such map is linear, and you have used it in every sketch of a cube: decide where one step along each of the three axes goes on the paper, and everything else follows.

Space has three basis vectors, one step along each axis:

$$
e_1 = \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix} \qquad e_2 = \begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix} \qquad e_3 = \begin{bmatrix} 0 \\ 0 \\ 1 \end{bmatrix}
$$

Every point of space is a combination of them: $(x, y, z) = x\,e_1 + y\,e_2 + z\,e_3$.

## Your drawing

The origin of space is drawn at the origin of the paper, and

- $e_1$ is drawn at the point $({{ p1 | join(", ") }})$ of the paper;
- $e_2$ is drawn at $({{ p2 | join(", ") }})$;
- $e_3$ is drawn at $({{ p3 | join(", ") }})$.

The drawing is linear: a combination of points of space is drawn at the same combination of their points on the paper.

## Task

1. Write the matrix $P$ of the drawing: the matrix for which $PX$ is the point of the paper where $X$ is drawn, whatever point $X$ of space is. How many rows and columns it has is for you to work out.
2. A box has one corner at the origin, its edges along the three axes, and the opposite corner at $({{ corner | join(", ") }})$. Where on the paper is that opposite corner drawn?

## What to submit

- $P$, typed as you would write it on paper: one row per line, entries separated by spaces. The form does not show how many rows and columns it expects.
- The point of the paper: its $x$ coordinate in the top box, its $y$ coordinate in the bottom box.
