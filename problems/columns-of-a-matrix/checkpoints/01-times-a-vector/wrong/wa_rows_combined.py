# x^T A instead of A x: the entries of x are put on the rows of A, x1 (row 1) + x2 (row 2).
# The second field is right.
def answer(p):
    A, x, k = p["A"], p["x"], p["k"]
    return {"Ax": [x[0] * A[0][c] + x[1] * A[1][c] for c in range(2)],
            "Ae": [A[0][k - 1], A[1][k - 1]]}
