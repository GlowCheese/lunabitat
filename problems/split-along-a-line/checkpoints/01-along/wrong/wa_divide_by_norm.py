"""Divides by the length of d instead of d . d: the result is ||d|| times too long."""
import numpy as np


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    return {"p": (v @ d) / np.linalg.norm(d) * d}
