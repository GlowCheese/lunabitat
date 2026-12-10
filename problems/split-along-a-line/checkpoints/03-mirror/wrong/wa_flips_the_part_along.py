"""Reverses the part of v along the line and keeps the part away from it (v - 2p): the opposite of
the mirror image; the point's image is right."""
import numpy as np


def proj(a, b):
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, B, X = (np.array(p[k], float) for k in "ABX")  # X: Q, or R in reverse mode
    foot = A + proj(X - A, B - A)
    return {"m": v - 2 * proj(v, d), "q": 2 * foot - X}
