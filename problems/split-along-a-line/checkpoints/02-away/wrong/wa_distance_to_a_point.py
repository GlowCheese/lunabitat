"""Measures from Q to the point A of the line instead of to the nearest point of the line; r is right."""
import numpy as np


def proj(a, b):
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, Q = np.array(p["A"], float), np.array(p["Q"], float)
    return {"r": v - proj(v, d), "dist": float(np.linalg.norm(Q - A))}
