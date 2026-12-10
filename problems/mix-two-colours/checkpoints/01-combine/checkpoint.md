---
title: Scale and add
kind: answer
fields: [p]
label_p: "$p = {{ expr }}$ for $u = {{ u | tex }}$ and $v = {{ v | tex }}$: the $x$ entry in the top box, the $y$ entry in the bottom box"
---
A **vector** is a list of numbers treated as one thing. In the plane it has two entries, written as a column:

$$
u = \begin{bmatrix} u_x \\ u_y \end{bmatrix}
$$

Picture it as an **arrow**: $u_x$ steps to the right and $u_y$ steps up, where a negative entry goes left or down. The column of numbers and the arrow are the same vector. You compute with the numbers, and the arrow shows what the computation did.

There are two things to do with vectors.

- **Scale.** A number times a vector multiplies every entry: $c\,u$ has the entries $c\,u_x$ and $c\,u_y$. The arrow becomes $c$ times as long, and a negative $c$ turns it round.
- **Add.** Two vectors add entry by entry: $u + v$ has the entries $u_x + v_x$ and $u_y + v_y$. With arrows: walk along $u$, then along $v$ from where you stopped.

Do both at once and you have a **linear combination** of $u$ and $v$:

$$
a\,u + b\,v
$$

The numbers $a$ and $b$ are its **coefficients**: $a$ steps of $u$, then $b$ steps of $v$.

## Task

$$
u = {{ u | tex }} \qquad v = {{ v | tex }}
$$

Compute $p = {{ expr }}$.

Submit the two entries of $p$: the $x$ entry (to the right) in the top box, the $y$ entry (up) in the bottom box.

## Example

With other vectors, $u = (2, 1)$ and $v = (1, -3)$, written as rows here to save space:

$$
3u - 2v = \begin{bmatrix} 6 \\ 3 \end{bmatrix} - \begin{bmatrix} 2 \\ -6 \end{bmatrix} = \begin{bmatrix} 4 \\ 9 \end{bmatrix}
$$

On squared paper: three steps of $u$ take you from the origin to $(6, 3)$, and two steps *against* $v$ from there to $(4, 9)$.
