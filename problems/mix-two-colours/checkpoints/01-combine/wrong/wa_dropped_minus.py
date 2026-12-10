# The minus sign of the negative coefficient is lost: 2u - 3v computed as 2u + 3v.
def answer(p):
    u, v, alpha, beta = p["u"], p["v"], abs(p["alpha"]), abs(p["beta"])
    return {"p": [alpha * u[i] + beta * v[i] for i in range(2)]}
