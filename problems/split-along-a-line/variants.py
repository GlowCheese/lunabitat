"""Variants of split-along-a-line (F-011).

What varies: the numbers; 2D or 3D (odd indices are 3D); and how checkpoint 2 asks for the point's
distance. "forward": the line through A and B and the point Q are given. "reverse" (every third
variant): the foot F of the perpendicular is given and one coordinate of Q is lost, shown as `t`;
it follows from (Q - F) . (B - A) = 0. Checkpoint 3 mirrors the point X across the same line: Q in
forward mode, a fresh point R in reverse mode, whose foot is not given, so every attempt projects
onto a line that misses the origin.

Each part is redrawn until nothing is degenerate and every wrong answer of the three checkpoints
differs from the reference by a clear margin; the rules are written out below, each naming the wrong
answer it is there for. This file reads no other file of the problem: the variants stay the same
when a reference or a wrong answer is edited or added (verify then says whether a rule is missing).
"""

import math
from fractions import Fraction

COUNT = 30
LIMIT = 9  # no coordinate of a point is larger than this in absolute value
MARGIN = 0.05  # a wrong value must miss by this much, far over the form's tolerance


def _dot(a, b) -> int:
    return sum(x * y for x, y in zip(a, b))


def _parallel(a, b) -> bool:
    return _dot(a, a) * _dot(b, b) == _dot(a, b) ** 2


def _ints(rng, low: int, high: int, n: int) -> list[int]:
    return [int(x) for x in rng.integers(low, high + 1, size=n)]


def _direction(rng, dim: int) -> list[int]:
    """A small integer direction off the axes, so it is never a unit vector."""
    while True:
        d = _ints(rng, -3, 3, dim) if dim == 2 else _ints(rng, -2, 2, dim)
        if sum(x != 0 for x in d) >= 2:
            return d


def _tex(x: Fraction) -> str:
    """A reduced fraction for the pages that look back."""
    if x.denominator == 1:
        return str(x.numerator)
    return ("-" if x < 0 else "") + rf"\frac{{{abs(x.numerator)}}}{{{x.denominator}}}"


def _vector(rng, dim: int) -> dict:
    """v and d of checkpoints 1 to 3: p = (v.d / d.d) d, r = v - p, m = 2p - v."""
    while True:
        v = _ints(rng, -6, 6, dim) if dim == 2 else _ints(rng, -4, 4, dim)
        d = _direction(rng, dim)
        vd, dd, vv = _dot(v, d), _dot(d, d), _dot(v, v)
        # v orthogonal to d or along d: one of the two parts would be zero; v.d = d.d: p would be d itself
        if vd in (0, dd) or _parallel(v, d):
            continue
        p = [vd / dd * x for x in d]
        # wa_divide_by_norm (checkpoints 1, 2, 3): its projection is ||d|| p instead of p
        if (math.sqrt(dd) - 1) * max(abs(x) for x in p) < MARGIN:
            continue
        # wa_swapped_roles (checkpoint 1): the projection of d onto v
        if max(abs(vd / vv * x - y) for x, y in zip(v, p)) < MARGIN:
            continue
        # wa_scalar_component (checkpoint 1) is a number where a vector is asked, and
        # wa_flips_the_part_along (checkpoint 3) is -m, never m since v is not zero: no rule needed
        return {"v": v, "d": d, "vd": vd, "dd": dd, "c_tex": _tex(Fraction(vd, dd))}


def _off_line(rng, dim: int, A: list[int], e: list[int]) -> list[int] | None:
    """A point with small integer steps from A whose foot on the line A + s e is neither A nor B,
    and which is not on the line; None when the draw is not one."""
    step = _ints(rng, -5, 5, dim) if dim == 2 else _ints(rng, -4, 4, dim)
    if _dot(step, e) in (0, _dot(e, e)) or _parallel(step, e):
        return None
    return [a + s for a, s in zip(A, step)]


def _points(rng, dim: int, reverse: bool, d: list[int]) -> dict:
    """The line through A and B, the point Q of checkpoint 2 and the point X mirrored in checkpoint 3."""
    while True:
        A = _ints(rng, -4, 4, dim)
        e = _direction(rng, dim)
        B = [a + x for a, x in zip(A, e)]
        ee = _dot(e, e)
        # a line of its own, and one that misses the origin: wa_line_through_origin (checkpoint 3)
        # mirrors across the parallel line through the origin, off by twice the part of A away from e
        if _parallel(e, d) or _parallel(A, e):
            continue
        extra = {}
        if reverse:
            k = int(rng.choice([-2, -1, 2, 3]))
            F = [a + k * x for a, x in zip(A, e)]  # the foot: on the line, neither A nor B
            if dim == 2:
                scale = int(rng.choice([-2, -1, 1, 2]))
                n = [-scale * e[1], scale * e[0]]
            else:
                n = _ints(rng, -3, 3, dim)
            if _dot(n, e) != 0 or not any(n):
                continue
            Q = [f + x for f, x in zip(F, n)]
            hidden = int(rng.choice([i for i in range(dim) if e[i] != 0]))  # (Q - F) . e = 0 fixes this coordinate
            shown = [str(x) for x in Q]
            shown[hidden] = "t"
            extra = {"F": F, "Q_t": shown, "t": Q[hidden], "n": n, "nn": _dot(n, n)}
            # checkpoint 3 mirrors a point whose foot is not given, and not the given foot again
            X = _off_line(rng, dim, A, e)
            if X is None or X == Q or _dot([x - a for x, a in zip(X, A)], e) == k * ee:
                continue
        else:
            Q = X = _off_line(rng, dim, A, e)
            if Q is None:
                continue
        w = [q - a for q, a in zip(Q, A)]
        we, ww = _dot(w, e), _dot(w, w)
        # wa_distance_to_a_point (checkpoint 2) gives ||w||: right only when the foot is A; and Q on
        # the line would make the distance zero. (_off_line rules both out for a forward Q.)
        if we == 0 or we == ee or _parallel(w, e):
            continue
        dist2 = Fraction(ww * ee - we * we, ee)
        # wa_length_along (checkpoint 2): the length from A to the foot instead of from the foot to Q
        if abs(abs(we) / math.sqrt(ee) - math.sqrt(dist2)) < MARGIN:
            continue
        # wa_stops_at_the_foot (checkpoint 3) is right only for a point on the line: _off_line
        if not any(Q) or not any(X) or max(abs(c) for pt in (A, B, Q, X, extra.get("F", A)) for c in pt) > LIMIT:
            continue
        u = [x - a for x, a in zip(X, A)]
        return {
            "A": A, "B": B, "Q": Q, "X": X, "X_name": "R" if reverse else "Q", **extra,
            # for the pages that look back: the line's direction, Q seen from A, their products,
            # and the foot of X as A + k e
            "e": e, "w": w, "we": we, "ee": ee, "ww": ww,
            "along2_tex": _tex(Fraction(we * we, ee)), "dist2_tex": _tex(dist2), "k_tex": _tex(Fraction(_dot(u, e), ee)),
        }


def make(rng, index) -> dict:
    dim = 3 if index % 2 else 2
    reverse = index % 3 == 0
    vector = _vector(rng, dim)
    return {"dim": dim, "mode": "reverse" if reverse else "forward", **vector, **_points(rng, dim, reverse, vector["d"])}
