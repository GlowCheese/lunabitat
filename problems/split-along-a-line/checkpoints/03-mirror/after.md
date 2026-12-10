## Keep one piece, turn the other round

A mirror on the line leaves the part along the line alone and reverses the part away from it:

$$
m = p - r = 2p - v = 2\,\frac{v \cdot d}{d \cdot d}\, d - v
$$

Because $p$ and $r$ are orthogonal, $\lVert m \rVert^2 = \lVert p \rVert^2 + \lVert r \rVert^2 = \lVert v \rVert^2$: a mirror changes no length. Your $m$ is as long as your $v$.

{% set G = "F" if mode == "forward" else "G" -%}
The point works the same way once the line is moved to the origin. The foot ${{ G }}$ of the perpendicular from ${{ X_name }}$ plays the part of $p$, and the image lies as far beyond the foot as ${{ X_name }}$ lies before it:

$$
{{ X_name }}' = {{ G }} - ({{ X_name }} - {{ G }}) = 2{{ G }} - {{ X_name }}, \qquad {{ G }} = A + k\,e, \qquad k = \frac{({{ X_name }} - A) \cdot e}{e \cdot e}
$$

Here $e = B - A = {{ e | tex }}$ and $k = {{ k_tex }}$. {% if mode == "forward" -%}
You may have met this foot already, on the way to the distance.
{%- else -%}
For the $Q$ of checkpoint 2 the foot $F$ was given, and its image is $2F - Q$ with no projection at all.
{%- endif %} Mirroring the coordinates of ${{ X_name }}$ across the direction $e$ alone, without moving by $A$ first, gives the image across the parallel line through the origin: another point.

## Where vision uses the split

- **Residuals.** The length of the part away from the line is the point-to-line distance: the inlier test of RANSAC, and the error whose squares total least squares adds up and makes as small as it can. For a plane it is the part along the unit normal that measures the distance, $\lvert n \cdot (Q - A) \rvert$.
- **Shading.** The length along the normal, with its sign, is the $n \cdot l$ of Lambert's law, which the look back at checkpoint 1 explained.
- **Highlights.** A shiny surface sends the light on in the mirror direction about its normal. With $d = n$ of unit length and $v = l$, your formula for $m$ reads $2\,(n \cdot l)\,n - l$, the reflection direction of the Phong model: the highlight is brightest where the eye looks back along it.

The split also carries most of the linear algebra ahead. Gram–Schmidt makes vectors orthogonal by taking projections away, one direction after another. Least squares projects onto a whole subspace at once, and its residual is orthogonal to every direction of that subspace: $r \cdot d = 0$ again, once per column.
