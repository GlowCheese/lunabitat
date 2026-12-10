# Row and column confused on the third question: the raw pixel is dotted with column i, not row i.
# The first two fields are right.
def answer(p):
    M, j, i, raw = p["M"], p["j"], p["i"], p["raw"]
    return {"out": [M[r][j] for r in range(3)], "weights": [list(M[i])],
            "value": sum(M[r][i] * raw[r] for r in range(3))}
