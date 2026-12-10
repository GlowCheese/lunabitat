---
title: Lines in a picture
kind: answer
label_line: "{% if mode == 'join_first' %}The line $l$ through the pixels $P = ({{ P | join(', ') }})$ and $Q = ({{ Q | join(', ') }})${% else %}The line $l$ through $X$ and the pixel $R = ({{ R | join(', ') }})${% endif %}, as its vector $(a, b, c)$ from top to bottom. Any nonzero multiple passes"
label_point: "{% if mode == 'join_first' %}The pixel where $l$ meets the line $m$ (${{ eq_m }}$){% else %}The pixel $X$ where the lines $m$ (${{ eq_m }}$) and $k$ (${{ eq_k }}$) meet{% endif %}, with $x$ in the top box and $y$ in the bottom box"
label_far: "$m \times n$ for the lines $m$ (${{ eq_m }}$) and $n$ (${{ eq_n }}$), its three entries from top to bottom. Any nonzero multiple passes"
up_to_line: scale
up_to_far: scale
---
## Three numbers for a pixel, three for a line

A straight line in an image is the set of pixels $(x, y)$ with

$$
a x + b y + c = 0
$$

Three numbers describe it, so write the line as the vector $l = (a, b, c)$. Now give the pixel a third entry too, a 1: $(x, y)$ becomes $p = (x, y, 1)$. The equation of the line turns into a dot product,

$$
l \cdot p = a x + b y + c
$$

and **the pixel lies on the line exactly when $l \cdot p = 0$**.

These are **homogeneous coordinates**, and in them any nonzero multiple of a vector, negative ones included, stands for the same line or the same pixel.

- $(2a, 2b, 2c)$ is the same line as $(a, b, c)$: an equation multiplied by 2 has the same solutions.
- $(2x, 2y, 2)$ is on exactly the lines that $(x, y, 1)$ is on, so it stands for the same pixel. To read the pixel off a vector $(X, Y, W)$, divide by the last entry: it is $\left(\tfrac{X}{W}, \tfrac{Y}{W}\right)$.

## Join and meet

The cross product of two vectors is perpendicular to both: its dot product with each of them is 0. In homogeneous coordinates "the dot product is 0" means "lies on". So:

- **The line through two pixels** $p$ and $q$ is $l = p \times q$. Indeed $l \cdot p = 0$ and $l \cdot q = 0$: both pixels lie on it.
- **The pixel on two lines** $l$ and $m$ is $x = l \times m$. Indeed $l \cdot x = 0$ and $m \cdot x = 0$: it lies on both. A cross product does not usually end in 1, so the pixel appears only after the division by the last entry.

## Task

As in checkpoint 2, a pixel is $(x, y)$ with $x$ to the right and $y$ down, though no answer here depends on which way $y$ points. A point where two lines meet need not be a whole pixel, nor lie inside the picture: its coordinates may be fractions, or negative.

{% if mode == "join_first" -%}
Two pixels and a line are given. The line $m$ is ${{ eq_m }}$.

$$
P = ({{ P | join(', ') }}) \qquad Q = ({{ Q | join(', ') }}) \qquad m = {{ line_m | tex }}
$$

Submit:

- the line $l$ through $P$ and $Q$, as its vector $(a, b, c)$ from top to bottom. Any nonzero multiple of it passes.
- the pixel where $l$ meets $m$: $x$ in the top box, $y$ in the bottom box.
{%- else -%}
Two lines and a pixel are given. The line $m$ is ${{ eq_m }}$ and the line $k$ is ${{ eq_k }}$.

$$
m = {{ line_m | tex }} \qquad k = {{ line_k | tex }} \qquad R = ({{ R | join(', ') }})
$$

Submit:

- the pixel $X$ where $m$ and $k$ meet: $x$ in the top box, $y$ in the bottom box.
- the line $l$ through $X$ and $R$, as its vector $(a, b, c)$ from top to bottom. Any nonzero multiple of it passes.
{%- endif %}

Then one more cross product. The line $n$ is ${{ eq_n }}$:

$$
n = {{ line_n | tex }}
$$

It has no pixel in common with $m$, and yet the product $m \times n$ exists. Submit $m \times n$: its three entries from top to bottom. Here too any nonzero multiple passes.

## Example

Other numbers. The line through $P = (1, 2)$ and $Q = (3, 3)$ is

$$
\begin{bmatrix} 1 \\ 2 \\ 1 \end{bmatrix} \times \begin{bmatrix} 3 \\ 3 \\ 1 \end{bmatrix} = \begin{bmatrix} 2 \cdot 1 - 1 \cdot 3 \\ 1 \cdot 3 - 1 \cdot 1 \\ 1 \cdot 3 - 2 \cdot 3 \end{bmatrix} = \begin{bmatrix} -1 \\ 2 \\ -3 \end{bmatrix}
$$

which is the line $-x + 2y - 3 = 0$. Check: $-1 + 4 - 3 = 0$ for $P$ and $-3 + 6 - 3 = 0$ for $Q$. It meets the line $x + y - 9 = 0$ at

$$
\begin{bmatrix} -1 \\ 2 \\ -3 \end{bmatrix} \times \begin{bmatrix} 1 \\ 1 \\ -9 \end{bmatrix} = \begin{bmatrix} -15 \\ -12 \\ -3 \end{bmatrix}
$$

which, divided by $-3$, is the pixel $(5, 4)$. Check: $-5 + 8 - 3 = 0$ and $5 + 4 - 9 = 0$.

## Note

{% if mode == "join_first" -%}
Any multiple of $l$ will do for the second cross product: if the entries of $p \times q$ share a factor, you may divide it out first.
{%- else -%}
For the line through $X$ and $R$ you need $X$ as a vector of three entries. The cross product $m \times k$ is one already, before any division: every multiple of it stands for the same pixel.
{%- endif %}
