def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def answer(p):
    """Join and meet are both cross products; the pixel is read off after dividing by the last entry.
    The fields come in the order the task asks for them, which is the order of the form."""
    m = p["line_m"]
    far = cross(m, p["line_n"])
    if p["mode"] == "join_first":
        line = cross([*p["P"], 1], [*p["Q"], 1])
        x = cross(line, m)
        return {"line": line, "point": [x[0] / x[2], x[1] / x[2]], "far": far}
    x = cross(m, p["line_k"])
    line = cross(x, [*p["R"], 1])
    return {"point": [x[0] / x[2], x[1] / x[2]], "line": line, "far": far}
