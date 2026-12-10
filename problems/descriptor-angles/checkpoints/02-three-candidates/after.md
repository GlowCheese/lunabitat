## Two rulers, two winners

The hidden candidate was $c_3 = ({{ c3 | join(", ") }})$. {% if given == "distance" %}Multiply it with $q$ entry by entry and you get the ${{ show.dot[2] }}$ you found without seeing it.{% else %}Subtract it from $q$ entry by entry and the length of what is left is the ${{ show.dist[2] }}$ you found without seeing it.{% endif %} With that, the three candidates measure:

- $c_1$: distance ${{ show.dist[0] }}$, cosine ${{ show.cos[0] }}$, dot product ${{ show.dot[0] }}$
- $c_2$: distance ${{ show.dist[1] }}$, cosine ${{ show.cos[1] }}$, dot product ${{ show.dot[1] }}$
- $c_3$: distance ${{ show.dist[2] }}$, cosine ${{ show.cos[2] }}$, dot product ${{ show.dot[2] }}$

By distance the nearest is $c_{{ show.by_distance }}$. By cosine it is $c_{{ show.by_cosine }}$. Neither ruler is wrong. They measure different things, and the product you expanded for $c_3$ says exactly how the two are tied:

$$
\lVert q - c \rVert^2 = \lVert q \rVert^2 + \lVert c \rVert^2 - 2\, q \cdot c = \lVert q \rVert^2 + \lVert c \rVert^2 - 2\, \lVert q \rVert \, \lVert c \rVert \cos\theta
$$

This is the law of cosines, for the triangle with sides $q$, $c$ and $q - c$. The distance mixes the angle with both lengths, so a candidate can be near because it points the right way, or because its length happens to suit. The cosine is the angle and nothing else: it is ${{ show.cos1 }}$ for $c_1$, an angle of ${{ show.angle }}^\circ$, however long $c_1$ is.

The bare dot product is a third ruler, and the worst of the three for this job: $q \cdot c = \lVert q \rVert \, \lVert c \rVert \cos\theta$ grows with the length of $c$, so a long candidate at a middling angle outscores a short one that points almost exactly along $q$. Here it would pick $c_{{ show.by_dot }}$, not $c_{{ show.by_cosine }}$.

## Take the length away

Scale every vector to length 1, $\hat{a} = a / \lVert a \rVert$. Both lengths in the identity are now 1, and it shrinks to

$$
\lVert \hat{q} - \hat{c} \rVert^2 = 2 - 2 \cos\theta
$$

The distance has become a function of the cosine alone, and a decreasing one: the largest cosine is the smallest distance. For your three candidates the distances after scaling are ${{ show.unit_dist[0] }}$, ${{ show.unit_dist[1] }}$ and ${{ show.unit_dist[2] }}$, and $c_{{ show.by_cosine }}$ is the nearest by both. Between unit vectors there is only one ruler.

<!-- page -->

## Where vision uses this

**SIFT.** A SIFT descriptor is a histogram of gradients around a keypoint, 128 numbers. Raise the contrast of the photo and every gradient in the patch, so every entry of the histogram, is multiplied by the same factor: the descriptor gets longer and keeps its direction. SIFT therefore scales each descriptor to length 1 before it is stored, and matchers then compare descriptors by Euclidean distance. By the identity above, that is matching by angle.

**Embeddings.** A face network or CLIP turns a picture into a vector of a few hundred numbers, trained so that the direction says who or what is in it. FaceNet puts its embeddings on the unit sphere and compares them by distance; ArcFace and CLIP compare by cosine. On unit vectors these are one and the same ranking.

**Search.** A nearest-neighbour index built for Euclidean distance serves cosine search as it is, once the vectors are scaled to length 1. And when such an index reports a distance $d$ between two unit vectors, their cosine is $1 - d^2 / 2$: the step you took for $c_3${% if given == "dot" %}, the other way round{% endif %}.

**Template matching.** The normalised cross-correlation of `ncc-matching` is this cosine again. Subtract its mean from the window and from the template, read each as one long vector, and the score is the cosine of the angle between the two. Scaling a vector does not change its direction, which is why a change of contrast does not change the score; subtracting the mean does the same for a change of brightness.
