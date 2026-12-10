"""Answer checkpoints (`kind: answer`, D-018): the learner types numbers, vectors and matrices.

A checkpoint folder holds ref.py and wrong/wa_*.py, each defining `answer(p) -> dict`: one value
per field (a number, a list for a vector, a list of rows for a matrix), computed from the variant's
parameters `p` (F-011; `{}` for a problem without variants). The checkpoint's frontmatter may set:

    fields: [x, P]          the fields in the order the form shows them (default: ref's order)
    label_x: "..."          markdown shown before the field (default `$x$`); may use the variant's parameters
    up_to_P: scale          compare up to sign, scale, order (a set of numbers) or span (one vector per
                            row; any basis of the same subspace passes)
    shape_P: free           do not show the expected shape: the learner types rows (needed when the
                            shape itself is part of the answer, e.g. the dimension of a null space)
    tolerance: 1e-4         absolute and relative tolerance (default DEFAULT_TOLERANCE)

An entry may be a decimal or an exact expression: `2/3`, `-sqrt(3)/2`, `pi/4`, `2^-3`, `cos(pi/6)`.
The submission is JSON: {"fields": {"x": "2/3", "v": ["1", "0"], "P": [["1", "0"], ["0", "1"]],
"B": "1 0 -1\\n0 1 2"}} (a free field is text: one row per line, entries split by spaces or commas).
"""

from __future__ import annotations

import ast
import math
import operator
import re

import numpy as np

UP_TO = ("sign", "scale", "order", "span")
DEFAULT_TOLERANCE = 1e-4
MAX_ENTRY_CHARS = 120
MAX_ENTRIES = 400

_FUNCS = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "asin": math.asin,
          "acos": math.acos, "atan": math.atan, "atan2": math.atan2, "exp": math.exp, "log": math.log,
          "ln": math.log, "abs": abs}
_CONSTS = {"pi": math.pi, "e": math.e}
_BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
           ast.Pow: operator.pow}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


class AnswerError(ValueError):
    """An entry or a submission that cannot be read; the message is for the learner."""


def evaluate(text: str) -> float:
    """The value of one typed entry: a number or a small arithmetic expression, never code."""
    t = str(text).strip()
    if not t:
        raise AnswerError("an entry is empty")
    if len(t) > MAX_ENTRY_CHARS:
        raise AnswerError(f"an entry is longer than {MAX_ENTRY_CHARS} characters")
    t = t.replace("^", "**").replace("−", "-").replace("×", "*").replace("·", "*").replace("π", "pi")
    try:
        tree = ast.parse(t, mode="eval")
    except SyntaxError:
        raise AnswerError(f"`{text.strip()}` is not a number or an expression (write 2*pi, not 2pi)") from None
    try:
        value = float(_eval(tree.body))
    except AnswerError:
        raise
    except (ArithmeticError, ValueError, TypeError) as e:
        raise AnswerError(f"`{text.strip()}` cannot be computed ({e})") from None
    if not math.isfinite(value):
        raise AnswerError(f"`{text.strip()}` is not a finite number")
    return value


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTS:
        return _CONSTS[node.id]
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and (abs(right) > 64 or abs(left) > 1e6):
            raise AnswerError("a power is too large")
        return _BINARY[type(node.op)](left, right)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS
            and not node.keywords and 1 <= len(node.args) <= 2):
        return _FUNCS[node.func.id](*(_eval(a) for a in node.args))
    raise AnswerError(f"`{ast.unparse(node)}` is not allowed: use numbers, + - * / ^, pi, e, sqrt, sin, cos, tan, exp, log")


def as_array(value) -> np.ndarray:
    """A reference value (number, list, list of rows) as a float array."""
    a = np.asarray(value, dtype=float)
    if a.ndim > 2:
        raise ValueError("an answer field is a number, a vector or a matrix")
    return a


def field_specs(meta: dict, expected: dict, render=lambda s: s) -> list[dict]:
    """What the form shows for each field: name, label, shape (None when free), how it is compared."""
    names = meta.get("fields") or list(expected)
    names = [names] if isinstance(names, str) else list(names)
    missing = [n for n in names if n not in expected]
    if missing:
        raise ValueError(f"ref.py answer() has no value for {', '.join(missing)}")
    out = []
    for name in names:
        up_to = meta.get(f"up_to_{name}")
        if up_to is not None and up_to not in UP_TO:
            raise ValueError(f"up_to_{name}: {up_to!r} is not one of {', '.join(UP_TO)}")
        free = str(meta.get(f"shape_{name}", "")).lower() == "free" or up_to == "span"
        a = as_array(expected[name])
        out.append({"name": name, "label": render(str(meta.get(f"label_{name}", f"${name}$"))),
                    "shape": None if free else list(a.shape), "up_to": up_to,
                    "tolerance": float(meta.get("tolerance", DEFAULT_TOLERANCE))})
    return out


def read_submission(text: str, specs: list[dict]) -> dict[str, np.ndarray]:
    """The typed values, one array per field, or AnswerError naming what cannot be read."""
    import json

    try:
        data = json.loads(text)
        fields = data["fields"]
        if not isinstance(fields, dict):
            raise TypeError
    except (ValueError, KeyError, TypeError):
        raise AnswerError("the submission is not an answer form") from None
    out, count = {}, 0
    for f in specs:
        raw = fields.get(f["name"])
        if raw is None:
            raise AnswerError(f"{f['name']} is missing")
        try:
            if f["shape"] is None:
                rows = [r for r in re.split(r"[\n;]+", str(raw)) if r.strip()]
                cells = [[c for c in re.split(r"[\s,]+", r.strip()) if c] for r in rows]
                if len({len(r) for r in cells}) > 1:
                    raise AnswerError("every row needs the same number of entries")
            elif len(f["shape"]) == 0:
                cells = raw
            elif len(f["shape"]) == 1:
                cells = list(raw)
            else:
                cells = [list(r) for r in raw]
        except TypeError:
            raise AnswerError(f"{f['name']} is not filled in as the form asks") from None
        flat = np.asarray(cells, dtype=object).ravel()
        count += flat.size
        if count > MAX_ENTRIES:
            raise AnswerError(f"more than {MAX_ENTRIES} entries")
        values = np.array([evaluate(c) for c in flat], dtype=float).reshape(np.shape(cells))
        if f["shape"] is not None and list(values.shape) != f["shape"]:
            raise AnswerError(f"{f['name']} should have shape {tuple(f['shape'])}")
        out[f["name"]] = values
    return out


def compare(expected, got: np.ndarray, spec: dict) -> tuple[bool, str | None]:
    """Whether a typed value matches the reference, and a hint that gives nothing away."""
    exp = as_array(expected)
    tol = spec["tolerance"]
    up_to = spec["up_to"]
    if up_to == "span":
        e, g = np.atleast_2d(exp), np.atleast_2d(got)
        if g.size == 0 or e.shape[1] != g.shape[1]:
            return False, f"each vector should have {e.shape[1]} entries"
        if _rank(g, tol) < g.shape[0]:
            return False, "the vectors are not independent, so they are not a basis"
        same = _rank(e, tol) == _rank(g, tol) == _rank(np.vstack([e, g]), tol)
        return same, None if same else "these vectors span a different subspace"
    if up_to == "order":
        e, g = np.sort(exp.ravel()), np.sort(got.ravel())
        if e.shape != g.shape:
            return False, "not the right number of values"
        return _close(g, e, tol), None
    if spec["shape"] is None:
        # a free field: one typed row stands for a vector or a number, and a wrong shape is only
        # "wrong", since the shape is part of what the learner has to find
        if exp.ndim <= 1 and got.ndim == 2 and 1 in got.shape:
            got = got.ravel() if exp.ndim == 1 else got.reshape(())
        if got.shape != exp.shape:
            return False, "not the right shape"
    elif got.shape != exp.shape:
        return False, f"should have shape {exp.shape}"
    if up_to == "sign":
        return _close(got, exp, tol) or _close(-got, exp, tol), None
    if up_to == "scale":
        gg = float(np.vdot(got, got))
        if gg == 0.0:
            return False, "the zero vector is never the answer here"
        c = float(np.vdot(got, exp)) / gg
        return _close(c * got, exp, tol), None
    return _close(got, exp, tol), None


def _close(a: np.ndarray, b: np.ndarray, tol: float) -> bool:
    return bool(np.allclose(a, b, rtol=tol, atol=tol))


def _rank(a: np.ndarray, tol: float) -> int:
    if a.size == 0:
        return 0
    s = np.linalg.svd(a, compute_uv=False)
    return int((s > tol * max(1.0, float(s.max(initial=0.0)))).sum())


def form_values(expected: dict, specs: list[dict]) -> dict:
    """A submission's "fields" that types exactly the given values: how verify submits ref.py's and
    the wrong answers, and what `judge.py answer-ref` prints for end-to-end tests."""
    out = {}
    for f in specs:
        a = as_array(expected[f["name"]])
        if f["shape"] is None:
            rows = np.atleast_2d(a) if a.ndim else a.reshape(1, 1)
            out[f["name"]] = "\n".join(" ".join(repr(float(x)) for x in r) for r in rows)
        elif a.ndim == 0:
            out[f["name"]] = repr(float(a))
        elif a.ndim == 1:
            out[f["name"]] = [repr(float(x)) for x in a]
        else:
            out[f["name"]] = [[repr(float(x)) for x in r] for r in a]
    return out
