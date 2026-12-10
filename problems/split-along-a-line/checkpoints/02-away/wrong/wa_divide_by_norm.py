"""The remainder of a projection that divides by the length of d instead of d . d; the distance is right."""
import numpy as np


def proj(a, b):
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, B, Q = (np.array(p[k], float) for k in "ABQ")
    w, e = Q - A, B - A
    return {"r": v - (v @ d) / np.linalg.norm(d) * d, "dist": float(np.linalg.norm(w - proj(w, e)))}
