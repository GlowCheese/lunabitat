"""Projects d onto v instead of v onto d: a vector along v."""
import numpy as np


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    return {"p": (v @ d) / (v @ v) * v}
