"""The 2 of the cross term lost: |q - c3|^2 taken for |q|^2 + |c3|^2 - q . c3. The rest is kept right."""
import numpy as np


def measures(p):
    """Squared distance to q, cosine similarity with q and dot product with q of c1, c2, c3.

    c3 has no entries on the page, only its length and either its distance to q or its dot
    product with q: |q - c3|^2 = |q|^2 + |c3|^2 - 2 q . c3 gives the one that is missing.
    """
    q = np.array(p["q"], float)
    q2 = q @ q
    dist2, cos, dot = [], [], []
    for c in (np.array(p["c1"], float), np.array(p["c2"], float)):
        dist2.append((q - c) @ (q - c))
        cos.append(q @ c / np.sqrt(q2 * (c @ c)))
        dot.append(q @ c)
    if p["given"] == "distance":
        dot3 = (q2 + p["c3_norm2"] - p["c3_dist2"]) / 2
        dist2.append(p["c3_dist2"])
    else:
        dot3 = p["c3_dot"]
        dist2.append(q2 + p["c3_norm2"] - 2 * dot3)
    cos.append(dot3 / np.sqrt(q2 * p["c3_norm2"]))
    dot.append(dot3)
    return dist2, cos, dot


def answer(p):
    dist2, cos, dot = measures(p)
    q2 = float(np.dot(p["q"], p["q"]))
    if p["given"] == "distance":     # q . c3 = |q|^2 + |c3|^2 - |q - c3|^2, twice the true value
        wrong = q2 + p["c3_norm2"] - p["c3_dist2"]
    else:                            # |q - c3|^2 = |q|^2 + |c3|^2 - q . c3
        wrong = np.sqrt(q2 + p["c3_norm2"] - p["c3_dot"])
    return {
        "angle": np.degrees(np.arccos(np.clip(cos[0], -1, 1))),
        "c3_value": wrong,
        "near_dist": np.sqrt(min(dist2)),
        "best_cos": max(cos),
    }
