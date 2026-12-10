import numpy as np


def proj(a, b):
    """The projection of a onto b."""
    return (a @ b) / (b @ b) * b


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    A, B, Q = (np.array(p[k], float) for k in "ABQ")
    w, e = Q - A, B - A  # the line moved to pass through the origin
    return {"r": v - proj(v, d), "dist": float(np.linalg.norm(w - proj(w, e)))}
