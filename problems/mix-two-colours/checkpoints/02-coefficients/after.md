## One way, and only one

$a = {{ a }}$ and $b = {{ b }}$: {{ a | abs }} {{ "step" if a | abs == 1 else "steps" }} {{ "of" if a > 0 else "against" }} $u$, {{ b | abs }} {{ "step" if b | abs == 1 else "steps" }} {{ "of" if b > 0 else "against" }} $v$, and you stand on $w$. No other pair gets there: the elimination never left you a choice.

Both halves of that sentence hold for every point of the plane, and for one reason: $u$ and $v$ lie along different lines.

- **Every point can be reached.** Whatever $w$ had been, the two equations would have had a solution. The span of $u$ and $v$ is the whole plane.
- **Each point is reached in exactly one way.** Its two coefficients are as good an address for it as its $x$ and $y$.

Had $v$ been a multiple of $u$, both would fail. Every combination would stay on the one line through the origin that both arrows lie along: a point off that line cannot be reached at all, and a point on it can be reached in endlessly many ways.

## Vectors do not divide

It is tempting to get the coefficients by dividing $w$ by $u$, entry by entry. Here that gives $\frac{ {{- w[0] -}} }{ {{- u[0] -}} }$ from the $x$ entries and $\frac{ {{- w[1] -}} }{ {{- u[1] -}} }$ from the $y$ entries: two different numbers, and neither of them has heard of $v$. Each division asks how many times $u$ fits into $w$ along one axis only. The two answers agree only when $w$ is a multiple of $u$, and then $v$ is not needed.

Nothing divides one vector by another. What takes the place of division is what you did: all the entries at once, as equations that share their unknowns.

## Next

In the plane, two arrows were enough to reach everything. The next vectors have three entries.
