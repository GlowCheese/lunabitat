import numpy as np


def proj(a, b):
    """The projection of a onto b."""
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, B, X = (np.array(p[k], float) for k in "ABX")  # X: Q, or R in reverse mode
    foot = A + proj(X - A, B - A)
    return {"m": 2 * proj(v, d) - v, "q": 2 * foot - X}
