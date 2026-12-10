---
title: A matrix times a vector
kind: answer
fields: [Ax, Ae]
label_Ax: "$Ax$ for $A = {{ A | tex }}$ and $x = {{ x | tex }}$: the first entry in the top box, the second in the bottom box"
label_Ae: "$A e_{{ k }}$ for the same $A$ and $e_{{ k }} = {{ ek | tex }}$"
---
A **matrix** is a rectangle of numbers. Here is one with two rows and two columns:

$$
\begin{bmatrix} 2 & 1 \\ -1 & 3 \end{bmatrix}
$$

Read it as two vectors standing side by side, its **columns**:

$$
a_1 = \begin{bmatrix} 2 \\ -1 \end{bmatrix} \qquad a_2 = \begin{bmatrix} 1 \\ 3 \end{bmatrix}
$$

A matrix can be multiplied by a vector, and the product is something you already know: a linear combination of the columns, with the entries of the vector as the coefficients.

$$
A x = x_1\,a_1 + x_2\,a_2 \qquad \text{where} \quad x = \begin{bmatrix} x_1 \\ x_2 \end{bmatrix}
$$

So $x$ has one entry per column of $A$, and $Ax$ is a vector with two entries again. With the matrix above and $x = (3, -2)$, written as a row to save space:

$$
3 \begin{bmatrix} 2 \\ -1 \end{bmatrix} - 2 \begin{bmatrix} 1 \\ 3 \end{bmatrix} = \begin{bmatrix} 4 \\ -9 \end{bmatrix}
$$

## Task

$$
A = {{ A | tex }} \qquad x = {{ x | tex }}
$$

1. Compute $Ax$.
2. Compute $A e_{{ k }}$ for the vector

$$
e_{{ k }} = {{ ek | tex }}
$$

which takes one step {% if k == 1 %}to the right and none up{% else %}up and none to the right{% endif %}.

## What to submit

The two vectors $Ax$ and $A e_{{ k }}$, each with its first entry in the top box and its second entry in the bottom box.
