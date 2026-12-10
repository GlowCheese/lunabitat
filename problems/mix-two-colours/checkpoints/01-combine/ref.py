def answer(p):
    u, v, alpha, beta = p["u"], p["v"], p["alpha"], p["beta"]
    return {"p": [alpha * u[i] + beta * v[i] for i in range(2)]}
