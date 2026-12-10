"""Variants of mix-two-colours (F-011).

Checkpoints 1 and 2 share two arrows u, v of the plane: checkpoint 1 asks for p = alpha u + beta v,
checkpoint 2 hands over w = a u + b v and asks for a and b. Checkpoint 3 has two lamp colours
lu, lv (RGB), a target with two channels given, and asks for the powers la, lb and the reading t
of the third channel. Each part is redrawn until nothing is degenerate and every wrong answer of
its checkpoint differs from the reference. The answers (combo, a, b, la, lb, t) are in the parameters
for the after pages only; the briefs never show them and ref.py solves from the givens.
"""

from fractions import Fraction

COUNT = 30
CHANNELS = ("red", "green", "blue")
POWERS = [Fraction(n, 2) for n in range(1, 7)]  # lamp powers 1/2, 1, ..., 3
# every ordered pair of different powers with at most one half: 24 pairs, dealt out by the variant's
# index so that no pair comes back often
PAIRS = [(x, y) for x in POWERS for y in POWERS if x != y and x + y != 1 and (x.denominator, y.denominator) != (2, 2)]
EXAMPLE = ([2, 1], [1, -3])  # the vectors of the worked examples in the briefs


def _arrows(rng) -> dict:
    while True:
        u = [int(x) for x in rng.integers(-4, 5, size=2)]
        v = [int(x) for x in rng.integers(-4, 5, size=2)]
        # every entry nonzero, so both equations hold both unknowns; not parallel
        if 0 in u or 0 in v or u[0] * v[1] - u[1] * v[0] == 0 or (u, v) == EXAMPLE:
            continue

        # checkpoint 1: one coefficient positive, one negative, of different sizes
        alpha, beta = (int(x) for x in rng.integers(2, 5, size=2))
        if alpha == beta:
            continue
        if rng.integers(2):
            alpha = -alpha
        else:
            beta = -beta
        p = [alpha * u[i] + beta * v[i] for i in range(2)]
        p_swapped = [beta * u[i] + alpha * v[i] for i in range(2)]
        p_unsigned = [abs(alpha) * u[i] + abs(beta) * v[i] for i in range(2)]
        if p_swapped == p or p_unsigned == p:
            continue

        # checkpoint 2: integer coefficients, nonzero, of different sizes, not those of checkpoint 1
        a, b = (int(x) for x in rng.integers(-4, 5, size=2))
        if a == 0 or b == 0 or abs(a) == abs(b) or {a, b} == {alpha, beta}:
            continue
        w = [a * u[i] + b * v[i] for i in range(2)]
        if w == p or max(map(abs, w + p)) > 20:
            continue
        divided = [Fraction(w[0], u[0]), Fraction(w[1], u[1])]  # wa_entrywise_division
        if divided == [a, b]:
            continue

        expr = f"{alpha}u {'+' if beta > 0 else '-'} {abs(beta)}v"
        expr_swapped = f"{beta}u {'+' if alpha > 0 else '-'} {abs(alpha)}v"
        return {"u": u, "v": v, "alpha": alpha, "beta": beta, "expr": expr, "combo": p,
                "expr_swapped": expr_swapped, "combo_swapped": p_swapped, "w": w, "a": a, "b": b}


def _lamps(rng, index: int) -> dict:
    la, lb = PAIRS[(7 * index) % len(PAIRS)]
    while True:
        lu = [int(x) for x in rng.integers(1, 7, size=3)]
        lv = [int(x) for x in rng.integers(1, 7, size=3)]
        minors = [lu[i] * lv[j] - lu[j] * lv[i] for i, j in ((0, 1), (0, 2), (1, 2))]
        # any two channels fix the powers; the lamps differ in every channel
        if 0 in minors or any(x == y for x, y in zip(lu, lv)):
            continue
        k = int(rng.integers(3))  # the channel that is not given
        i, j = (c for c in range(3) if c != k)
        full = [la * lu[c] + lb * lv[c] for c in range(3)]
        if full[i].denominator != 1 or full[j].denominator != 1 or max(full) > 30:
            continue
        # wa_blend: b = 1 - a, a from the first given channel
        blend = (full[i] - lv[i]) / Fraction(lu[i] - lv[i])
        if (blend, 1 - blend) == (la, lb):
            continue

        cells = [str(int(x)) for x in full]
        cells[k] = "t"
        off = [float(x) for x in full]
        off[k] += 1
        return {"lu": lu, "lv": lv, "k": k, "known": [i, j], "target": [int(full[i]), int(full[j])],
                "ch_t": CHANNELS[k], "ch_1": CHANNELS[i], "ch_2": CHANNELS[j],
                "w_tex": r"\begin{bmatrix} " + r" \\ ".join(cells) + r" \end{bmatrix}",
                "la": float(la), "lb": float(lb), "t": float(full[k]),
                "w_full": [float(x) for x in full], "w_off": off}


def make(rng, index) -> dict:
    return {**_arrows(rng), **_lamps(rng, index)}
