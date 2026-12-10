# The product taken the other way round, (C - A) x (B - A): d has the wrong sign. The signed area is kept right,
# so that d alone has to catch it.
def answer(p):
    (ax, ay), (bx, by), (cx, cy) = p["pix_a"], p["pix_b"], p["pix_c"]
    reversed_d = (cx - ax) * (by - ay) - (cy - ay) * (bx - ax)
    return {"d": reversed_d, "area": reversed_d / 2}
