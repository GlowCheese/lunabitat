# The line's cross product with the wrong sign in its middle entry: another line, which no scale repairs.
# The pixel and m x n are kept right.
def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def slipped(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[0] * b[2] - a[2] * b[0], a[0] * b[1] - a[1] * b[0]]


def answer(p):
    m = p["line_m"]
    far = cross(m, p["line_n"])
    if p["mode"] == "join_first":
        line = slipped([*p["P"], 1], [*p["Q"], 1])
        x = cross(cross([*p["P"], 1], [*p["Q"], 1]), m)
    else:
        x = cross(m, p["line_k"])
        line = slipped(x, [*p["R"], 1])
    return {"line": line, "point": [x[0] / x[2], x[1] / x[2]], "far": far}
