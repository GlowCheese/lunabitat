## One number decides it

The projection is a multiple of $d$, so all there is to find is the number $c$. The condition on the remainder gives it:

$$
(v - c\,d) \cdot d = 0 \quad\Longrightarrow\quad c = \frac{v \cdot d}{d \cdot d}, \qquad p = \frac{v \cdot d}{d \cdot d}\, d
$$

With your vectors, $v \cdot d = {{ vd }}$ and $d \cdot d = {{ dd }}$, so $c = {{ c_tex }}$ and $p$ is that many times $d$.

Three things about this formula are worth keeping.

- **The denominator is $d \cdot d = \lVert d \rVert^2$, not $\lVert d \rVert$.** One $\lVert d \rVert$ turns $v \cdot d$ into a length: $\frac{v \cdot d}{\lVert d \rVert}$ is the **scalar component** of $v$ along $d$, a single number that says how far along the line $p$ lies (negative when $v$ leans against $d$). The other $\lVert d \rVert$ turns $d$ into the unit vector $u = d / \lVert d \rVert$ that carries this length: $p = (v \cdot u)\, u$. With a unit direction the denominator disappears, which is why vision code keeps its normals and directions at length 1.
- **Only the line matters.** Replace $d$ by $2d$ or by $-d$ and $p$ stays where it is: the numerator and the denominator scale together.
- **The roles are not symmetric.** The projection of $d$ onto $v$ lies along $v$: another vector, on another line.

The scalar component is already a vision formula. A matte surface with unit normal $n$, lit from the unit direction $l$, has a brightness proportional to $n \cdot l$ (Lambert's law): how much of the light arrives along the normal.

## Next

$p$ is the part of $v$ that the line accounts for. The next checkpoint asks for the part it does not account for, and then for a distance.
