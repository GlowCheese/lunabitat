## Two questions about one pair

Your working held $q \cdot q = {{ show.q_norm2 }}$, $c_1 \cdot c_1 = {{ show.norm2[0] }}$ and $q \cdot c_1 = {{ show.dot[0] }}$, and everything came out of those three numbers:

$$
\lVert q - c_1 \rVert = {{ show.dist[0] }} \qquad \frac{q \cdot c_1}{\lVert q \rVert \, \lVert c_1 \rVert} = \frac{ {{ show.dot[0] }} }{ {{ show.q_norm }} \cdot {{ show.norm[0] }} } = {{ show.cos1 }}
$$

**The distance asks how far apart the two tips are.** Everything about the pair goes into it: the two directions and both lengths.

**The cosine asks about direction only.** Read the formula as

$$
\frac{q}{\lVert q \rVert} \cdot \frac{c_1}{\lVert c_1 \rVert}
$$

Each vector is first scaled to length 1, and the dot product is taken of what remains. That division is the whole point. The bare dot product $q \cdot c_1 = {{ show.dot[0] }}$ has nothing to be read against: a dot product is large when two vectors point the same way, and just as large when they half agree and one of them is long.

Try it on a candidate that points exactly where $c_1$ points and is twice as long, $2c_1 = ({{ show.double | join(", ") }})$:

- the dot product with $q$ doubles, from ${{ show.dot[0] }}$ to ${{ show.double_dot }}$;
- the distance to $q$ goes from ${{ show.dist[0] }}$ to ${{ show.double_dist }}$;
- the cosine similarity is still ${{ show.cos1 }}$.

## Next

A matcher never looks at one candidate. It is handed several and has to say which is nearest, and it has to choose a ruler to say it with. The next checkpoint gives you three candidates for the same $q$ and both rulers. One of the three comes without its entries: all you get is two numbers about it, and they turn out to be enough.
