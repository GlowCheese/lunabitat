def answer(p):
    """e_2 = (1, 1) - e_1, so it lands on corner_far - b1; the landing points of e_1 and e_2 are the
    columns of B, and Q lands on q1 b1 + q2 b2."""
    b1, corner, Q = p["b1"], p["corner_far"], p["Q"]
    b2 = [corner[0] - b1[0], corner[1] - b1[1]]
    B = [[b1[0], b2[0]],
         [b1[1], b2[1]]]
    return {"B": B, "q": [Q[0] * b1[r] + Q[1] * b2[r] for r in range(2)]}
