# The landing point of (1, 1) taken as the second column, as if it were where e_2 lands.
# The landing point of Q is kept right.
def answer(p):
    b1, corner, Q = p["b1"], p["corner_far"], p["Q"]
    b2 = [corner[0] - b1[0], corner[1] - b1[1]]
    return {"B": [[b1[0], corner[0]], [b1[1], corner[1]]], "q": [Q[0] * b1[r] + Q[1] * b2[r] for r in range(2)]}
