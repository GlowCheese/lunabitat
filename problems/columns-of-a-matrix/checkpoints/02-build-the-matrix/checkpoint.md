---
title: Building the matrix
kind: answer
fields: [B, q]
label_B: "The matrix $B$ of the linear map that sends $(1, 0)$ to $({{ b1 | join(', ') }})$ and $(1, 1)$ to $({{ corner_far | join(', ') }})$, entry by entry as you would write it on paper"
label_q: "The point where $Q = ({{ Q | join(', ') }})$ lands: its $x$ coordinate in the top box, its $y$ coordinate in the bottom box"
---
Imagine a sheet of squared paper made of rubber. Pin it down at the origin, then stretch it, turn it, slant it or flip it over, in any way that keeps the grid lines straight, parallel and evenly spaced. Every point of the sheet moves to a new place. A map of the plane that works like this is called **linear**.

In symbols, a linear map keeps linear combinations: if $u$ lands on $u'$ and $v$ lands on $v'$, then $a\,u + b\,v$ lands on $a\,u' + b\,v'$.

Multiplying by a matrix is a map of this kind, as the last page showed. This checkpoint goes from the map to its matrix.

Every point is a combination of the two basis vectors, $(x, y) = x\,e_1 + y\,e_2$. So a linear map is known completely once you know where it sends $e_1$ and $e_2$. Where it sends any two points that are not on one line through the origin is just as good, since both basis vectors are combinations of them.

## Your map

- The point $(1, 0)$, the tip of $e_1$, lands on $({{ b1 | join(", ") }})$.
- The point $(1, 1)$ lands on $({{ corner_far | join(", ") }})$.

## Task

1. Write the matrix $B$ of this map: the matrix for which $Bx$ is the landing point of $x$, whatever $x$ is.
2. Where does the point $Q = ({{ Q | join(", ") }})$ land?

## What to submit

- $B$, entry by entry as you would write it on paper: the form shows two rows of two boxes.
- The landing point of $Q$: its $x$ coordinate in the top box, its $y$ coordinate in the bottom box.
