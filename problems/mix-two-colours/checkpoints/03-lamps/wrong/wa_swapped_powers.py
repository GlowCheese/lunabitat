# Solved correctly, then typed the wrong way round: lamp V's power as a, lamp U's as b.
from fractions import Fraction


def answer(p):
    u, v, k = p["lu"], p["lv"], p["k"]
    i, j = p["known"]
    wi, wj = p["target"]
    det = u[i] * v[j] - u[j] * v[i]
    a = Fraction(wi * v[j] - wj * v[i], det)
    b = Fraction(u[i] * wj - u[j] * wi, det)
    return {"a": float(b), "b": float(a), "t": float(a * u[k] + b * v[k])}
