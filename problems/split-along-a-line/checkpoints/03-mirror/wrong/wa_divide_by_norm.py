"""Mirrors v with a projection that divides by the length of d instead of d . d; the point's image is right."""
import numpy as np


def proj(a, b):
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, B, X = (np.array(p[k], float) for k in "ABX")  # X: Q, or R in reverse mode
    foot = A + proj(X - A, B - A)
    return {"m": 2 * (v @ d) / np.linalg.norm(d) * d - v, "q": 2 * foot - X}
