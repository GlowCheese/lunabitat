# The same slip on the basis vector: A e_k answered with row k of A, not column k. A x is right.
def answer(p):
    A, x, k = p["A"], p["x"], p["k"]
    return {"Ax": [A[r][0] * x[0] + A[r][1] * x[1] for r in range(2)],
            "Ae": list(A[k - 1])}
