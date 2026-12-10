## One product, two answers

For the order ${{ order | join(', ') }}$ you crossed the two edges that leave ${{ order[0] }}$:

$$
({{ order[1] }} - {{ order[0] }}) \times ({{ order[2] }} - {{ order[0] }}) = {{ e1 | tex }} \times {{ e2 | tex }} = {{ cross | tex }}
$$

Its length is ${{ norm_tex }}$. That is the area of the parallelogram of the two edges, and the triangle is half of it: ${{ area_tex }}$. The same vector divided by its length is $n$. The length gave the area and the direction gave the normal, from one computation.

Three things to keep.

- **The half.** The length of a cross product is always the parallelogram. A triangle's area is the one place where a $\tfrac12$ has to be added by hand, and it is the easiest thing in this problem to forget.
- **The order is the orientation.** Start from another vertex and go round the same way (${{ same_orders[0] }}$ or ${{ same_orders[1] }}$) and you get the same $n$. Go round the other way (${{ flipped_order }}$) and you get $-n$: the same triangle, seen from behind. The area does not care about the order. The normal is nothing but the order.
- **The middle entry.** A popular way to compute a cross product covers one row at a time and takes the $2 \times 2$ pattern of the other two. For the middle entry that gives $a_1 b_3 - a_3 b_1$, which is the right number with the wrong sign: the middle entry needs a minus in front. The length cannot tell, so the area still comes out right, but the direction is off, and only the dot-product check shows it.

## What a renderer does with a normal

**Back-face culling.** The triangles of a closed surface are ordered so that every normal points outwards. A camera at the point $E$ then sees the outside of a triangle only when $n$ points into the camera's half of space:

$$
n \cdot (E - A) > 0
$$

Any vertex of the triangle may stand in for $A$. When the number is negative the triangle is on the far side of the object, hidden by the near side, and the renderer skips it. That removes about half of all triangles at the price of one dot product each.

Put a camera at the origin $O$ and try it on yours. $n$ is a positive multiple of $({{ cross | join(', ') }})$, so $n \cdot (O - A)$ has the sign of $-({{ cross | join(', ') }}) \cdot ({{ A | join(', ') }}) = {{ facing }}$. For the vertex order ${{ order | join(', ') }}$, this camera sees the **{{ face }}** of your triangle{{ "" if face == "front" else ", and a renderer that culls would not draw it" }}.

**Shading.** A matte surface is as bright as $n \cdot \ell$, where $\ell$ is the unit vector towards the light: the cosine of the angle between the two, from the dot product. This is why $n$ is kept at length 1.

**Normals from depth.** A depth camera gives a 3D point for every pixel. Cross the step to the neighbour on the right with the step to the neighbour below, and you have the surface normal at that pixel. Done everywhere, it turns a depth map into a normal map.

## Next

A flat image has two axes, and the cross product needs three. Give every vector a third entry of 0 and it works all the same, and what it then tells you is on which side of a line a pixel lies.
