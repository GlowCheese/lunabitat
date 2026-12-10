## The shape says what goes in and what comes out

$$
P = {{ P | tex }}
$$

**Three columns**, one per coordinate that goes in: each is where one basis vector of space is drawn. **Two rows**, one per coordinate that comes out: the first row is what the $x$ on the paper listens to, the second is what the $y$ listens to. It is the same for every matrix: one with $m$ rows and $n$ columns takes vectors with $n$ entries to vectors with $m$ entries.

Write the three landing points as rows and you get

$$
{{ P_rows | tex }}
$$

a matrix with three rows and two columns. It takes two numbers in and gives three out: a map from the paper into space, which is the wrong way round. In checkpoint 2 the same slip produced a matrix that looked as good as the right one. Here the shape gives it away, and it is worth asking of every matrix you meet: how many numbers go in, and how many come out?

Your corner is ${{ corner_on_basis }}$, so it is drawn at

$$
{{ corner_on_columns }} = {{ drawn | tex }}
$$

The other corners of the box follow in the same way, and you can draw the whole box from the three columns.

## What a drawing loses

Three numbers went in and two came out. Two of your three arrows already reach every point of the paper between them, as the two arrows of *Mixing Two Colours* did, so the third arrow is a combination of those two and adds no place that was out of reach. Many points of space are therefore drawn on the same point of the paper, and nothing in the drawing tells them apart. A drawing cannot be undone. A photograph has the same loss: from one picture alone you cannot tell how far away a thing is.

<!-- page -->

## Where vision reads matrices this way

**Cameras.** Your drawing is a *parallel projection*. A camera that looks at a small object from far away, through a long lens, draws it almost exactly like this, and vision then models the whole camera as a matrix with two rows and three columns (the *affine camera*), plus a shift of the picture. The columns are where one step along each axis of the scene appears in the image. A camera that is close makes far things smaller, and that takes a division by the depth, which no matrix times a vector does on its own. *Pinhole Camera Projection* shows how it is done.

**Colour.** Every photo from a phone or a camera has passed through a matrix like the one of checkpoint 3, once per pixel. Its columns are what the sensor's three raw colours turn into, and its rows are what each channel of the screen listens to.

**Grey.** *RGB to Grayscale* turns a colour into one number with the weights $0.299$, $0.587$ and $0.114$. That is a matrix with a single row:

$$
\begin{bmatrix} 0.299 & 0.587 & 0.114 \end{bmatrix}
$$

Three numbers go in and one comes out. Its row is what the grey value listens to, green most of all because the eye does. Its three columns, of one entry each, are how bright pure red, pure green and pure blue come out. The weights sum to 1, so a pixel that is already grey keeps its value, as in checkpoint 3.

**Layers of a network.** A fully connected layer multiplies its input by a matrix of learnt weights. Each output is one row of weights dotted with the input: a pattern the input is compared with, by the dot product you used for descriptors.

Whatever the matrix, the two questions stay the same. Its columns are where the basis vectors go, and its rows are what each output listens to.
