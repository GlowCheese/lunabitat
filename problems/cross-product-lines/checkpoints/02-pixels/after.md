## Left on paper, right on screen

You found $d = {{ d }}$. On squared paper that would put $C$ on the {{ paper_side }} of the walk from $A$ to $B$. On the screen it is on the **{{ side }}**. The triangle has the area ${{ area_abs_tex }}$, so its signed area on the screen is ${{ signed_area_tex }}$: not $\tfrac{d}{2}$ but $-\tfrac{d}{2}$.

Turning the $y$ axis over is a mirror. Hold a sheet of squared paper up to a mirror, and every left turn on it becomes a right turn and every counter-clockwise round a clockwise one, while not one coordinate changes. So for pixels:

- $d > 0$: $C$ is on the **right** of $A \to B$, and $A$, $B$, $C$ run **clockwise** on the screen;
- $d < 0$: $C$ is on the **left**, and they run **counter-clockwise**.

Yours run {{ turn }}.

Checkpoint 1 says the same in its own words. With $x$ to the right and $y$ down, the right-hand rule sends $z$ into the screen, away from you. You look at the plane from behind, and from behind every triangle shows its other face.

Neither convention is the wrong one, but you must know which one you are in. The bank's *Convex Hull of a Shape* asks for the hull counter-clockwise as seen on screen, and that is why its condition on three consecutive vertices reads "$< 0$".

The order of the factors counted too: $(C - A) \times (B - A)$ is $-d$, the other side. In checkpoint 1 a swapped order turned the normal round. Here the sign is all there is.

## The orientation test

"On which side of $A \to B$ is $C$?" costs two multiplications and a subtraction. With integer pixels it is exact: no division, no square root, no angle, nothing to round. That makes it the workhorse of geometry on images.

- **Convex hull.** Go round the points in sorted order and keep a point only while the outline goes on turning the same way: one orientation test per decision, and nothing else.
- **Is a pixel inside a triangle?** It is when it lies on the same side of all three edges, which is three tests. A rasteriser decides this way which pixels a triangle covers.
- **Do two segments cross?** They do when the ends of each lie on opposite sides of the other: four tests.
- **The area of a polygon.** Add the signed areas of the triangles that a fixed point makes with each edge. The signs make everything outside the polygon cancel.

## Next

Twice now the cross product worked on arrows, the differences of points. In the last checkpoint it works on the points themselves, and on lines, once both are written with three numbers each.
