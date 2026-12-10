---
title: A colour-correction matrix
kind: answer
fields: [out, weights, value]
label_out: "The corrected colour of the raw pixel $({{ pure | join(', ') }})$, pure {{ colour }}, under $M = {{ M | tex }}$: red in the top box, green in the middle, blue at the bottom"
label_weights: "The weights of raw red, raw green and raw blue, from left to right, in the corrected {{ channel }} value"
label_value: "The corrected {{ channel }} value of the raw pixel $({{ raw | join(', ') }})$"
---
A camera sensor does not see colour the way a screen shows it. Its red, green and blue pixels each respond to a broad band of light, and the three bands overlap: red light also registers a little on the green pixels, green light on the red and blue ones. Shown as they are, raw colours look washed out. So a camera passes every pixel through a **colour-correction matrix** $M$ with three rows and three columns:

$$
\text{corrected colour} = M \cdot \text{raw colour}
$$

A colour is a column with red on top, green in the middle and blue at the bottom, as in *Mixing Two Colours*. Three entries change nothing in the rule of checkpoint 1: $M$ has three columns $m_1$, $m_2$, $m_3$, a raw colour $x$ has three entries, and

$$
M x = x_1\,m_1 + x_2\,m_2 + x_3\,m_3
$$

## Your camera

$$
M = {{ M | tex }}
$$

The matrix of a real camera has entries such as $1.62$ and $-0.41$. Yours is made of whole numbers, which makes it a stronger correction than a real one and changes nothing about how it is read.

## Task

1. A raw pixel is pure {{ colour }}: $x = ({{ pure | join(", ") }})$. What is its corrected colour?
2. The corrected {{ channel }} value of any pixel is a weighted sum of its three raw values:

$$
\text{corrected {{ channel }}} = w_R \cdot \text{raw red} + w_G \cdot \text{raw green} + w_B \cdot \text{raw blue}
$$

What are the weights $w_R$, $w_G$ and $w_B$?

3. What is the corrected {{ channel }} value of the raw pixel $({{ raw | join(", ") }})$?

## What to submit

- The corrected colour of pure {{ colour }}: red in the top box, green in the middle, blue at the bottom.
- The three weights in one row of boxes: $w_R$, $w_G$, $w_B$ from left to right.
- The corrected {{ channel }} value of $({{ raw | join(", ") }})$: one number.

Give every number as the matrix produces it, negative ones included. A camera clips its colours to what a screen can show only at a later stage.

## Note

Question 1 takes no arithmetic if you look at the raw pixel for a moment. For question 2, write out the {{ channel }} entry of $x_1\,m_1 + x_2\,m_2 + x_3\,m_3$ and see where its three numbers sit in $M$.
