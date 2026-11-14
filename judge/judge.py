"""Lunabitat judge.

    python3 judge/judge.py list                       every problem as JSON (frontmatter + statement)
    python3 judge/judge.py run <slug> <solution.py>   judge a solution, print the result as JSON
    python3 judge/judge.py verify [slug ...]          reference solutions must AC, wrong/ ones must not
    python3 judge/judge.py envs [--prune]             build every problem's environment; --prune drops unused ones

A problem lives in problems/<slug>/:
    problem.md   frontmatter + statement (markdown)
    gen.py       tests() -> list of dicts of keyword arguments (numpy arrays or scalars), seeded;
                 keys starting with "_" are hidden ground truth: passed to check.py, never to the solution
    ref.py       the reference solution
    check.py     optional: check(expected, got, args) -> (ok, message); default compares arrays
                 problem.md frontmatter `libraries: [opencv]` lists the extra libraries allowed
                 (dependency groups in pyproject.toml); solutions run in an environment with
                 exactly numpy plus those (judge/envs.py, D-006)
    wrong/       optional: solutions that must fail; the filename starts with the verdict they
                 must get, e.g. tle_naive.py, wa_off_by_one.py, rte_shape.py

The time limit of each test is max(tl_min, tl_factor * reference time on the same machine),
so limits stay fair on a slow machine (Raspberry Pi) without calibration.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import selectors
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import envs

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS = Path(os.environ.get("LUNABITAT_PROBLEMS", ROOT / "problems"))
CACHE = Path(os.environ.get("LUNABITAT_CACHE", ROOT / ".cache" / "judge"))
RUNNER = Path(__file__).resolve().parent / "runner.py"

DEFAULTS = {"tl_factor": 5.0, "tl_min": 0.5, "mem_mb": 1024, "tolerance": 1e-6, "entry": "solve"}
STARTUP_GRACE = 10.0  # seconds allowed for interpreter + numpy import + loading the solution


# ---------------------------------------------------------------- problem files

def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    meta: dict = {}
    for line in head.splitlines():
        line = line.split(" #", 1)[0].rstrip()
        if not line or ":" not in line:
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = _value(value.strip())
    return meta, body.lstrip("\n")


def _value(v: str):
    if v.startswith("[") and v.endswith("]"):
        return [_value(x.strip()) for x in v[1:-1].split(",") if x.strip()]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    for cast in (int, float):
        try:
            return cast(v)
        except ValueError:
            pass
    return v


def load_problem(slug: str, with_env: bool = False) -> dict:
    folder = PROBLEMS / slug
    meta, statement = parse_frontmatter((folder / "problem.md").read_text(encoding="utf8"))
    meta = {**DEFAULTS, **meta, "slug": slug}
    meta["statement"] = statement
    meta["dir"] = folder
    meta["libraries"] = envs.libraries(meta)
    if with_env:
        meta["python"] = envs.python_for(meta)
    return meta


def list_problems() -> list[dict]:
    out = []
    for folder in sorted(PROBLEMS.iterdir()):
        if (folder / "problem.md").is_file():
            p = load_problem(folder.name)
            p.pop("dir")
            out.append(p)
    return out


def _import(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- tests and expected outputs

def _fingerprint(problem: dict) -> str:
    h = hashlib.sha256(envs.key_of(problem["python"]).encode())
    for name in ("gen.py", "ref.py", "problem.md"):
        h.update((problem["dir"] / name).read_bytes())
    return h.hexdigest()[:16]


def prepare(problem: dict) -> tuple[Path, int, list[float]]:
    """Write the tests and the reference outputs and times, once per version of the problem."""
    import numpy as np

    folder = CACHE / problem["slug"] / _fingerprint(problem)
    meta_file = folder / "ref.json"
    if meta_file.is_file():
        meta = json.loads(meta_file.read_text())
        return folder, meta["n"], meta["times"]

    shutil.rmtree(CACHE / problem["slug"], ignore_errors=True)
    folder.mkdir(parents=True)
    tests = _import(problem["dir"] / "gen.py", f"gen_{problem['slug']}").tests()
    for i, args in enumerate(tests):
        np.savez(folder / f"{i}.npz", **{k: np.asarray(v) for k, v in args.items() if not k.startswith("_")})
        hidden = {k: np.asarray(v) for k, v in args.items() if k.startswith("_")}
        if hidden:
            np.savez(folder / f"{i}.hidden.npz", **hidden)

    res = _run(problem["dir"] / "ref.py", problem, folder, len(tests), "expected", limits=None)
    if res["verdict"] != "AC":
        shutil.rmtree(folder)
        raise RuntimeError(f"reference solution of {problem['slug']} failed: {res}")
    times = [t["time"] for t in res["tests"]]
    meta_file.write_text(json.dumps({"n": len(tests), "times": times}))
    return folder, len(tests), times


# ---------------------------------------------------------------- running

def _run(solution: Path, problem: dict, folder: Path, n: int, suffix: str, limits: list[float] | None, check=None) -> dict:
    """Run a solution over all tests, stopping at the first failure. Without limits, never TLE.

    `check(i)` is called as soon as test i finishes and returns an error message for a wrong
    answer, so a wrong answer on test 2 is reported without running the remaining tests.
    """
    cmd = [problem["python"], "-I", str(RUNNER), str(solution), str(problem["entry"]), str(folder), str(n), suffix, str(int(problem["mem_mb"]))]
    # One thread for BLAS/OpenMP: fair timing on any machine, and no per-thread memory overhead.
    env = {**os.environ, **{k: "1" for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}}
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=tempfile.gettempdir(), env=env)
    sel = selectors.DefaultSelector()
    sel.register(proc.stdout, selectors.EVENT_READ)

    results: list[dict] = []
    current = None  # (test index, wall clock deadline)
    deadline = time.monotonic() + STARTUP_GRACE
    buf = ""

    def finish(verdict: str, **extra) -> dict:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        return {"verdict": verdict, "tests": results, **extra}

    while True:
        timeout = deadline - time.monotonic() if deadline else None
        if timeout is not None and timeout <= 0:
            if current is not None:
                peak = _peak_mb(proc.pid)
                if peak > float(problem["mem_mb"]):
                    results.append({"test": current, "verdict": "MLE", "time": None, "mem": peak})
                    return finish("MLE", failed_test=current, detail=f"peak memory {peak:.0f} MB, limit {problem['mem_mb']} MB")
                results.append({"test": current, "verdict": "TLE", "time": limits[current] if limits else None})
                return finish("TLE", failed_test=current)
            return finish("RTE", failed_test=0, detail="the solution took too long to load")
        events = sel.select(timeout)
        if not events:
            continue
        chunk = proc.stdout.readline()
        if chunk == "":
            break
        buf = chunk.strip()
        if not buf:
            continue
        msg = json.loads(buf)
        i = msg["test"]
        if msg["status"] == "start":
            current = i
            deadline = time.monotonic() + (limits[i] * 1.5 + 1.0 if limits else 3600)
        elif msg["status"] == "done":
            current = None
            deadline = time.monotonic() + STARTUP_GRACE
            if limits and msg.get("mem", 0) > float(problem["mem_mb"]):
                results.append({"test": i, "verdict": "MLE", "time": msg["time"], "mem": msg["mem"]})
                return finish("MLE", failed_test=i, detail=f"peak memory {msg['mem']:.0f} MB, limit {problem['mem_mb']} MB")
            if limits and msg["time"] > limits[i]:
                results.append({"test": i, "verdict": "TLE", "time": msg["time"]})
                return finish("TLE", failed_test=i)
            message = check(i) if check else None
            if message is not None:
                results.append({"test": i, "verdict": "WA", "time": msg["time"]})
                return finish("WA", failed_test=i, detail=message)
            results.append({"test": i, "verdict": "OK", "time": msg["time"], "mem": msg.get("mem")})
        elif msg["status"] == "error":
            detail = msg.get("detail", "")
            if i < 0:
                return finish("RTE", failed_test=0, detail="could not load the solution:\n" + envs.explain_import_error(detail, problem))
            verdict = "MLE" if "MemoryError" in detail else "RTE"
            detail = envs.explain_import_error(detail, problem)
            results.append({"test": i, "verdict": verdict})
            return finish(verdict, failed_test=i, detail=detail)

    proc.wait()
    if len(results) < n:
        stderr = proc.stderr.read()[-2000:]
        failed = current if current is not None else len(results)
        results.append({"test": failed, "verdict": "RTE"})
        return {"verdict": "RTE", "tests": results, "failed_test": failed, "detail": f"process exited with code {proc.returncode}\n{stderr}".strip()}
    return {"verdict": "AC", "tests": results}


def _peak_mb(pid: int) -> float:
    """Peak resident memory of a live process (Linux), 0 if unknown."""
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024
    except OSError:
        pass
    return 0.0


def _checker(problem: dict, expected_dir: Path, out_dir: Path):
    """A per-test checker. Expected outputs stay in the cache, out of the solution's reach."""
    import numpy as np

    check_file = problem["dir"] / "check.py"
    custom = _import(check_file, f"check_{problem['slug']}").check if check_file.is_file() else None
    tol = float(problem["tolerance"])

    def check(i: int) -> str | None:
        expected = np.load(expected_dir / f"{i}.expected.npy", allow_pickle=False)
        got = np.load(out_dir / f"{i}.out.npy", allow_pickle=False)
        if custom:
            args = {}
            for name in (f"{i}.npz", f"{i}.hidden.npz"):
                if (expected_dir / name).is_file():
                    with np.load(expected_dir / name, allow_pickle=False) as data:
                        args.update({k: (v.item() if v.ndim == 0 else v) for k, v in data.items()})
            ok, message = custom(expected, got, args)
        else:
            ok, message = default_check(expected, got, tol)
        return None if ok else (message or "wrong answer")

    return check


def default_check(expected, got, tol: float) -> tuple[bool, str]:
    import numpy as np

    if expected.shape != got.shape:
        return False, f"wrong shape: expected {expected.shape}, got {got.shape}"
    if expected.size == 0:
        return True, ""
    try:
        diff = np.abs(expected.astype(np.float64) - got.astype(np.float64))
    except (TypeError, ValueError):
        return False, f"wrong type: expected {expected.dtype}, got {got.dtype}"
    if not np.all(np.isfinite(got.astype(np.float64))):
        return False, "output contains NaN or infinity"
    bad = diff > tol * np.maximum(1.0, np.abs(expected.astype(np.float64)))
    if bad.any():
        idx = tuple(int(x) for x in np.argwhere(bad)[0])
        return False, f"at index {idx}: expected {expected[idx].item()!r}, got {got[idx].item()!r} (max abs error {diff.max():.3g})"
    return True, ""


def judge(slug: str, solution: Path) -> dict:
    problem = load_problem(slug, with_env=True)
    folder, n, ref_times = prepare(problem)
    limits = [max(float(problem["tl_min"]), float(problem["tl_factor"]) * t) for t in ref_times]

    with tempfile.TemporaryDirectory(prefix="luna-") as work:
        work = Path(work)
        for i in range(n):
            if _same_fs(folder, work):
                os.link(folder / f"{i}.npz", work / f"{i}.npz")
            else:
                shutil.copy(folder / f"{i}.npz", work)
        sol = work / "solution.py"
        shutil.copy(solution, sol)
        res = _run(sol, problem, work, n, "out", limits, check=_checker(problem, folder, work))
    res["n_tests"] = n
    if res["verdict"] == "AC":
        res["max_time"] = max((t["time"] for t in res["tests"]), default=0.0)
    return res


def _same_fs(a: Path, b: Path) -> bool:
    try:
        return os.stat(a).st_dev == os.stat(b).st_dev
    except OSError:
        return False


def verify(slugs: list[str]) -> bool:
    ok = True
    for slug in slugs or [p["slug"] for p in list_problems()]:
        problem = load_problem(slug)
        try:
            res = judge(slug, problem["dir"] / "ref.py")
            line = f"{slug}: ref {res['verdict']}"
            ok &= res["verdict"] == "AC"
        except Exception as e:  # noqa: BLE001
            print(f"{slug}: ERROR {e}")
            ok = False
            continue
        for wrong in sorted((problem["dir"] / "wrong").glob("*.py")) if (problem["dir"] / "wrong").is_dir() else []:
            want = wrong.name.split("_", 1)[0].upper()
            got = judge(slug, wrong)["verdict"]
            line += f", {wrong.name} {got}{'' if got == want else f' (expected {want})'}"
            ok &= got == want
        print(line)
    return ok


def build_envs(prune: bool) -> int:
    keys = set()
    for p in list_problems():
        try:
            python = envs.python_for(p)
        except envs.EnvError as e:
            print(f"{p['slug']}: {e}", file=sys.stderr)
            return 1
        keys.add(envs.key_of(python))
        print(f"{p['slug']}: numpy{''.join(', ' + g for g in p['libraries'])}")
    if prune:
        for name in envs.prune(keys):
            print(f"removed {name}")
    return 0


def main(argv: list[str]) -> int:
    if argv and argv[0] in ("run", "verify", "envs"):
        try:
            import numpy  # noqa: F401
        except ImportError:
            print(f"numpy is not installed for {sys.executable}. Run `uv sync` at the repository root.", file=sys.stderr)
            return 3
    if not argv or argv[0] not in ("list", "run", "verify", "envs"):
        print(__doc__)
        return 2
    if argv[0] == "list":
        print(json.dumps(list_problems(), ensure_ascii=False))
        return 0
    if argv[0] == "envs":
        return build_envs("--prune" in argv)
    if argv[0] == "run":
        try:
            print(json.dumps(judge(argv[1], Path(argv[2]).resolve())))
        except envs.EnvError as e:
            print(json.dumps({"verdict": "JUDGE_ERROR", "detail": str(e)}))
        return 0
    return 0 if verify(argv[1:]) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
