def answer(p):
    """Three landing points, each with two entries, side by side: 2 rows, 3 columns."""
    columns, corner = [p["p1"], p["p2"], p["p3"]], p["corner"]
    P = [[c[r] for c in columns] for r in range(2)]
    return {"P": P, "c": [sum(corner[n] * columns[n][r] for n in range(3)) for r in range(2)]}
