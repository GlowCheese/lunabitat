from fractions import Fraction


def answer(p):
    """a u + b v = w as two equations in a and b, solved by Cramer's rule."""
    (ux, uy), (vx, vy), (wx, wy) = p["u"], p["v"], p["w"]
    det = ux * vy - uy * vx
    a = Fraction(wx * vy - wy * vx, det)
    b = Fraction(ux * wy - uy * wx, det)
    return {"a": float(a), "b": float(b)}
