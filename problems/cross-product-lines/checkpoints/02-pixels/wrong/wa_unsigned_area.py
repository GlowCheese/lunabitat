# The sign forgotten: the area of the triangle given where its signed area is asked.
from fractions import Fraction


def answer(p):
    (ax, ay), (bx, by), (cx, cy) = p["pix_a"], p["pix_b"], p["pix_c"]
    d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    return {"d": d, "area": float(Fraction(abs(d), 2))}
