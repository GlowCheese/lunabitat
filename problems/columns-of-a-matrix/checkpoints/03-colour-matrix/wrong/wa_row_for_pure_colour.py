# Row and column confused on the first question: the pure colour answered with row j, not column j.
def answer(p):
    M, j, i, raw = p["M"], p["j"], p["i"], p["raw"]
    row = list(M[i])
    return {"out": list(M[j]), "weights": [row], "value": sum(w * v for w, v in zip(row, raw))}
