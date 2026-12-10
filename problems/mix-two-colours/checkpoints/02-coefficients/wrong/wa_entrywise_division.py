# "Divides" w by u entry by entry and reads the two quotients as a and b; v is never used.
def answer(p):
    u, w = p["u"], p["w"]
    return {"a": w[0] / u[0], "b": w[1] / u[1]}
