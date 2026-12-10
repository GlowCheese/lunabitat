# For the parallel lines: "the last entry is 0 and the rest is (a, b)". That is the normal of the lines,
# perpendicular to the direction (b, -a) in which they meet.
def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def answer(p):
    m = p["line_m"]
    if p["mode"] == "join_first":
        line = cross([*p["P"], 1], [*p["Q"], 1])
        x = cross(line, m)
    else:
        x = cross(m, p["line_k"])
        line = cross(x, [*p["R"], 1])
    return {"line": line, "point": [x[0] / x[2], x[1] / x[2]], "far": [m[0], m[1], 0]}
