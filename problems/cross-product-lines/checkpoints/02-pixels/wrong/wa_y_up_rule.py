# The rule of squared paper used on the screen: d > 0 read as "C on the left", so the signed area given as d/2.
# With y down it is -d/2.
def answer(p):
    (ax, ay), (bx, by), (cx, cy) = p["pix_a"], p["pix_b"], p["pix_c"]
    d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    return {"d": d, "area": d / 2}
