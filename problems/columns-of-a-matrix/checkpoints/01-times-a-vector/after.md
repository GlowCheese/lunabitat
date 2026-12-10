## What the columns are

$$
A e_{{ k }} = {{ ek[0] }}\,a_1 + {{ ek[1] }}\,a_2 = {{ (a1 if k == 1 else a2) | tex }}
$$

That is column {{ k }} of $A$, as it stands. The coefficients 1 and 0 keep one column and drop the other. With $e_{{ other }}$, which takes one step {% if other == 1 %}to the right{% else %}up{% endif %}, the other column is left: ${{ other_column | tex }}$.

The vectors $e_1 = (1, 0)$ and $e_2 = (0, 1)$, one step along each axis, are the **standard basis vectors** of the plane. So the columns of a matrix are more than a way of writing it down:

- column 1 is where $A$ sends $e_1$;
- column 2 is where $A$ sends $e_2$.

"Sends" is the right word. Multiplying by $A$ is a **map**: a vector goes in, another vector comes out.

## What happens to every other vector

Your $x$ is itself a combination of the two basis vectors, with its own entries as the coefficients:

$$
x = {{ x_on_basis }}
$$

Now look at what you computed:

$$
A x = {{ x_on_columns }} = {{ Ax | tex }}
$$

The coefficients are the same, and only the arrows have changed: $e_1$ was replaced by the place it is sent to, $a_1$, and $e_2$ by $a_2$. A matrix does nothing else. It moves the two basis vectors, and every other vector follows them, built on the moved arrows with the recipe it had on the old ones.

On squared paper, $e_1$ and $e_2$ draw a grid of unit squares. $a_1$ and $a_2$ draw a grid of parallelograms, and $Ax$ is in that grid where $x$ was in the first one: {{ x[0] | abs }} {{ "steps" if x[0] > 0 else "steps back" }} along $a_1$, then {{ x[1] | abs }} {{ "steps" if x[1] > 0 else "steps back" }} along $a_2$.

## The slip to watch for

The entries of $x$ go on the **columns** of $A$. Put them on its rows, written here as rows,

$$
{{ x_on_rows }} = ({{ rows_combined | join(", ") }})
$$

and you arrive somewhere else. The rows of a matrix have a meaning of their own, but it is another one, and checkpoint 3 gets to it.

## Next

The other way round. No matrix is given, only a map of the plane and the places where it sends two points.
