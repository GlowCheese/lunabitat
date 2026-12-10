"""Variants of descriptor-angles: a query q and three candidates, small integer vectors.

c1 makes a "nice" angle with q, so its cosine and angle come out exactly by hand. In practice it
is 30, 45 or 60 degrees: c1 always wins one of the three rulers, which leaves an obtuse angle
almost no room. c3 is never shown: the pages give its length and one more number,
and the other follows from |q - c3|^2 = |q|^2 + |c3|^2 - 2 q.c3. Which one is given varies:

    given = "distance"   the pages give |q - c3|, the learner finds q . c3
    given = "dot"        the pages give q . c3, the learner finds |q - c3|

A variant is kept only when

- no vector has length 0 or 1 or lies along one axis, no candidate is parallel to q, and no two
  candidates tie in distance, in cosine or in dot product;
- the nearest candidate by distance, the nearest by cosine and the one with the largest raw dot
  product are such that every wrong answer of both checkpoints fails (see `accept`).
"""

import itertools
import math

import numpy as np

COUNT = 30

LOW, HIGH = -3, 4          # entries of every vector
MAX_NORM2 = 36             # squared lengths stay small enough to work by hand
MIN_COS_GAP = 0.04         # the cosines of two candidates never differ by less
NICE = {(1, 4): 60, (1, 2): 45, (3, 4): 30}   # cos^2 as a fraction -> the acute angle


def root_tex(n: int) -> str:
    """sqrt(n) in LaTeX, as an integer when n is a perfect square."""
    r = math.isqrt(n)
    return str(r) if r * r == n else rf"\sqrt{{{n}}}"


def nice_angle(dot: int, na2: int, nb2: int):
    """The angle in degrees when it is one of the nice ones, else None."""
    if dot == 0:
        return None
    g = math.gcd(dot * dot, na2 * nb2)
    acute = NICE.get((dot * dot // g, na2 * nb2 // g))
    if acute is None:
        return None
    return acute if dot > 0 else 180 - acute


def _short(x: float):
    """x to 3 decimals, without a trailing .0 when it is whole."""
    x = round(x, 3)
    return int(x) if x == int(x) else x


def cos_tex(angle: int) -> str:
    body = {30: r"\tfrac{\sqrt{3}}{2}", 45: r"\tfrac{\sqrt{2}}{2}", 60: r"\tfrac{1}{2}"}[min(angle, 180 - angle)]
    return body if angle < 90 else "-" + body


def measures(q, c):
    """Squared length of c, squared distance to q, dot product with q, cosine."""
    n2 = int(c @ c)
    d = q - c
    dot = int(q @ c)
    return n2, int(d @ d), dot, dot / math.sqrt(int(q @ q) * n2)


def accept(q, cands):
    """The facts of a variant, or None when it is degenerate or lets a wrong answer pass."""
    nq2 = int(q @ q)
    # no zero, unit or huge vector, and none along a single axis
    if any(not 2 <= int(v @ v) <= MAX_NORM2 or np.count_nonzero(v) < 2 for v in [q, *cands]):
        return None
    m = [measures(q, c) for c in cands]
    n2, d2, dot, cos = (list(x) for x in zip(*m))
    if any(nq2 * v == t * t for v, t in zip(n2, dot)):         # no candidate parallel to q
        return None
    if len(set(d2)) < 3 or len(set(dot)) < 3:                  # no tie in distance or dot product
        return None
    if min(abs(a - b) for a, b in itertools.combinations(cos, 2)) < MIN_COS_GAP:
        return None
    if min(d2) < 2:                # wa_squared_distance: d^2 = d only for d in {0, 1}; kept off every candidate
        return None
    if dot[2] == 0:                # wa_cross_term: dropping the 2 of -2 q.c3 changes nothing only at 0
        return None
    angle = nice_angle(dot[0], nq2, n2[0])
    if angle is None:              # exact cosine and angle for c1; never 0, 90 or 180, so
        return None                # wa_raw_dot (norms multiply to more than 1) and wa_radians fail
    by_distance = int(np.argmin(d2))
    by_cosine = int(np.argmax(cos))
    by_dot = int(np.argmax(dot))
    if by_cosine == by_distance:   # the point of the problem, and wa_same_nearest
        return None
    if by_dot in (by_cosine, by_distance):   # wa_dot_ranking, wa_dot_nearest: three rulers, three winners
        return None
    if cos[by_cosine] < 0.5:       # the best match by angle is a believable match
        return None
    return {"nq2": nq2, "n2": n2, "d2": d2, "dot": dot, "cos": cos, "angle": angle,
            "by_distance": by_distance, "by_cosine": by_cosine, "by_dot": by_dot}


_BOXES = {}


def box(n: int) -> np.ndarray:
    """Every allowed vector with n entries, one per row."""
    if n not in _BOXES:
        b = np.array(list(itertools.product(range(LOW, HIGH + 1), repeat=n)))
        n2 = (b * b).sum(axis=1)
        _BOXES[n] = b[(n2 >= 2) & (n2 <= MAX_NORM2) & ((b != 0).sum(axis=1) >= 2)]
    return _BOXES[n]


ROLES = list(itertools.permutations(range(3)))   # (nearest by distance, nearest by cosine, largest dot product)
ANGLES = (30, 45, 60, 120, 135, 150)


def complete(rng, q, c1, want, batches):
    """c2, c3 from the box such that (q, c1, c2, c3) is accepted with the roles `want`, and the facts."""
    b = box(len(q))
    bn2 = (b * b).sum(axis=1)
    nq2 = int(q @ q)
    dot = b @ q
    d2 = nq2 + bn2 - 2 * dot
    cos = dot / np.sqrt(nq2 * bn2)
    i1 = int(np.flatnonzero((b == c1).all(axis=1))[0])
    for _ in range(batches):
        # a batch of random pairs, narrowed down to those with the wanted roles; `accept` is the full test
        i2, i3 = rng.integers(len(b), size=(2, 4000))
        idx = np.stack([np.full_like(i2, i1), i2, i3])
        roles = (d2[idx].argmin(axis=0), cos[idx].argmax(axis=0), dot[idx].argmax(axis=0))
        for k in np.flatnonzero((roles[0] == want[0]) & (roles[1] == want[1]) & (roles[2] == want[2])):
            c2, c3 = b[idx[1:, k]]
            f = accept(q, [c1, c2, c3])
            if f and (f["by_distance"], f["by_cosine"], f["by_dot"]) == tuple(want):
                return c2, c3, f
    return None


SEED = 20261210
_ALL = None


def make(rng, index):
    """All the variants are drawn together, in index order from one fixed seed, so that no two of
    them share the query's length and the candidates' lengths (whole configurations came back
    when each index was drawn on its own). `rng` is not used."""
    global _ALL
    if _ALL is None:
        draw, seen, _ALL = np.random.default_rng(SEED), set(), []
        for i in range(COUNT):
            while True:
                v = _draw(draw, i)
                key = (v["show"]["q_norm2"], tuple(sorted(v["show"]["norm2"])))
                if key not in seen:
                    break
            seen.add(key)
            _ALL.append(v)
    return _ALL[index]


def _draw(rng, index):
    """The roles are dealt by index, five variants for each of the six ways the three rulers can
    pick three different candidates; the rest is drawn."""
    want = ROLES[index % 6]
    while True:
        n = int(rng.choice([3, 4]))
        # c1 can only be the best match by angle at an acute angle (the best cosine is at least 1/2)
        angle = int(rng.choice(ANGLES[:3] if want[1] == 0 else ANGLES))
        b = box(n)
        bn2 = (b * b).sum(axis=1)
        q = b[int(rng.integers(len(b)))]
        nq2 = int(q @ q)
        num, den = next(k for k, a in NICE.items() if a == min(angle, 180 - angle))
        dot = b @ q
        nice = np.flatnonzero((dot * dot * den == num * nq2 * bn2) & ((dot > 0) == (angle < 90)))
        if not len(nice):
            continue
        c1 = b[int(nice[rng.integers(len(nice))])]
        found = complete(rng, q, c1, want, batches=3)
        if found is None:
            continue
        c2, c3, f = found
        i, j, k = f["by_distance"], f["by_cosine"], f["by_dot"]
        dot3, d23 = f["dot"][2], f["d2"][2]
        return {
            "n": n, "q": q, "c1": c1, "c2": c2,
            "given": "distance" if rng.integers(2) else "dot",
            # c3 is known to the learner only through two of these numbers
            "c3_norm2": f["n2"][2], "c3_dist2": d23, "c3_dot": dot3,
            "c3_norm": root_tex(f["n2"][2]), "c3_dist": root_tex(d23),
            # for the after pages only: what was hidden, and the worked values
            "c3": c3,
            "show": {
                "q_norm2": f["nq2"], "q_norm": root_tex(f["nq2"]),
                "norm2": f["n2"], "norm": [root_tex(v) for v in f["n2"]],
                "dist2": f["d2"], "dist": [root_tex(v) for v in f["d2"]],
                "dot": f["dot"], "cos": [round(v, 3) for v in f["cos"]],
                "angle": f["angle"], "cos1": cos_tex(f["angle"]),
                "norm_product1": root_tex(f["nq2"] * f["n2"][0]),
                # 2 c1: the same direction, twice the length
                "double": (2 * c1).tolist(),
                "double_dist": root_tex(f["nq2"] - 4 * f["dot"][0] + 4 * f["n2"][0]),
                "double_dot": 2 * f["dot"][0],
                # after scaling everything to length 1: |a - b|^2 = 2 - 2 cos
                "unit_dist": [_short(math.sqrt(2 - 2 * v)) for v in f["cos"]],
                "by_distance": i + 1, "by_cosine": j + 1, "by_dot": k + 1,
            },
        }
