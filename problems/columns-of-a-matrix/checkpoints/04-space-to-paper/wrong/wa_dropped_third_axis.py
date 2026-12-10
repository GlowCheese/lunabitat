# "The paper has no third coordinate": P is right, but the corner is drawn from its first two
# coordinates only, as if the third column were not there.
def answer(p):
    columns, corner = [p["p1"], p["p2"], p["p3"]], p["corner"]
    P = [[c[r] for c in columns] for r in range(2)]
    return {"P": P, "c": [sum(corner[n] * columns[n][r] for n in range(2)) for r in range(2)]}
