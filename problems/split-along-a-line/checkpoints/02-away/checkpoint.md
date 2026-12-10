---
title: What is left over
kind: answer
fields: [r, dist]
label_r: "The part $r$ of $v = {{ v | tex }}$ that is orthogonal to $d = {{ d | tex }}$"
label_dist: "The distance from $Q = ({{ (Q_t if mode == 'reverse' else Q) | join(', ') }})$ to the line through $A = ({{ A | join(', ') }})$ and $B = ({{ B | join(', ') }})$"
---
## The other piece

The same vectors as before:

$$
v = {{ v | tex }} \qquad d = {{ d | tex }}
$$

You found $p$, the part of $v$ along $d$. Now give the other piece of the split $v = p + r$: the part $r$ with $r \cdot d = 0$.

## A point and a line

A line in a picture rarely passes through the origin, and the usual question about it is how far some point lies from it. The **distance** from a point to a line is the distance to the nearest point of the line. That nearest point is the **foot of the perpendicular**: the segment from it to the point meets the line at a right angle.

{% if mode == "forward" -%}
The line passes through $A = ({{ A | join(', ') }})$ and $B = ({{ B | join(', ') }})$. The point is $Q = ({{ Q | join(', ') }})$.

How far is $Q$ from the line?
{%- else -%}
The line passes through $A = ({{ A | join(', ') }})$ and $B = ({{ B | join(', ') }})$. Of the point $Q = ({{ Q_t | join(', ') }})$ one coordinate, $t$, has been lost. What is still known is the foot of the perpendicular from $Q$ to the line: $F = ({{ F | join(', ') }})$.

How far is $Q$ from the line?
{%- endif %}

## What to submit

- $r$: its {{ dim }} entries, first coordinate at the top.
- The distance: one number, never negative.

{% if mode == "forward" -%}
## Note

Checkpoint 1 was about a line through the origin. Move every point by the same vector and no distance changes.
{%- endif %}
