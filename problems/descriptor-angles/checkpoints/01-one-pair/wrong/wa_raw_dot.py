"""The dot product itself reported as the cosine similarity: the division by the two lengths is missing."""
import numpy as np


def answer(p):
    q, c = np.array(p["q"], float), np.array(p["c1"], float)
    d = q - c
    return {"norm_q": np.sqrt(q @ q), "norm_c": np.sqrt(c @ c), "dist": np.sqrt(d @ d), "cos": q @ c}
