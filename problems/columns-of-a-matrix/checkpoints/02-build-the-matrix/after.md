## Side by side, not one under the other

$$
B = {{ B | tex }}
$$

The point $(1, 1)$ is $e_1 + e_2$, so it lands on the sum of their landing points, and $e_2$ lands on $({{ corner_far | join(", ") }}) - ({{ b1 | join(", ") }}) = ({{ b2 | join(", ") }})$. The landing point of $e_1$ is the first column and the landing point of $e_2$ is the second. Checkpoint 1 leaves no other choice: $B e_1$ is the first column of $B$, whatever $B$ is, and computing $B e_1$ is the test to run on any matrix you build.

Write the two landing points one under the other, each as a row, and copy them into a matrix as they stand, and you get

$$
{{ B_rows | tex }}
$$

The four numbers are the same, and the map is another one: this matrix sends $e_1$ to its own first column, $({{ b1[0] }}, {{ b2[0] }})$, not to $({{ b1 | join(", ") }})$. It is the classic slip with matrices, and the test with $e_1$ catches it every time. The other shortcut, taking the landing point of $(1, 1)$ as the second column, fails the test with $e_2$: that matrix sends $e_2$ to $({{ corner_far | join(", ") }})$, which is where $e_1 + e_2$ goes.

## What the map does to the sheet

The unit square has the corners $(0, 0)$, $(1, 0)$, $(1, 1)$ and $(0, 1)$. They land on $(0, 0)$, $({{ b1 | join(", ") }})$, $({{ corner_far | join(", ") }})$ and $({{ b2 | join(", ") }})$: a parallelogram, whose two edges from the origin are the columns of $B$. Every other square of the grid becomes a copy of that parallelogram.

Your point is $Q = {{ Q_on_basis }}$, and it lands on

$$
B\,Q = {{ Q_on_columns }} = {{ landing | tex }}
$$

It is worth drawing this once: the parallelogram, then the walk to the landing point along its two edges.

## Every linear map has a matrix

Nothing about your map was special. Take any linear map of the plane, find where it sends $e_1$ and $e_2$, and set the two landing points side by side: that is its matrix. A turn by a given angle, a mirror, a slant: each one is a matrix with two rows and two columns that can be found this way, with no formula to remember. The problems after this one do exactly that.

## Next

So far you have read columns. A matrix has rows too, and they answer another question. The next matrix sits inside a camera, and it has three rows and three columns.
