"""Mirrors the point as if the line passed through the origin: uses the direction B - A but never A; m is right."""
import numpy as np


def proj(a, b):
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, B, X = (np.array(p[k], float) for k in "ABX")  # X: Q, or R in reverse mode
    return {"m": 2 * proj(v, d) - v, "q": 2 * proj(X, B - A) - X}
