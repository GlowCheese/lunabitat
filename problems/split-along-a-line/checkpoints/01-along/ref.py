import numpy as np


def answer(p):
    v, d = np.array(p["v"], float), np.array(p["d"], float)
    return {"p": (v @ d) / (d @ d) * d}
