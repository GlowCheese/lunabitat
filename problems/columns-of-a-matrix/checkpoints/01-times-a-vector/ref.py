def combine(A, x):
    """A x as the combination x1 a1 + x2 a2 + ... of the columns of A."""
    out = [0] * len(A)
    for c, coefficient in enumerate(x):
        for r in range(len(A)):
            out[r] += coefficient * A[r][c]
    return out


def answer(p):
    A = p["A"]
    return {"Ax": combine(A, p["x"]), "Ae": combine(A, p["ek"])}
