from fractions import Fraction


def answer(p):
    """d from the two arrows that leave A. With y down, d > 0 puts C on the right of A -> B on screen,
    so the signed area as the screen shows it (plus on the left) is -d/2."""
    (ax, ay), (bx, by), (cx, cy) = p["pix_a"], p["pix_b"], p["pix_c"]
    d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    on_the_left = d < 0
    area = Fraction(abs(d), 2)
    return {"d": d, "area": float(area if on_the_left else -area)}
