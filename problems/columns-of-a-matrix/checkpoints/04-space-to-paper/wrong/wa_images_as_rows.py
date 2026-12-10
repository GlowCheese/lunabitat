# The three landing points written as rows: a 3x2 matrix, the transpose of P. The corner is right.
def answer(p):
    columns, corner = [p["p1"], p["p2"], p["p3"]], p["corner"]
    return {"P": [list(c) for c in columns],
            "c": [sum(corner[n] * columns[n][r] for n in range(3)) for r in range(2)]}
