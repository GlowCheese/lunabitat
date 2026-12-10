"""Gives the length of the part of Q - A along the line (from A to the foot) instead of the part
away from it; r is right."""
import numpy as np


def proj(a, b):
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, B, Q = (np.array(p[k], float) for k in "ABQ")
    w, e = Q - A, B - A
    return {"r": v - proj(v, d), "dist": float(abs(w @ e) / np.linalg.norm(e))}
