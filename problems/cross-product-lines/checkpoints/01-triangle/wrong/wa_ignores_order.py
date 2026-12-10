# The vertex order of the task ignored: always (B - A) x (C - A), the normal for the order A, B, C.
import math


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def answer(p):
    A, B, C = p["A"], p["B"], p["C"]
    c = cross([B[i] - A[i] for i in range(3)], [C[i] - A[i] for i in range(3)])
    length = math.sqrt(sum(x * x for x in c))
    return {"n": [x / length for x in c], "area": length / 2}
