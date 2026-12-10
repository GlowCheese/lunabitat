## The remainder is a distance

$r = v - p$ is what the line along $d$ cannot account for, and its length means something. $p$ is the point of that line nearest to the tip of $v$, so $\lVert r \rVert$ is how far the tip of $v$ is from the line. Every other point of the line is farther: the way from it to $v$ is the same $r$ plus a step along the line, at a right angle to $r$, and by Pythagoras the step can only add.

The same right angle splits the lengths as cleanly as the vectors:

$$
\lVert v \rVert^2 = \lVert p \rVert^2 + \lVert r \rVert^2
$$

## A line that misses the origin

Move everything by $-A$ and the line passes through the origin again. Its direction is $e = B - A = {{ e | tex }}$, and the point becomes $w = Q - A$.

{% if mode == "forward" -%}
With your numbers $w = {{ w | tex }}$, $w \cdot e = {{ we }}$ and $e \cdot e = {{ ee }}$. The part of $w$ along $e$ leads from $A$ to the foot of the perpendicular, and the rest leads from the foot to $Q$:

$$
F = A + \frac{w \cdot e}{e \cdot e}\, e, \qquad \text{distance} = \Bigl\lVert\, w - \frac{w \cdot e}{e \cdot e}\, e \,\Bigr\rVert
$$

When only the distance is wanted, Pythagoras saves the subtraction:

$$
\text{distance}^2 = \lVert w \rVert^2 - \frac{(w \cdot e)^2}{e \cdot e} = {{ ww }} - {{ along2_tex }} = {{ dist2_tex }}
$$

Another attempt may ask this the other way round: the foot is given, a coordinate of $Q$ is not.
{%- else -%}
Your attempt asked the question the other way round. With the foot given, the split is already made: $Q - F$ is the remainder, and a remainder is orthogonal to the direction of its line. That is one equation for the one lost coordinate:

$$
(Q - F) \cdot e = 0 \quad\Longrightarrow\quad t = {{ t }}, \qquad Q - F = {{ n | tex }}
$$

The distance is the length of that remainder, whose square is $\lVert Q - F \rVert^2 = {{ nn }}$, and nothing had to be projected. When the foot is what is missing, as it is for $R$ in the next checkpoint, projecting finds it: the part of $w$ along $e$ leads from $A$ to the foot,

$$
F = A + \frac{w \cdot e}{e \cdot e}\, e
$$

and here $w \cdot e = {{ we }}$ and $e \cdot e = {{ ee }}$ lead to the $F$ you were given.
{%- endif %}

<!-- page -->

## The inlier test

This distance is the **residual** of a point with respect to a line. RANSAC draws a line through two points picked at random and counts the points whose residual is under a threshold, over and over, so a robust line fit is mostly this one computation.

In 2D it is usually done from the other side. A line $ax + by + c = 0$ with $a^2 + b^2 = 1$ has the unit normal $n = (a, b)$, and the distance of $Q$ from it is $\lvert n \cdot Q + c \rvert = \lvert n \cdot (Q - A) \rvert$: the scalar component of $Q - A$ along the normal. Splitting along the line and keeping the remainder, or splitting along the normal and keeping the projection: it is the same split, read from either end.

## Next

You now hold both pieces, of the vector and of the point. One more thing comes out of the split: the view from the other side of the line.
