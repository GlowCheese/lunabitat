---
title: The other side
kind: answer
fields: [m, q]
label_m: "The mirror image $m$ of $v = {{ v | tex }}$ across the line through the origin along $d = {{ d | tex }}$"
label_q: "The mirror image ${{ X_name }}'$ of ${{ X_name }} = ({{ X | join(', ') }})$ across the line through $A = ({{ A | join(', ') }})$ and $B = ({{ B | join(', ') }})$"
---
The **mirror image** of a point across a line is the point on the other side of the line that lies on the same perpendicular, at the same distance. A point of the line is its own image.{% if dim == 3 %} In 3D this is a half turn about the line.{% endif %}

## The vector

$$
v = {{ v | tex }} \qquad d = {{ d | tex }}
$$

The line is the one through the origin along $d$. Give the mirror image $m$ of $v$ across it: the vector whose tip is the image of the tip of $v$.

## The point

{% if mode == "forward" -%}
The line passes through $A = ({{ A | join(', ') }})$ and $B = ({{ B | join(', ') }})$, and the point is $Q = ({{ Q | join(', ') }})$, all as before. Give the mirror image $Q'$ of $Q$ across this line.
{%- else -%}
The line still passes through $A = ({{ A | join(', ') }})$ and $B = ({{ B | join(', ') }})$. Your $Q$ came with its foot, so its image would be one step away. Here is another point, and nothing else about it: $R = ({{ X | join(', ') }})$. Give the mirror image $R'$ of $R$ across this line.
{%- endif %}

## What to submit

- $m$: its {{ dim }} entries, first coordinate at the top.
- ${{ X_name }}'$: its {{ dim }} coordinates, first coordinate at the top.

## Note

Think about which piece of the split a mirror changes, and which it leaves alone.
