# Row and column confused on the second question: the weights of output channel i read down
# column i, not along row i. The value is right.
def answer(p):
    M, j, i, raw = p["M"], p["j"], p["i"], p["raw"]
    return {"out": [M[r][j] for r in range(3)], "weights": [[M[r][i] for r in range(3)]],
            "value": sum(w * v for w, v in zip(M[i], raw))}
