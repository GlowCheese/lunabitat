from fractions import Fraction


def answer(p):
    """The two given channels are two equations in a and b (Cramer's rule); the third channel gives t."""
    u, v, k = p["lu"], p["lv"], p["k"]
    i, j = p["known"]
    wi, wj = p["target"]
    det = u[i] * v[j] - u[j] * v[i]
    a = Fraction(wi * v[j] - wj * v[i], det)
    b = Fraction(u[i] * wj - u[j] * wi, det)
    return {"a": float(a), "b": float(b), "t": float(a * u[k] + b * v[k])}
