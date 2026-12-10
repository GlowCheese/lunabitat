"""The difference of the two lengths instead of the length of the difference."""
import numpy as np


def answer(p):
    q, c = np.array(p["q"], float), np.array(p["c1"], float)
    norm_q, norm_c = np.sqrt(q @ q), np.sqrt(c @ c)
    return {"norm_q": norm_q, "norm_c": norm_c, "dist": abs(norm_q - norm_c), "cos": q @ c / (norm_q * norm_c)}
