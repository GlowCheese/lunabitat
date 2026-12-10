---
title: Two lamps
kind: answer
fields: [a, b, t]
label_a: "The power $a$ of lamp U in $a\,u + b\,v = w$, for $u = {{ lu | tex }}$, $v = {{ lv | tex }}$ and $w = {{ w_tex }}$ (red, green, blue from top to bottom)"
label_b: "The power $b$ of lamp V"
label_t: "The {{ ch_t }} reading $t$ of the wall at those powers"
---
A camera pixel reads three numbers: how much red, green and blue light reached it. That is a vector with three entries, and from here on red is on top, green in the middle, blue at the bottom.

Two coloured lamps, U and V, shine on a white wall in a dark room, and a camera looks at the wall. With lamp U alone at power 1 the camera reads $u$, with lamp V alone at power 1 it reads $v$, in the raw units of its sensor:

$$
u = {{ lu | tex }} \qquad v = {{ lv | tex }}
$$

Light adds up, and a raw sensor reading is proportional to the light that falls on it. So with lamp U at power $a$ and lamp V at power $b$, the camera reads the linear combination

$$
a\,u + b\,v
$$

A power is not limited to 1 (at power 2 a lamp gives twice its light), but it cannot be negative.

## Task

You want the wall to read **{{ target[0] }} in {{ ch_1 }}** and **{{ target[1] }} in {{ ch_2 }}**. Call the {{ ch_t }} reading that comes with them $t$:

$$
a\,u + b\,v = w = {{ w_tex }}
$$

Find the powers $a$ and $b$ that do it, and the reading $t$.

Submit $a$ (lamp U), $b$ (lamp V) and $t$ ({{ ch_t }}).

## How to get there

Three entries make three equations, one per channel, in the unknowns $a$, $b$ and $t$. Two of them, the {{ ch_1 }} one and the {{ ch_2 }} one, do not hold $t$: they are checkpoint 2 again. The third then tells you $t$.
