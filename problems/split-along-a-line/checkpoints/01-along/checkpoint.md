---
title: The part along a direction
kind: answer
fields: [p]
label_p: "The projection $p$ of $v = {{ v | tex }}$ onto $d = {{ d | tex }}$"
shape_p: free
---
A direction $d$ spans a line through the origin: all the multiples $c\,d$. Any vector $v$ can be reached by going along that line first and then straight away from it, at a right angle:

$$
v = p + r, \qquad p = c\,d \ \text{ for some number } c, \qquad r \cdot d = 0
$$

Only one pair $p$, $r$ does this. The first piece, $p$, is the **projection** of $v$ onto $d$: the point of the line that is nearest to the tip of $v$, the shadow that $v$ casts on the line when the light falls at a right angle to it.

## Your vectors

$$
v = {{ v | tex }} \qquad d = {{ d | tex }}
$$

## What to submit

The projection $p$ of $v$ onto $d$. Type it on one line; if your answer has several entries, put spaces between them, first coordinate first.

## Note

- Nothing above asks $d$ to have length 1, and yours does not.
- You can check your answer before you send it: what is left of $v$ once $p$ is taken away has to be orthogonal to $d$.
