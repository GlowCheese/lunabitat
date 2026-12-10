## Where you ended up

You took {{ alpha | abs }} steps {{ "of" if alpha > 0 else "against" }} $u$ and {{ beta | abs }} steps {{ "of" if beta > 0 else "against" }} $v$, and stood at

$$
p = {{ expr }} = {{ combo | tex }}
$$

Two things about that walk are worth keeping.

- **The order does not matter.** Take the steps of $v$ first and you arrive at the same point, because the entries are plain numbers and numbers add in any order.
- **Each coefficient belongs to its vector.** Hand ${{ alpha }}$ to $v$ and ${{ beta }}$ to $u$ and you walk somewhere else: ${{ expr_swapped }} = {{ combo_swapped | tex }}$. The minus sign belongs to its vector in the same way, and it is the first thing to check when a combination comes out wrong.

## The question behind it

You were handed the coefficients, and they led to a point. Other coefficients lead to other points. All the points that $u$ and $v$ can reach between them, with any coefficients at all, are called the **span** of $u$ and $v$.

$p$ is in the span: you have just walked there. Whether some other point is in it is a harder kind of question, because nobody tells you the coefficients.

## Next

The same two arrows, and a point you did not walk to. Can $u$ and $v$ reach it, and with which coefficients?
