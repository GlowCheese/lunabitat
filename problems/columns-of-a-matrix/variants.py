"""Variants of columns-of-a-matrix (F-011).

Four independent parts, one per checkpoint:

1. a 2x2 matrix `A`, a vector `x` and a basis vector e_k (`k` is 1 or 2): the learner computes
   A x and A e_k;
2. the landing points `b1` of e_1 and `corner_far` of e_1 + e_2 under a linear map, and a point
   `Q`: the learner finds b2 = corner_far - b1, writes the matrix B and the landing point of Q;
3. a 3x3 colour-correction matrix `M` (integers, every row sums to 1, 0 to -2 off the diagonal),
   a pure raw colour (`colour`, index `j`), an output channel (`channel`, index `i`) and a raw
   pixel `raw`: the learner gives column j, row i and row i . raw;
4. where a drawing puts the three basis vectors of space (`p1`, `p2`, `p3`) and a corner `corner`:
   the learner writes the 2x3 matrix P and the drawn corner.

`k` and the pair (colour, channel) come from the variant's index, so each value gets its share of
the 30 variants: within each run of six indices every ordered pair of different colours appears
once, and `k` alternates, starting the other way round in the next run.

Each part is redrawn until nothing is degenerate and every wrong answer of its checkpoint differs
from the reference in the field it gets wrong; the rule that rejects each one is written next to
its name below. All the numbers are integers, so a wrong field misses by at least 1, far outside
the form's tolerance. This file reads neither ref.py nor wrong/: the variants do not move when a
wrong answer is added later. The keys under "for the after pages" hold answers: the briefs never
show them, and ref.py computes from the givens.
"""

import numpy as np

COUNT = 30
COLOURS = ("red", "green", "blue")
EXAMPLE = [[2, 1], [-1, 3]]  # the matrix of the worked example in checkpoint 1

PAIRS = [(j, i) for j in range(3) for i in range(3) if j != i]  # (pure colour, corrected channel)


def _matrix2(rng) -> list[list[int]]:
    """A 2x2 matrix of four different nonzero integers whose columns are not parallel."""
    while True:
        m = rng.integers(-5, 6, size=(2, 2))
        if 0 in m or len(set(m.ravel().tolist())) < 4 or m[0, 0] * m[1, 1] == m[0, 1] * m[1, 0]:
            continue
        return m.tolist()


def _coefficients(rng, low, high) -> list[int]:
    """Two integers of different sizes, each at least 2 in size: never a basis vector."""
    while True:
        c = rng.integers(low, high + 1, size=2)
        if min(abs(c)) < 2 or abs(c[0]) == abs(c[1]):
            continue
        return c.tolist()


def _column(v) -> str:
    return r"\begin{bmatrix} " + r" \\ ".join(str(int(t)) for t in v) + r" \end{bmatrix}"


def _combination(coefficients, terms) -> str:
    """LaTeX of c1 t1 + c2 t2 + ..., as in `3\\,a_1 - 2\\,a_2`; a coefficient 1 is left out."""
    out = ""
    for c, t in zip(coefficients, terms):
        if out:
            out += " - " if c < 0 else " + "
        elif c < 0:
            out += "-"
        out += (str(abs(c)) + r"\," if abs(c) != 1 else "") + t
    return out


def _times(rng, k) -> dict:
    while True:
        A = _matrix2(rng)
        x = _coefficients(rng, -4, 4)
        if A == EXAMPLE or min(x) > 0:  # one coefficient is negative
            continue
        Ax = (np.array(A) @ np.array(x)).tolist()
        if max(map(abs, Ax)) > 25 or Ax[0] == Ax[1]:
            continue
        rows_combined = (np.array(A).T @ np.array(x)).tolist()
        if rows_combined == Ax:  # wa_rows_combined: x^T A
            continue
        ek = [1, 0] if k == 1 else [0, 1]
        if A[k - 1] == [A[0][k - 1], A[1][k - 1]]:  # wa_row_for_basis_vector: row k for column k
            continue
        return {"A": A, "x": x, "k": k, "ek": ek,
                # for the after pages
                "a1": [A[0][0], A[1][0]], "a2": [A[0][1], A[1][1]], "Ax": Ax,
                "x_on_basis": _combination(x, ["e_1", "e_2"]), "x_on_columns": _combination(x, ["a_1", "a_2"]),
                "x_on_rows": _combination(x, ["(" + ", ".join(map(str, r)) + ")" for r in A]),
                "rows_combined": rows_combined, "other": 3 - k, "other_column": [A[0][2 - k], A[1][2 - k]]}


def _build(rng, taken) -> dict:
    while True:
        B = _matrix2(rng)
        if B in taken or np.array(B).T.tolist() in taken:
            continue
        Q = _coefficients(rng, -3, 5)
        landing = (np.array(B) @ np.array(Q)).tolist()
        if max(map(abs, landing)) > 25 or landing == Q or landing[0] == landing[1]:
            continue
        b1, b2 = [B[0][0], B[1][0]], [B[0][1], B[1][1]]
        if Q in (b1, b2):  # the point is not one of the two landing points
            continue
        if [b1, b2] == B:  # wa_images_as_rows: the transposed matrix
            continue
        corner = [b1[0] + b2[0], b1[1] + b2[1]]
        if 0 in corner or max(map(abs, corner)) > 9:  # the given corner stays small and away from the axes
            continue
        # wa_corner_as_column needs no rule: b1 has no zero entry, so the corner is never b2
        if (np.array(B).T @ np.array(Q)).tolist() == landing:  # wa_point_on_rows: Q^T B
            continue
        return {"b1": b1, "b2": b2, "Q": Q,
                # for the after pages
                "B": B, "B_rows": [b1, b2], "landing": landing, "corner_far": corner,
                "Q_on_basis": _combination(Q, ["e_1", "e_2"]),
                "Q_on_columns": _combination(Q, [_column(b1), _column(b2)])}


def _colour(rng, j, i) -> dict:
    while True:
        M = np.zeros((3, 3), int)
        for a in range(3):
            for b in range(3):
                if a != b:
                    M[a, b] = -int(rng.integers(0, 3))  # 0, -1 or -2 off the diagonal
        if any(M[a, b] == M[b, a] for a, b in ((0, 1), (0, 2), (1, 2))):
            continue
        if ((M == 0).sum(axis=0) > 2).any() or ((M == 0).sum(axis=1) > 2).any():
            continue  # (the diagonal is still 0 here) at most one zero in a row or a column
        for a in range(3):
            M[a, a] = 1 - M[a].sum()  # every row sums to 1: grey stays grey
        raw = rng.choice(np.arange(1, 10), size=3, replace=False)
        out = M @ raw
        if out.min() < 1 or out.max() > 40 or len(set(out.tolist())) < 3:
            continue
        if M[j].tolist() == M[:, j].tolist():  # wa_row_for_pure_colour: row j for column j
            continue
        if M[:, i].tolist() == M[i].tolist():  # wa_column_for_weights: column i for row i
            continue
        if int(M[:, i] @ raw) == int(out[i]):  # wa_column_dot_pixel: the pixel dotted with column i
            continue
        pure = [0, 0, 0]
        pure[j] = 1
        products = [f"({w})({v})" if w < 0 else f"{w} \\cdot {v}" for w, v in zip(M[i].tolist(), raw.tolist())]
        entry = [f"({w})\\,x_{n + 1}" if w < 0 else f"{w}\\,x_{n + 1}" for n, w in enumerate(M[i].tolist())]
        return {"M": M.tolist(), "j": j, "i": i, "colour": COLOURS[j], "channel": COLOURS[i], "pure": pure,
                "raw": raw.tolist(),
                # for the after pages
                "column": M[:, j].tolist(), "row": M[i].tolist(), "row_of_colour": M[j].tolist(),
                "shared": int(M[i, j]), "value": int(out[i]), "M_raw": out.tolist(),
                "raw_on_columns": _combination(raw.tolist(), ["m_1", "m_2", "m_3"]),
                "row_dot_raw": " + ".join(products), "entry_i": " + ".join(entry),
                "negatives": [COLOURS[c] for c in range(3) if M[c, j] < 0]}


def _drawing(rng) -> dict:
    while True:
        P = rng.integers(-4, 5, size=(2, 3))
        cross = [P[0, a] * P[1, b] - P[1, a] * P[0, b] for a, b in ((0, 1), (0, 2), (1, 2))]
        if 0 in cross:  # no two axes are drawn along the same line
            continue
        if len(set(map(tuple, np.abs(P.T).tolist()))) < 3:  # three arrows that look different
            continue
        corner = rng.integers(1, 5, size=3)
        if len(set(corner.tolist())) < 2:
            continue
        drawn = P @ corner
        if np.abs(drawn).max() > 20 or drawn[0] == drawn[1]:
            continue
        # wa_images_as_rows: three rows of two, never the shape of P (two rows of three)
        if (P[:, :2] @ corner[:2]).tolist() == drawn.tolist():  # wa_dropped_third_axis
            continue
        p1, p2, p3 = (P[:, c].tolist() for c in range(3))
        return {"p1": p1, "p2": p2, "p3": p3, "corner": corner.tolist(),
                # for the after pages
                "P": P.tolist(), "P_rows": [p1, p2, p3], "drawn": drawn.tolist(),
                "corner_on_basis": _combination(corner.tolist(), ["e_1", "e_2", "e_3"]),
                "corner_on_columns": _combination(corner.tolist(), [_column(p1), _column(p2), _column(p3)])}


def make(rng, index) -> dict:
    run, place = divmod(index, len(PAIRS))
    k = (place + run) % 2 + 1
    j, i = PAIRS[place]
    first = _times(rng, k)
    return {**first, **_build(rng, [first["A"], EXAMPLE]), **_colour(rng, j, i), **_drawing(rng)}
