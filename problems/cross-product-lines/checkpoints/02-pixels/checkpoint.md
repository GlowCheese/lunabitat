---
title: Three pixels
kind: answer
fields: [d, area]
label_d: "$d$, the $z$ entry of $(B - A) \times (C - A)$, for the pixels $A = ({{ pix_a | join(', ') }})$, $B = ({{ pix_b | join(', ') }})$ and $C = ({{ pix_c | join(', ') }})$"
label_area: "The signed area of the triangle $ABC$ as the screen shows it: its area, with a plus sign if $C$ is on the left of the walk from $A$ to $B$ on the screen, and a minus sign if it is on the right"
---
## The cross product in the plane

Lay two vectors of the plane flat in space by giving each a third entry of 0. Two entries of their cross product vanish:

$$
\begin{bmatrix} u_x \\ u_y \\ 0 \end{bmatrix} \times \begin{bmatrix} v_x \\ v_y \\ 0 \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \\ u_x v_y - u_y v_x \end{bmatrix}
$$

It could not be otherwise: the result is perpendicular to the plane, and only the $z$ axis is. The one number that is left, $u_x v_y - u_y v_x$, is the **2D cross product**. It keeps two meanings from checkpoint 1.

- **Its size** is the area of the parallelogram on $u$ and $v$.
- **Its sign** is the side. On squared paper, with $x$ to the right and $y$ up, it is positive when the turn from $u$ to $v$ is counter-clockwise, which is to say when $v$ points to the left of $u$.

For three points $A$, $B$, $C$, take $u = B - A$ and $v = C - A$:

$$
d = (b_x - a_x)(c_y - a_y) - (b_y - a_y)(c_x - a_x)
$$

On squared paper, $d > 0$ means that $C$ lies to the left of someone who walks from $A$ to $B$, $d < 0$ that it lies to the right, and $d = 0$ that the three points are on one line. Half of it, $\tfrac{d}{2}$, is the **signed area** of the triangle $ABC$.

## On a screen

An image does not have the axes of squared paper. The pixel $(x, y)$ is in column $x$ and row $y$, and rows are counted from the top, so $y$ points **down** the screen.

The formula for $d$ takes numbers. It cannot know which way they will be drawn. What its sign says about left and right on a screen is for you to work out.

## Task

Three pixels of an image, as $(x, y)$ with $x$ to the right and $y$ down:

$$
A = ({{ pix_a | join(', ') }}) \qquad B = ({{ pix_b | join(', ') }}) \qquad C = ({{ pix_c | join(', ') }})
$$

Submit:

- $d$, the $z$ entry of $(B - A) \times (C - A)$, with the factors in this order.
- the signed area of the triangle $ABC$ as the screen shows it: its area, with a sign in front. Look at the image on a screen and walk from $A$ to $B$. The sign is **plus if $C$ is on your left**, which is when $A$, $B$, $C$ run counter-clockwise on the screen, and minus if $C$ is on your right.

## Note

A sign rule is easily taken the wrong way round. Three pixels you can picture, such as $(0, 0)$, $(1, 0)$ and $(0, 1)$, settle it in a few seconds.
