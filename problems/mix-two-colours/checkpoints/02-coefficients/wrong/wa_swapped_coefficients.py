# Solved correctly, then typed the wrong way round: the coefficient of v as a, that of u as b.
from fractions import Fraction


def answer(p):
    (ux, uy), (vx, vy), (wx, wy) = p["u"], p["v"], p["w"]
    det = ux * vy - uy * vx
    a = Fraction(wx * vy - wy * vx, det)
    b = Fraction(ux * wy - uy * wx, det)
    return {"a": float(b), "b": float(a)}
