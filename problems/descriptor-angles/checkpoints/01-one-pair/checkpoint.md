---
title: One pair, four numbers
kind: answer
fields: [norm_q, norm_c, dist, cos]
label_norm_q: "The length $\lVert q \rVert$ of the query"
label_norm_c: "The length $\lVert c_1 \rVert$ of the candidate"
label_dist: "The Euclidean distance $\lVert q - c_1 \rVert$ between them"
label_cos: "The cosine similarity of $q$ and $c_1$"
---
A matcher holds a query descriptor $q$ and the first candidate $c_1$ it wants to compare it with:

$$
q = ({{ q | join(", ") }}) \qquad c_1 = ({{ c1 | join(", ") }})
$$

Measure the pair.

- **Two lengths.** $\lVert q \rVert = \sqrt{q \cdot q}$, and the same for $c_1$.
- **The Euclidean distance** $\lVert q - c_1 \rVert$: subtract entry by entry, then take the length of what is left.
- **The cosine similarity**: $q \cdot c_1$ divided by $\lVert q \rVert \, \lVert c_1 \rVert$, a number between $-1$ and $1$ with no unit. It is the cosine of the angle between the two vectors.

## What to submit

The four numbers, in that order. Each has an exact form with at most one square root in it.

Keep your working ($q \cdot q$, $q \cdot c_1$ and the rest): the next checkpoint goes on with the same two vectors.
