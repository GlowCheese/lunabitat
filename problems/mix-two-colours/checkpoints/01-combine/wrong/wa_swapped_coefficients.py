# Each coefficient on the other vector: beta u + alpha v instead of alpha u + beta v.
def answer(p):
    u, v, alpha, beta = p["u"], p["v"], p["alpha"], p["beta"]
    return {"p": [beta * u[i] + alpha * v[i] for i in range(2)]}
