"""The squared distance instead of the distance: the sum of squared differences without its square root."""
import numpy as np


def answer(p):
    q, c = np.array(p["q"], float), np.array(p["c1"], float)
    norm_q, norm_c = np.sqrt(q @ q), np.sqrt(c @ c)
    d = q - c
    return {"norm_q": norm_q, "norm_c": norm_c, "dist": d @ d, "cos": q @ c / (norm_q * norm_c)}
