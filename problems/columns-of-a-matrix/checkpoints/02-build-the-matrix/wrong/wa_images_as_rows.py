# The two landing points copied into the matrix line by line, as rows: the transposed matrix.
# The landing point of Q is right (found from the two images directly).
def answer(p):
    b1, corner, Q = p["b1"], p["corner_far"], p["Q"]
    b2 = [corner[0] - b1[0], corner[1] - b1[1]]
    return {"B": [list(b1), list(b2)], "q": [Q[0] * b1[r] + Q[1] * b2[r] for r in range(2)]}
