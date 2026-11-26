"""Isolated Python environments for running solutions (D-006).

A problem lists the extra libraries it allows in its frontmatter (`libraries: [opencv]`). Each name
is a dependency group in the repository's pyproject.toml, so its version is pinned by uv.lock.
A solution runs in a virtual environment holding exactly numpy plus those groups: a library that
is not allowed is simply not installed, so importing it fails.

Environments are shared by every problem with the same library list, built once with uv (which
hard-links packages from its cache, so building is quick) and then made read-only so a solution
cannot change them for the next one.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENVS = Path(os.environ.get("LUNABITAT_ENVS", ROOT / ".cache" / "envs"))


class EnvError(RuntimeError):
    pass


def libraries(problem: dict) -> list[str]:
    value = problem.get("libraries") or []
    return sorted(set([value] if isinstance(value, str) else value))


def isolation_enabled() -> bool:
    return os.environ.get("LUNABITAT_ISOLATE", "1") != "0"


def requirements(groups: list[str]) -> str:
    """numpy plus the groups, pinned to the versions in uv.lock."""
    cmd = ["uv", "export", "--frozen", "--no-hashes", "--no-emit-project", "--no-header", "--no-annotate", "--no-default-groups"]
    for g in groups:
        cmd += ["--group", g]
    try:
        out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True)
    except FileNotFoundError as e:
        raise EnvError("uv is not installed; it is needed to build solution environments") from e
    except subprocess.CalledProcessError as e:
        raise EnvError(f"`uv export` failed for libraries {groups or ['numpy']}: run `uv lock` at the repository root.\n{e.stderr.strip()}") from e
    return out.stdout


def python_for(problem: dict) -> str:
    """The interpreter that runs this problem's solutions (and its reference solution)."""
    if not isolation_enabled():
        return sys.executable
    groups = libraries(problem)
    reqs = requirements(groups)
    key = hashlib.sha256(f"{sys.version}\n{reqs}".encode()).hexdigest()[:16]
    env = ENVS / key
    python = env / "bin" / "python"
    ready = ENVS / f"{key}.ready"
    if ready.is_file() and python.exists():
        return str(python)
    build(env, groups)
    ready.write_text(" ".join(groups or ["numpy"]) + "\n")
    return str(python)


def build(env: Path, groups: list[str]) -> None:
    """`uv sync` into `env` rather than `uv pip install` of the exported list: sync takes each
    package from the index uv.lock names (torch from PyTorch's CUDA index, the rest from PyPI)."""
    remove(env)
    env.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["uv", "sync", "--frozen", "--quiet", "--compile-bytecode", "--no-default-groups", "--python", sys.executable]
    for g in groups:
        cmd += ["--group", g]
    try:
        subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True, env={**os.environ, "UV_PROJECT_ENVIRONMENT": str(env)})
    except subprocess.CalledProcessError as e:
        remove(env)
        raise EnvError(f"could not build the solution environment:\n{(e.stderr or '').strip()}") from e
    make_read_only(env)


def make_read_only(path: Path) -> None:
    mask = ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH)
    for root, dirs, files in os.walk(path):
        for name in files:
            p = os.path.join(root, name)
            if not os.path.islink(p):
                os.chmod(p, os.stat(p).st_mode & mask)
    for root, dirs, _ in os.walk(path, topdown=False):
        for name in dirs:
            p = os.path.join(root, name)
            if not os.path.islink(p):
                os.chmod(p, os.stat(p).st_mode & mask)
    os.chmod(path, os.stat(path).st_mode & mask)


def remove(path: Path) -> None:
    if not path.exists():
        return
    for root, dirs, _ in os.walk(path):
        for name in dirs:
            p = os.path.join(root, name)
            if not os.path.islink(p):
                os.chmod(p, os.stat(p).st_mode | stat.S_IWUSR)
    os.chmod(path, os.stat(path).st_mode | stat.S_IWUSR)
    shutil.rmtree(path)


def prune(keep: set[str]) -> list[str]:
    """Delete environments whose key is not in `keep`."""
    removed = []
    if not ENVS.is_dir():
        return removed
    for entry in ENVS.iterdir():
        key = entry.name.split(".")[0]
        if key in keep:
            continue
        if entry.is_dir():
            remove(entry)
        else:
            entry.unlink()
        removed.append(entry.name)
    return removed


def key_of(python: str) -> str:
    return Path(python).parent.parent.name


def explain_import_error(detail: str, problem: dict) -> str:
    """Turn a ModuleNotFoundError into "this library is not allowed here"."""
    import re

    m = re.search(r"ModuleNotFoundError: No module named '([^'.]+)", detail)
    if not m:
        return detail
    allowed = ", ".join(["numpy", *libraries(problem)])
    return f"`{m.group(1)}` is not available in this problem. Allowed libraries: {allowed}.\n\n{detail}"
