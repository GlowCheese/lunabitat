# Treats the mix as a blend, b = 1 - a: a from the first given channel alone, t from that blend.
from fractions import Fraction


def answer(p):
    u, v, k = p["lu"], p["lv"], p["k"]
    i = p["known"][0]
    a = Fraction(p["target"][0] - v[i], u[i] - v[i])
    b = 1 - a
    return {"a": float(a), "b": float(b), "t": float(a * u[k] + b * v[k])}
