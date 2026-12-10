"""Variants of cross-product-lines (F-011).

Checkpoint 1: a 3D triangle A, B, C and a vertex order; the unit normal for that order and the area.
The order is one of the three that go round the other way than A, B, C, so that a learner who
ignores it is always wrong. Half of the variants have a cross product of integer length
(fractions), the others a small surd. Checkpoint 2: three pixels with y down; d = [(B - A) x (C - A)]_z and
the signed area as the screen shows it (plus when C is on the left of A -> B on screen), which is
always -d/2: the convention is the same in every variant, so that the unthinking d/2 never passes.
Checkpoint 3: homogeneous coordinates, in one of two modes. "join_first": the line through the
pixels P and Q, then the pixel where it meets a given line m. "meet_first": the pixel where the
given lines m and k meet, then the line through it and a pixel R. Both end with m x n for a line n
parallel to m.

Every part is redrawn until nothing is degenerate (no collinear points, no zero area, no parallel
lines but m and n), the numbers stay small, and each classic mistake changes the answer by a clear
margin. The rules are written out next to each draw, with the wrong answer they are there for;
this file reads nothing of the checkpoints, so adding a wrong answer never changes a variant.
The vertex order, the kind of length and the mode of checkpoint 3 follow the variant's index, so
each takes its share of the 30 variants. The values named *_tex, cross, d and the like are for the
after pages; ref.py works from the givens.
"""

import math
from fractions import Fraction

import numpy as np

COUNT = 30
ORDERS = ["ACB", "CBA", "BAC"]  # the three that go round the other way than A, B, C
EXAMPLE_TRIANGLE = [[1, 0, 1], [2, 2, 1], [1, 2, 2]]  # the worked example of checkpoint 1
EXAMPLE_PIXELS = [[1, 2], [3, 3]]  # the worked example of checkpoint 3
MARGIN = 1e-2  # a wrong answer must miss by 100 times the form's tolerance


# ------------------------------------------------------------------ helpers

def _cross(a, b) -> list[int]:
    return [int(a[1] * b[2] - a[2] * b[1]), int(a[2] * b[0] - a[0] * b[2]), int(a[0] * b[1] - a[1] * b[0])]


def _sqrt_parts(k: int) -> tuple[int, int]:
    """k = s*s*r with r square-free, so sqrt(k) = s sqrt(r)."""
    s, r = 1, k
    f = 2
    while f * f <= r:
        while r % (f * f) == 0:
            r //= f * f
            s *= f
        f += 1
    return s, r


def _frac_tex(x: Fraction) -> str:
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return ("-" if x < 0 else "") + rf"\tfrac{{{abs(x.numerator)}}}{{{x.denominator}}}"


def _surd_tex(coef: Fraction, r: int) -> str:
    """coef * sqrt(r) in LaTeX, r square-free."""
    coef = Fraction(coef)
    if r == 1:
        return _frac_tex(coef)
    root = rf"\sqrt{{{r}}}"
    if coef.denominator == 1:
        return root if coef == 1 else f"{coef.numerator}{root}"
    top = root if coef.numerator == 1 else f"{coef.numerator}{root}"
    return rf"\tfrac{{{top}}}{{{coef.denominator}}}"


def _eq(line) -> str:
    """The equation a x + b y + c = 0 in LaTeX, without 1s and 0s."""
    out = ""
    for coef, name in zip(line, ("x", "y", "")):
        coef = int(coef)
        if coef == 0:
            continue
        size = "" if abs(coef) == 1 and name else str(abs(coef))
        sign = "-" if coef < 0 else ("+" if out else "")
        out += (f" {sign} " if out else sign) + size + name
    return out + " = 0"


def _same_up_to_scale(got, right) -> bool:
    """Whether a field compared up to scale would take `got` for `right`, with the margin."""
    g, r = np.asarray(got, float), np.asarray(right, float)
    gg = float(g @ g)
    if gg == 0.0:
        return False
    return bool(np.allclose(g * float(g @ r) / gg, r, rtol=MARGIN, atol=MARGIN))


# ------------------------------------------------------------------ checkpoint 1

def _triangle(rng, order: str, integer_length: bool) -> dict:
    """The wrong answers of checkpoint 1 and why each fails on every draw kept here:
    missing_half    the area is at least sqrt(3)/2, so twice it is another number;
    reversed_order  gives -n, and n is not zero;
    ignores_order   every order of ORDERS goes round the other way than A, B, C: -n again;
    middle_sign     the middle entry of the cross product is not 0 (rule below), and with entries
                    of at most 9 the flipped normal is off by at least 2/sqrt(243) > 0.12;
    not_unit        the cross product has integer entries, none 0: its length is at least sqrt(3)."""
    while True:
        pts = [[int(x) for x in rng.integers(-2, 5, size=3)] for _ in range(3)]
        X, Y, Z = (np.array(pts["ABC".index(name)]) for name in order)
        e1, e2 = Y - X, Z - X
        c = _cross(e1, e2)
        # every entry of the cross product nonzero (so each sign mistake shows) and small
        if 0 in c or max(map(abs, c)) > 9 or pts == EXAMPLE_TRIANGLE:
            continue
        k = sum(x * x for x in c)
        s, r = _sqrt_parts(k)
        # an integer length (3, 6, 7, 9, 11...) or a small surd
        if integer_length != (r == 1) or (r > 1 and k > 60):
            continue
        # the camera of the after page sits at the origin: the triangle's plane must not pass through it
        facing = -int(np.dot(c, X))
        if facing == 0:
            continue
        return {
            "A": pts[0], "B": pts[1], "C": pts[2], "order": list(order),
            "e1": e1.tolist(), "e2": e2.tolist(), "cross": c,
            "norm_tex": _surd_tex(Fraction(s), r), "area_tex": _surd_tex(Fraction(s, 2), r),
            "same_orders": [", ".join(o) for o in _rotations(order)[1:]],
            "flipped_order": ", ".join(order[0] + order[2] + order[1]),
            "facing": facing, "face": "front" if facing > 0 else "back",
        }


def _rotations(order: str) -> list[str]:
    return [order[i:] + order[:i] for i in range(3)]


# ------------------------------------------------------------------ checkpoint 2

def _pixels(rng) -> dict:
    """The wrong answers of checkpoint 2 and why each fails on every draw kept here: d is a nonzero
    integer (rule below), so -d (missing_half, off by |d|/2 in the area), d/2 instead of -d/2
    (y_up_rule, off by |d|), -d instead of d (reversed_order, off by 2|d|) and |d|/2 (unsigned_area,
    off by |d| since d > 0) all miss by 1/2 or more."""
    while True:
        a, b, c = ([int(x) for x in rng.integers(0, 10, size=2)] for _ in range(3))
        u, v = [b[0] - a[0], b[1] - a[1]], [c[0] - a[0], c[1] - a[1]]
        # both products of the 2 x 2 pattern nonzero; no three pixels on one line
        if u[0] * v[1] == 0 or u[1] * v[0] == 0:
            continue
        d = u[0] * v[1] - u[1] * v[0]
        # d > 0 only: C is always on the right on screen and the answer always negative, so a
        # forgotten sign (unsigned_area, |d|/2) never passes
        if d <= 0 or d > 30:
            continue
        return {
            "pix_a": a, "pix_b": b, "pix_c": c, "d": d,
            "side": "right" if d > 0 else "left",  # as seen on screen, y down
            "paper_side": "left" if d > 0 else "right",
            "turn": "clockwise" if d > 0 else "counter-clockwise",
            "area_abs_tex": _frac_tex(Fraction(abs(d), 2)),
            "signed_area_tex": _frac_tex(Fraction(-d, 2)),
        }


# ------------------------------------------------------------------ checkpoint 3

def _given_line(rng) -> list[int]:
    """A line a x + b y + c = 0 with small nonzero coefficients that passes through the picture."""
    while True:
        a, b = (int(x) for x in rng.choice([-4, -3, -2, -1, 1, 2, 3, 4], size=2))
        c = int(rng.integers(-24, 25))
        if c == 0 or math.gcd(a, b, c) != 1:
            continue
        # some point of the square [0, 9] x [0, 9] on each side
        values = [a * x + b * y + c for x in (0, 9) for y in (0, 9)]
        if min(values) < 0 < max(values):
            return [a, b, c]


def _on(line, pixel) -> bool:
    return line[0] * pixel[0] + line[1] * pixel[1] + line[2] == 0


def _pixel(rng) -> list[int]:
    return [int(x) for x in rng.integers(0, 10, size=2)]


def _lines(rng, mode: str) -> dict:
    """The wrong answers of checkpoint 3 and why each fails on every draw kept here:
    no_division         the meet (X, Y, W) has |W| >= 2 and is not the pixel (0, 0), so (X, Y) is
                        off from (X/W, Y/W) by at least 1/2 in a nonzero entry;
    middle_sign         the line with its middle entry flipped is no multiple of the line, by the
                        margin (checked below: no entry of the line is 0, and the middle one does
                        not dwarf the other two);
    normal_at_infinity  (a, b, 0) is perpendicular to the answer (b, -a, 0), never a multiple."""
    while True:
        m = _given_line(rng)
        out = {"mode": mode, "line_m": m, "eq_m": _eq(m)}
        if mode == "join_first":
            P, Q = _pixel(rng), _pixel(rng)
            if P[0] == Q[0] or P[1] == Q[1] or _on(m, P) or _on(m, Q) or [P, Q] == EXAMPLE_PIXELS:
                continue
            line = _cross([*P, 1], [*Q, 1])
            meet = _cross(line, m)
            out.update(P=P, Q=Q)
        else:
            k = _given_line(rng)
            R = _pixel(rng)
            meet = _cross(m, k)
            if _on(m, R) or _on(k, R):
                continue
            line = _cross(meet, [*R, 1])
            out.update(line_k=k, eq_k=_eq(k), R=R)
        # the two lines cross, and not at a vector that already ends in 1: the division has to be made.
        # Not at the pixel (0, 0) either, which looks the same divided or not
        if abs(meet[2]) < 2 or meet[:2] == [0, 0] or 0 in line or max(map(abs, line + meet)) > 50:
            continue
        # a slipped sign in the middle entry gives another line, clearly
        if _same_up_to_scale([line[0], -line[1], line[2]], line):
            continue
        x, y = Fraction(meet[0], meet[2]), Fraction(meet[1], meet[2])
        if max(x.denominator, y.denominator) > 4 or not (-9 <= x <= 19 and -9 <= y <= 19):
            continue

        # n is parallel to m, written with other coefficients
        t = int(rng.choice([-3, -2, -1, 2, 3]))
        c2 = int(rng.integers(-12, 13))
        if c2 == 0 or c2 == t * m[2] or abs(t * m[0]) > 9 or abs(t * m[1]) > 9:
            continue
        n = [t * m[0], t * m[1], c2]
        far = _cross(m, n)
        if max(map(abs, far)) > 60:
            continue
        g = math.gcd(*line)
        # the direction (b, -a) of the parallel lines, reduced, its first nonzero entry positive
        direction = [m[1], -m[0]]
        h = math.gcd(*direction) * (1 if (direction[0] or direction[1]) > 0 else -1)
        direction = [v // h for v in direction]
        out.update(
            line_n=n, eq_n=_eq(n),
            line_raw=line, eq_line=_eq(line),
            line_small=[v // g for v in line] if g > 1 else None,
            meet_raw=meet, meet_tex=f"({_frac_tex(x)}, {_frac_tex(y)})",
            far_raw=far, far_factor=(far[0] // direction[0]) if direction[0] else (far[1] // direction[1]), direction=direction,
        )
        return out


def make(rng, index) -> dict:
    # by the index, so that each order, kind of length and mode has its share of the variants
    order = ORDERS[index % 3]
    mode = "join_first" if index % 2 == 0 else "meet_first"
    integer_length = (index // 2) % 2 == 0
    return {**_triangle(rng, order, integer_length), **_pixels(rng), **_lines(rng, mode)}
