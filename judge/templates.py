"""Variants (F-011): one problem, many versions, each attempt on one the learner has not seen.

A problem with variants has problems/<slug>/variants.py:

    COUNT = 30                      optional, how many variants (default DEFAULT_COUNT)
    def make(rng) -> dict:          the parameters of one variant, from a numpy Generator seeded by
                                    the problem and the variant's index; numbers, strings, lists
    def make(rng, index) -> dict:   the same, also told the index (0..COUNT-1), to spread modes
                                    evenly (index % 3) or pick from a fixed list of configurations

Its checkpoints' briefs, after pages and field labels are Jinja2 templates over those parameters:
`{{ a }}`, `$A = {{ A | tex }}$` (a list of rows as a matrix, a list as a column vector),
`{{ x | num }}` (an integer stays an integer), `{% if p.mode == "inverse" %}…{% endif %}`.
A string entry of a vector or matrix is LaTeX kept as it is (`[3, "t", 1]` shows an unknown `t`).
`p` names all the parameters together, so no parameter is called `p`.
The overview (problem.md) is shared by every variant and has no template tags. Only answer
checkpoints read the parameters (`answer(p)` in ref.py); in other kinds the brief stays the same.

An attempt stores only its variant's index, so once a problem is released the parameters of an
index must not change under it. `judge.py lock <slug>` writes variants.lock, a fingerprint per
variant; verify then fails when a variant drawn today differs from its line (raising COUNT adds
variants and keeps the old ones).
"""

from __future__ import annotations

import hashlib
import importlib.util
import inspect
import json
import math
from pathlib import Path

DEFAULT_COUNT = 30
LOCK = "variants.lock"
TAGS = ("{{", "{%")


_MODULES: dict = {}


def module(problem_dir: Path):
    """variants.py, loaded once per process (so it may keep what it computed for one variant to
    draw the next, as long as each index's parameters never depend on the order of the calls)."""
    path = problem_dir / "variants.py"
    if not path.is_file():
        return None
    key = (str(path), path.stat().st_mtime_ns)
    if key not in _MODULES:
        spec = importlib.util.spec_from_file_location(f"variants_{problem_dir.name.replace('-', '_')}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MODULES[key] = mod
    return _MODULES[key]


def count(problem_dir: Path) -> int:
    """How many variants the problem has; 0 when it has none."""
    mod = module(problem_dir)
    return 0 if mod is None else int(getattr(mod, "COUNT", DEFAULT_COUNT))


_PARAMS: dict = {}


def params(problem_dir: Path, index: int) -> dict:
    """The parameters of variant `index`, the same on every machine and every run. Kept per process
    (verify asks for each variant many times), keyed by variants.py's modification time."""
    path = problem_dir / "variants.py"
    key = (str(problem_dir), index, path.stat().st_mtime_ns if path.is_file() else None)
    if key not in _PARAMS:
        _PARAMS[key] = _make(problem_dir, index)
    return json.loads(json.dumps(_PARAMS[key]))  # a fresh copy: a caller may change what it gets


def _make(problem_dir: Path, index: int) -> dict:
    import numpy as np

    mod = module(problem_dir)
    if mod is None:
        return {}
    n = int(getattr(mod, "COUNT", DEFAULT_COUNT))
    if not 0 <= index < n:
        raise ValueError(f"{problem_dir.name} has variants 0..{n - 1}, not {index}")
    seed = int.from_bytes(hashlib.sha256(problem_dir.name.encode()).digest()[:4], "big")
    rng = np.random.default_rng([seed, index])
    takes_index = len(inspect.signature(mod.make).parameters) >= 2
    p = plain(mod.make(rng, index) if takes_index else mod.make(rng))
    if not isinstance(p, dict):
        raise ValueError(f"{problem_dir.name}: make() must return a dict")
    json.dumps(p)  # numbers, strings, lists and dicts only
    if "p" in p:
        raise ValueError(f"{problem_dir.name}: no parameter may be named p, which templates use for all of them")
    return p


def fingerprint(p: dict) -> str:
    """A short hash of one variant's parameters; floats to 9 digits, so machines agree on it."""
    def rounded(v):
        if isinstance(v, float):
            return float(f"{v:.9g}")
        if isinstance(v, dict):
            return {k: rounded(x) for k, x in v.items()}
        if isinstance(v, list):
            return [rounded(x) for x in v]
        return v
    return hashlib.sha256(json.dumps(rounded(p), sort_keys=True).encode()).hexdigest()[:16]


def write_lock(problem_dir: Path) -> int:
    n = count(problem_dir)
    lines = [f"{k} {fingerprint(params(problem_dir, k))}" for k in range(n)]
    head = "# one line per variant: its index and a fingerprint of its parameters (judge/templates.py)"
    (problem_dir / LOCK).write_text("\n".join([head, *lines]) + "\n", encoding="utf8")
    return n


def lock_errors(problem_dir: Path) -> list[str] | None:
    """What changed since variants.lock was written; None when the problem has no lock yet."""
    path = problem_dir / LOCK
    if not path.is_file():
        return None
    locked = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if line.strip() and not line.startswith("#"):
            k, h = line.split()
            locked[int(k)] = h
    n = count(problem_dir)
    if n < len(locked):
        return [f"COUNT is {n} but variants.lock holds {len(locked)} variants: attempts may be on the missing ones"]
    changed = [k for k, h in sorted(locked.items()) if fingerprint(params(problem_dir, k)) != h]
    if not changed:
        return []
    shown = ", ".join(map(str, changed[:8])) + (" …" if len(changed) > 8 else "")
    return [f"variants {shown} differ from variants.lock, so an attempt in progress on them would see other numbers; "
            f"if the problem is not released yet, or that is meant, run `judge.py lock {problem_dir.name}`"]


def plain(value):
    """numpy values as plain Python ones, so parameters are JSON and render the same everywhere."""
    if hasattr(value, "tolist"):
        return value.tolist()
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    return value


def num(x) -> str:
    """A number as a statement shows it: integers without a decimal point, others to 4 significant digits.
    A string is already LaTeX (an unknown in a vector) and stays as it is."""
    if isinstance(x, str):
        return x
    x = float(x)
    if math.isclose(x, round(x), abs_tol=1e-9):
        return str(int(round(x)))
    return f"{x:.4g}"


def tex(value) -> str:
    """A number, a vector (as a column) or a matrix (a list of rows) in LaTeX."""
    if isinstance(value, (list, tuple)):
        rows = [list(r) for r in value] if value and isinstance(value[0], (list, tuple)) else [[v] for v in value]
        body = r" \\ ".join(" & ".join(num(c) for c in r) for r in rows)
        return r"\begin{bmatrix} " + body + r" \end{bmatrix}"
    return num(value)


_ENV = None


def render(text: str | None, p: dict) -> str | None:
    """A template filled with a variant's parameters; an unknown name is an error, never blank."""
    global _ENV
    if text is None:
        return None
    if _ENV is None:
        import jinja2

        _ENV = jinja2.Environment(undefined=jinja2.StrictUndefined, autoescape=False, keep_trailing_newline=True)
        _ENV.filters.update(tex=tex, num=num)
    return _ENV.from_string(text).render(p=p, **p)


def has_tags(text: str | None) -> bool:
    return bool(text) and any(t in text for t in TAGS)
