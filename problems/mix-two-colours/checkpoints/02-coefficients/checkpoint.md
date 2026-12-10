---
title: Finding the coefficients
kind: answer
fields: [a, b]
label_a: "The coefficient $a$ of $u$ in $a\,u + b\,v = w$, for $u = {{ u | tex }}$, $v = {{ v | tex }}$ and $w = {{ w | tex }}$"
label_b: "The coefficient $b$ of $v$ in the same equation"
---
The same two arrows as before. This time the end point $w$ is given, and the coefficients are what you look for:

$$
u = {{ u | tex }} \qquad v = {{ v | tex }} \qquad w = {{ w | tex }}
$$

## Task

Find the numbers $a$ and $b$ with

$$
a\,u + b\,v = w
$$

Submit $a$, the coefficient of $u$, and $b$, the coefficient of $v$.

## How to get there

Two vectors are equal when their entries are, so this one vector equation is two ordinary equations in the two unknowns $a$ and $b$, one for the $x$ entries and one for the $y$ entries:

$$
a\,u_x + b\,v_x = w_x \qquad a\,u_y + b\,v_y = w_y
$$

Put your numbers in and solve them as you would any two equations: multiply one of them so that $a$ has the same factor in both, subtract, and only $b$ is left.

Then check. Compute $a\,u + b\,v$ as you did in checkpoint 1: if it is not $w$, something slipped on the way.

## Example

With $u = (2, 1)$, $v = (1, -3)$ and $w = (7, 0)$, written as rows, the two equations are

$$
2a + b = 7 \qquad a - 3b = 0
$$

The second says $a = 3b$. The first then reads $7b = 7$, so $b = 1$ and $a = 3$. Check: $3u + v = (6, 3) + (1, -3) = (7, 0)$.
