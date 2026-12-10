## A column: where one input goes

Pure {{ colour }} is the basis vector $e_{{ j + 1 }}$, so its corrected colour is column {{ j + 1 }} of $M$, with nothing to compute:

$$
M e_{{ j + 1 }} = {{ column | tex }}
$$

A column says where one input goes: how raw {{ colour }} is spread over the three corrected channels.

Its {{ negatives | join(" and ") }} {{ "entries are" if negatives | length > 1 else "entry is" }} negative, less than no light, which no screen can show; the camera clips such values to 0 afterwards. A real sensor hardly ever reports a pure raw colour, though. Because the three bands overlap, light that excites the {{ colour }} pixels leaves something on the others too, and the negative entries of $M$ are there to take that overlap back out.

## A row: what one output listens to

Take the {{ channel }} entry of $x_1\,m_1 + x_2\,m_2 + x_3\,m_3$. It collects the {{ channel }} entry of each column:

$$
\text{corrected {{ channel }}} = {{ entry_i }}
$$

Those three numbers stand side by side in $M$. They are row {{ i + 1 }}, and they are your weights: $({{ row | join(", ") }})$. A row says what one output listens to: how much the corrected {{ channel }} takes from each raw channel.

Your column and your row cross in one entry of $M$, the ${{ shared }}$ in row {{ i + 1 }} and column {{ j + 1 }}. It is how much of raw {{ colour }} goes into the corrected {{ channel }}{% if shared == 0 %} (none at all, in your camera){% endif %}, and that is the only thing the two answers share. Mix the two readings up and pure {{ colour }} comes out as row {{ j + 1 }}, $({{ row_of_colour | join(", ") }})$, which is not what the camera produces.

## A row times a vector is a dot product

For your raw pixel, the corrected {{ channel }} is

$$
({{ row | join(", ") }}) \cdot ({{ raw | join(", ") }}) = {{ row_dot_raw }} = {{ value }}
$$

This is the dot product of *Nearest by Distance, Nearest by Angle*, taken between a row of the matrix and the vector. So there are two ways to compute a matrix times a vector, and they always agree:

- **by columns**: one linear combination of whole vectors, $x_1\,m_1 + x_2\,m_2 + x_3\,m_3$;
- **by rows**: one dot product per entry of the result.

For your pixel both give

$$
M \begin{bmatrix} {{ raw | join(" \\\\ ") }} \end{bmatrix} = {{ raw_on_columns }} = {{ M_raw | tex }}
$$

They are the same nine products, added up in another order. Columns are the better way to see what a matrix does, and rows are how it is usually computed.

## Why grey stays grey

Add up any row of your $M$: you get 1. Now feed in a grey pixel $(g, g, g)$. Each corrected value is $g$ times the sum of its row's weights, which is $g$: the grey comes out as it went in.

The matrices of real cameras are built the same way. Once the white balance has made a neutral surface read the same in all three raw channels, the rows of the colour-correction matrix sum to 1, so that the correction can shift colours and never tints a grey. It is the row reading that shows this at a glance.

## Next

$M$ has three rows and three columns: three numbers go in, three come out. Neither of the two readings needs those two counts to be equal.
