def answer(p):
    """Pure colour j is e_j, so it comes out as column j; output channel i listens with row i."""
    M, j, i, raw = p["M"], p["j"], p["i"], p["raw"]
    column = [M[r][j] for r in range(3)]
    row = list(M[i])
    return {"out": column, "weights": [row], "value": sum(w * v for w, v in zip(row, raw))}
