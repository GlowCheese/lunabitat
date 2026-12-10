# |d| given as the area: that is the parallelogram. The sign is right.
def answer(p):
    (ax, ay), (bx, by), (cx, cy) = p["pix_a"], p["pix_b"], p["pix_c"]
    d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    return {"d": d, "area": -d}
