# B is right, but Q is multiplied from the wrong side (Q^T B): its coordinates are put on the rows
# of B, so the "landing point" is that of the transposed map.
def answer(p):
    b1, corner, Q = p["b1"], p["corner_far"], p["Q"]
    b2 = [corner[0] - b1[0], corner[1] - b1[1]]
    B = [[b1[0], b2[0]],
         [b1[1], b2[1]]]
    return {"B": B, "q": [Q[0] * B[0][c] + Q[1] * B[1][c] for c in range(2)]}
