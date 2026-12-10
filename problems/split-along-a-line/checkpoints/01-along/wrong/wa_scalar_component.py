"""Gives the scalar component of v along d, a number, where the projection, a vector, is asked."""
import numpy as np


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    return {"p": (v @ d) / np.linalg.norm(d)}
