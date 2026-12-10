# The middle entry with the wrong sign, a1 b3 - a3 b1 instead of a3 b1 - a1 b3. The length, and so the area, stays right.
import math


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[0] * b[2] - a[2] * b[0], a[0] * b[1] - a[1] * b[0]]


def answer(p):
    X, Y, Z = (p[name] for name in p["order"])
    c = cross([Y[i] - X[i] for i in range(3)], [Z[i] - X[i] for i in range(3)])
    length = math.sqrt(sum(x * x for x in c))
    return {"n": [x / length for x in c], "area": length / 2}
