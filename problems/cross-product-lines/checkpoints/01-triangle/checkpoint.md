---
title: A triangle in space
kind: answer
fields: [n, area]
label_n: "The unit normal $n$ of the triangle for the vertex order ${{ order | join(', ') }}$, with $A = ({{ A | join(', ') }})$, $B = ({{ B | join(', ') }})$ and $C = ({{ C | join(', ') }})$: its $x$, $y$, $z$ entries from top to bottom"
label_area: "The area of the triangle $ABC$"
---
The **cross product** of two vectors of 3D space is a third vector:

$$
a \times b = \begin{bmatrix} a_2 b_3 - a_3 b_2 \\ a_3 b_1 - a_1 b_3 \\ a_1 b_2 - a_2 b_1 \end{bmatrix}
$$

The indices go round in a circle, $1 \to 2 \to 3 \to 1$: the first entry is built from the entries 2 and 3 of $a$ and $b$, the second from 3 and 1, the third from 1 and 2.

Three facts make this vector worth computing.

- **Its direction.** $a \times b$ is perpendicular to both $a$ and $b$, so $(a \times b) \cdot a = 0$ and $(a \times b) \cdot b = 0$. Two dot products therefore check any cross product you compute, and they catch a wrong sign in the middle entry, the usual slip.
- **Its length.** $\lVert a \times b \rVert$ is the area of the parallelogram that has $a$ and $b$ as two of its sides. Parallel vectors span no area: their cross product is the zero vector.
- **Its side.** Two opposite directions are perpendicular to the plane of $a$ and $b$. $a \times b$ is the one from whose tip, looking back at the plane, the turn from $a$ to $b$, the short way round, is counter-clockwise. Swap the two and you get the other one: $b \times a = -(a \times b)$.

The third fact is the **right-hand rule**. It holds in a right-handed frame, which is the usual one and the one of this checkpoint: draw $x$ to the right and $y$ up on a sheet of paper, and $z$ points out of the paper towards you.

## The normal of a triangle

In graphics and in 3D vision a surface is a mesh of triangles, and each triangle has to say which way it faces. It says so by the order of its vertices. For the vertex order $X, Y, Z$, take the two edges that leave $X$ and cross them in that order. The **normal** of the triangle is the result, scaled to length 1:

$$
n = \frac{(Y - X) \times (Z - X)}{\lVert (Y - X) \times (Z - X) \rVert}
$$

Seen from the side that $n$ points to, the vertices $X$, $Y$, $Z$ run counter-clockwise. The triangle itself is half of the parallelogram of its two edges.

## Task

A triangle has the vertices

$$
A = ({{ A | join(', ') }}) \qquad B = ({{ B | join(', ') }}) \qquad C = ({{ C | join(', ') }})
$$

Submit:

- $n$, its unit normal for the vertex order **${{ order | join(', ') }}$**, so with $X = {{ order[0] }}$, $Y = {{ order[1] }}$ and $Z = {{ order[2] }}$ in the formula above. Its $x$, $y$ and $z$ entries go from top to bottom. The sign counts: $-n$ is the normal of the other face.
- the area of the triangle.

## Example

Other points, with the vertex order $A, B, C$: $A = (1, 0, 1)$, $B = (2, 2, 1)$, $C = (1, 2, 2)$. The edges that leave $A$ are $B - A = (1, 2, 0)$ and $C - A = (0, 2, 1)$, written as rows to save space.

$$
(B - A) \times (C - A) = \begin{bmatrix} 2 \cdot 1 - 0 \cdot 2 \\ 0 \cdot 0 - 1 \cdot 1 \\ 1 \cdot 2 - 2 \cdot 0 \end{bmatrix} = \begin{bmatrix} 2 \\ -1 \\ 2 \end{bmatrix}
$$

Check: $(2, -1, 2) \cdot (1, 2, 0) = 0$ and $(2, -1, 2) \cdot (0, 2, 1) = 0$. The length is $\sqrt{4 + 1 + 4} = 3$, so $n = \left(\tfrac{2}{3}, -\tfrac{1}{3}, \tfrac{2}{3}\right)$ and the area is $\tfrac{3}{2}$.
