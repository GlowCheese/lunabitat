"""Lunabitat judge.

    python3 judge/judge.py list                       every problem as JSON (frontmatter + statement)
    python3 judge/judge.py run <slug> <solution.py|predictions.npy|answer.md|answer.json> [--checkpoint N]
                         [--variant V] [--artifacts DIR]
                                                      judge a solution, print the result as JSON;
                                                      with DIR, draw the sample tests there (F-008)
    python3 judge/judge.py page <slug> [--variant V]  the pages of one variant filled in, and the fields
                                                      of its answer checkpoints (F-011, D-018)
    python3 judge/judge.py answer-ref <slug> [--checkpoint N] [--variant V]   ref.py's values as the
                                                      answer form sends them (end-to-end tests)
    python3 judge/judge.py lock <slug> ...            write variants.lock: the variants as released, which verify
                                                      then keeps from changing under attempts (F-011)
    python3 judge/judge.py samples <slug> [--checkpoint N]   draw the sample tests, print their manifest (F-007)
    python3 judge/judge.py verify [slug ...]          reference solutions must AC, wrong/ ones must not;
                                                      problems needing what LUNABITAT_WORKER_CAPS lacks are skipped
    python3 judge/judge.py envs [--prune]             build every problem's environment; --prune drops unused ones
    python3 judge/judge.py catalog                    every problem on one line: slug, tier, rating, skills, gist
    python3 judge/judge.py coverage                   problems per skill of the syllabus (problems/syllabus/); gaps (D-013)

A problem lives in problems/<slug>/:
    problem.md   frontmatter + statement (markdown); the frontmatter holds title, `subject:` (a file
                 of problems/syllabus/, default cv), tier (CV problems only, D-016), rating, tags,
                 similar, `skills: [id, ...]` (ids from problems/syllabus/) and `gist:` (one line:
                 what the problem computes), which verify requires (judge/catalog.py, D-013), plus
                 `composer:` (the model that wrote it, required) and `reviewer:` (the one that
                 reviewed it, once a review was applied), shown on the problem page
    gen.py       tests() -> list of dicts of keyword arguments (numpy arrays or scalars), seeded;
                 keys starting with "_" are hidden ground truth: passed to check.py, never to the solution
    ref.py       the reference solution
    check.py     optional: check(expected, got, args) -> (ok, message) or (ok, message, score);
                 default compares arrays. A score {"correct": k, "total": n, "need": fraction}
                 makes the problem scored (F-009): every test is run and the result reports
                 correct / total over all tests; AC still means every test reached `need`
    visual.py    optional: render(args, expected, got, v) -> rows, how to draw a test (judge/visual.py)
                 problem.md frontmatter `samples: N` (default 2) or `samples: [0, 3]` picks the
                 visible sample tests: shown on the statement, drawn after a submission;
                 `tables: [name]` and `label_maps: [name]` tell the default drawing which arrays
                 are rows of numbers and which are label maps ("expected" names the output);
                 `sample_expected: false` leaves the reference's output out of the sample's .npz,
                 for a problem whose output is itself a solution (trained weights)
                 problem.md frontmatter `libraries: [opencv]` lists the extra libraries allowed
                 (dependency groups in pyproject.toml); solutions run in an environment with
                 exactly numpy plus those (judge/envs.py, D-006)
                 problem.md frontmatter `needs: [gpu]` lists what the judging machine must offer
                 (D-010); a submission waits until a machine with it is on
    wrong/       optional: solutions that must fail; the filename starts with the verdict they
                 must get, e.g. tle_naive.py, wa_off_by_one.py, rte_shape.py

A multi-step problem (D-011) keeps only its overview in problem.md (context, goal, what each
checkpoint asks for, but not what changes at a later one) and has one folder per checkpoint,
problems/<slug>/checkpoints/NN-name/, holding checkpoint.md (frontmatter that overrides the
problem's, e.g. `title`, `kind`, `needs`, `time_budget`, plus that step's brief) and the files
above (gen.py, ref.py, check.py, visual.py, wrong/), and optionally after.md: pages shown once the
checkpoint is AC (what the result means, a lead-in to the next one). The web walks an attempt
through these pages (D-014): the brief, a submit page, the result, the after pages; a line
`<!-- page -->` in checkpoint.md or after.md starts a new page, and the samples show on the first
brief page. `--checkpoint N` (from 0) picks one; a one-step problem is checkpoint 0.
    kind: code          the default: a solve() function, judged as above
    kind: predictions   gen.py makes one test (the test set); the statement offers its inputs as
                        inputs.npz and the submission is an .npy of outputs, checked by check.py;
                        ref.py and wrong/*.py are code whose output is graded the same way
    kind: text          a written answer, graded by an AI model against the public rubric.md of
                        the folder (D-012, judge/grader.py); no code runs, so the checkpoint needs
                        `ai` (a machine with the API keys). ref.md must AC and wrong/wa_*.md must WA,
                        every time over VERIFY_TEXT_RUNS gradings, with a small spread of points
    kind: answer        the learner types numbers, vectors and matrices into a form (D-018,
                        judge/answers.py); ref.py and wrong/wa_*.py define answer(p) -> dict of
                        values, compared within `tolerance` (default 1e-4), optionally up to sign,
                        scale, order or span. No code runs, so it has no samples and no environment
    time_budget: S      a fixed time limit of S seconds per test instead of the reference factor
                        (training within a compute budget)

Variants (F-011, judge/templates.py): problems/<slug>/variants.py with make(rng) -> dict gives each
attempt one of COUNT versions (default 30). The briefs, after pages and field labels of answer
checkpoints are Jinja2 templates over those parameters, and ref.py's answer(p) receives them.
Verify checks every variant: ref.py must AC on each, every wrong answer must WA on each; and once
`judge.py lock` has written variants.lock, that no variant has changed since.

The time limit of each test is max(tl_min, tl_factor * reference time on the same machine),
the reference time being the fastest of REF_TIMING_RUNS runs, so limits stay fair on a slow machine (Raspberry Pi) without calibration.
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

import answers
import catalog
import envs
import grader
import templates
import visual

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS = Path(os.environ.get("LUNABITAT_PROBLEMS", ROOT / "problems"))
CACHE = Path(os.environ.get("LUNABITAT_CACHE", ROOT / ".cache" / "judge"))
RUNNER = Path(__file__).resolve().parent / "runner.py"
SYLLABUS = PROBLEMS / "syllabus"

KINDS = ("code", "predictions", "text", "answer")  # how a checkpoint is submitted (D-011); more come with problems that need them
VERIFY_TEXT_RUNS = 3  # gradings of each sample answer in verify (D-012)
TEXT_SPREAD = 0.2  # largest spread of points between gradings of one answer, as a fraction of the total
DEFAULTS = {"tl_factor": 5.0, "tl_min": 0.5, "mem_mb": 1024, "tolerance": 1e-6, "entry": "solve", "samples": 2, "needs": []}
STARTUP_GRACE = 10.0  # seconds allowed for interpreter + numpy import + loading the solution
GPU_STARTUP_GRACE = 30.0  # the same with torch and its CUDA libraries, read from a cold disk after a boot
REF_TIMING_RUNS = 3  # the reference runs this many times; each test keeps its fastest time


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


def checkpoint_dirs(slug: str) -> list[Path]:
    """The checkpoint folders of a multi-step problem (D-011), in order; [] for a one-step problem."""
    base = PROBLEMS / slug / "checkpoints"
    return sorted(d for d in base.iterdir() if (d / "checkpoint.md").is_file()) if base.is_dir() else []


def load_problem(slug: str, with_env: bool = False, checkpoint: int = 0) -> dict:
    """A problem, or one checkpoint of a multi-step problem: the checkpoint's frontmatter overrides
    the problem's, and its folder holds gen.py, ref.py, check.py, visual.py and wrong/."""
    folder = PROBLEMS / slug
    meta, statement = parse_frontmatter((folder / "problem.md").read_text(encoding="utf8"))
    explicit = set(meta)
    meta = {**DEFAULTS, **meta, "slug": slug, "key": slug, "checkpoint": checkpoint, "kind": meta.get("kind", "code")}
    meta["statement"] = statement
    meta["dir"] = folder
    dirs = checkpoint_dirs(slug)
    if dirs:
        if not 0 <= checkpoint < len(dirs):
            raise ValueError(f"{slug} has checkpoints 0..{len(dirs) - 1}, not {checkpoint}")
        cmeta, cstatement = parse_frontmatter((dirs[checkpoint] / "checkpoint.md").read_text(encoding="utf8"))
        meta.update(cmeta)
        explicit |= set(cmeta)
        meta.update(dir=dirs[checkpoint], key=f"{slug}@{checkpoint}", checkpoint_statement=cstatement)
        meta.setdefault("kind", "code")
    elif checkpoint != 0:
        raise ValueError(f"{slug} has no checkpoints")
    if meta["kind"] not in KINDS:
        raise ValueError(f"{slug}: unknown kind {meta['kind']!r} (known: {', '.join(KINDS)})")
    meta["libraries"] = envs.libraries(meta)
    meta["needs"] = sorted(set([meta["needs"]] if isinstance(meta["needs"], str) else meta["needs"] or []))
    if meta["kind"] == "text":  # graded by an AI model: only a machine with the keys (D-012)
        meta["needs"] = sorted({*meta["needs"], "ai"})
    elif "ai" in meta["needs"]:  # the worker hands the AI keys to `ai` jobs: no submitted code may run in one
        raise ValueError(f"{meta['key']}: only a text checkpoint may need `ai`")
    if meta["kind"] == "answer" and "tolerance" not in explicit:
        meta["tolerance"] = answers.DEFAULT_TOLERANCE
    meta["variants"] = templates.count(folder)
    if with_env and meta["kind"] not in ("text", "answer"):
        meta["python"] = envs.python_for(meta)
    return meta


def list_problems() -> list[dict]:
    """Every problem for the web app; a multi-step one lists its checkpoints (their statements,
    kinds and needs), and its own `needs` is everything any checkpoint needs."""
    out = []
    for folder in sorted(PROBLEMS.iterdir()):
        if (folder / "problem.md").is_file():
            p = load_problem(folder.name)
            dirs = checkpoint_dirs(folder.name)
            if dirs:
                steps = [load_problem(folder.name, checkpoint=i) for i in range(len(dirs))]
                p["checkpoints"] = [
                    {"index": i, "title": c.get("title", f"Checkpoint {i + 1}"), "kind": c["kind"], "needs": c["needs"],
                     "statement": c["checkpoint_statement"], "time_budget": c.get("time_budget"), "entry": c["entry"],
                     "libraries": c["libraries"], "after": _read_if(dirs[i] / "after.md"),
                     "rubric": _read_if(dirs[i] / "rubric.md") if c["kind"] == "text" else None}
                    for i, c in enumerate(steps)
                ]
                p["needs"] = sorted({n for c in steps for n in c["needs"]})
                # load_problem merged checkpoint 0 into p: the problem's own title and gist win,
                # and its skills are its own plus every checkpoint's
                own, _ = parse_frontmatter((folder / "problem.md").read_text(encoding="utf8"))
                p.update({k: own[k] for k in ("title", "gist") if k in own})
                p["skills"] = sorted({*catalog.skills_of(own), *(s for c in steps for s in catalog.skills_of(c))})
                p["libraries"] = sorted({g for c in steps for g in c["libraries"]})
            for k in ("dir", "key", "checkpoint", "checkpoint_statement"):
                p.pop(k, None)
            out.append(p)
    return out


def _read_if(path: Path) -> str | None:
    return path.read_text(encoding="utf8") if path.is_file() else None


def machine_caps() -> set[str]:
    """What this machine offers (LUNABITAT_WORKER_CAPS, e.g. "gpu"), as for the worker (D-010)."""
    return {c.strip() for c in os.environ.get("LUNABITAT_WORKER_CAPS", "").split(",") if c.strip()}


def runnable_here(problem: dict) -> bool:
    return set(problem["needs"]) <= machine_caps()


def _import(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- tests and expected outputs

def _fingerprint(problem: dict) -> str:
    h = hashlib.sha256(envs.key_of(problem["python"]).encode())
    h.update(f"timing runs {REF_TIMING_RUNS}".encode())  # how reference times are measured
    for name in ("gen.py", "ref.py", "problem.md", "checkpoint.md", "check.py"):
        if (problem["dir"] / name).is_file():
            h.update((problem["dir"] / name).read_bytes())
    if problem["dir"] != PROBLEMS / problem["slug"]:  # a checkpoint: the problem's own frontmatter counts too
        h.update((PROBLEMS / problem["slug"] / "problem.md").read_bytes())
    return h.hexdigest()[:16]


class _locked:
    """An exclusive lock on a problem's cache: the web app may draw samples while a submission
    of the same problem is being judged."""

    def __init__(self, slug: str):
        CACHE.mkdir(parents=True, exist_ok=True)
        self.path = CACHE / f"{slug}.lock"

    def __enter__(self):
        import fcntl

        self.file = open(self.path, "w")
        fcntl.flock(self.file, fcntl.LOCK_EX)

    def __exit__(self, *exc):
        self.file.close()  # releases the lock


def prepare(problem: dict) -> tuple[Path, int, list[float]]:
    """Write the tests and the reference outputs and times, once per version of the problem."""
    with _locked(problem["key"]):
        return _prepare(problem)


def _prepare(problem: dict) -> tuple[Path, int, list[float]]:
    import numpy as np

    folder = CACHE / problem["key"] / _fingerprint(problem)
    meta_file = folder / "ref.json"
    if meta_file.is_file():
        meta = json.loads(meta_file.read_text())
        return folder, meta["n"], meta["times"]

    _clear_versions(problem["key"], folder.name, inputs=False)
    # A prepare killed halfway (a restart, a power cut) leaves this folder without ref.json: start over.
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    tests = _write_tests(problem, folder)

    res = _run(problem["dir"] / "ref.py", problem, folder, len(tests), "expected", limits=None)
    if res["verdict"] != "AC":
        shutil.rmtree(folder)
        raise RuntimeError(f"reference solution of {problem['slug']} failed: {res}")
    times = [t["time"] for t in res["tests"]]
    # The time limits scale with these, so a slow outlier would let a too-slow solution pass:
    # keep each test's fastest of a few runs.
    for _ in range(0 if problem.get("time_budget") else REF_TIMING_RUNS - 1):  # a fixed budget needs no timing
        again = _run(problem["dir"] / "ref.py", problem, folder, len(tests), "timing", limits=None)
        if again["verdict"] == "AC":
            times = [min(a, t["time"]) for a, t in zip(times, again["tests"])]
    for f in folder.glob("*.timing.npy"):
        f.unlink()
    meta = {"n": len(tests), "times": times}
    check = _checker(problem, folder, folder, got_suffix="expected")
    scores = [check(i)[1] for i in range(len(tests))]
    if any(scores):
        meta["reference"] = _total_score(scores)
        if meta["reference"]["score"] < meta["reference"]["need"]:
            shutil.rmtree(folder)
            raise RuntimeError(f"reference solution of {problem['slug']} scores {meta['reference']['score']:.1%}, below the pass mark")
    meta_file.write_text(json.dumps(meta))
    return folder, len(tests), times


def _clear_versions(key: str, keep: str, inputs: bool) -> None:
    """Drop older versions of a checkpoint's cache, of one kind only: a process that cannot run the
    checkpoint (inputs-*) and one that can (with the reference's outputs) may share the cache on a
    dev machine, and must not delete each other's folder while it is being read."""
    base = CACHE / key
    for d in base.iterdir() if base.is_dir() else []:
        if d.is_dir() and d.name != keep and d.name.startswith("inputs-") == inputs:
            shutil.rmtree(d, ignore_errors=True)


def _write_tests(problem: dict, folder: Path) -> list[dict]:
    import numpy as np

    tests = _import(problem["dir"] / "gen.py", f"gen_{problem['key']}").tests()
    if problem["kind"] == "predictions" and len(tests) != 1:
        raise RuntimeError(f"{problem['key']}: a predictions checkpoint has exactly one test (the test set), not {len(tests)}")
    for i, args in enumerate(tests):
        np.savez(folder / f"{i}.npz", **{k: np.asarray(v) for k, v in args.items() if not k.startswith("_")})
        hidden = {k: np.asarray(v) for k, v in args.items() if k.startswith("_")}
        if hidden:
            np.savez(folder / f"{i}.hidden.npz", **hidden)
    return tests


def prepare_inputs(problem: dict) -> tuple[Path, int]:
    """Only the tests, without the reference's outputs: what a machine that cannot run a checkpoint
    (a GPU one on the Pi) still needs to show and offer its samples. gen.py runs in the judge's
    own Python, so it never needs the checkpoint's libraries."""
    h = hashlib.sha256(b"inputs only")
    for f in (problem["dir"] / "gen.py", problem["dir"] / "checkpoint.md", PROBLEMS / problem["slug"] / "problem.md"):
        if f.is_file():
            h.update(f.read_bytes())
    folder = CACHE / problem["key"] / f"inputs-{h.hexdigest()[:16]}"
    with _locked(problem["key"]):
        if not (folder / "inputs.json").is_file():
            _clear_versions(problem["key"], folder.name, inputs=True)
            shutil.rmtree(folder, ignore_errors=True)  # left half-written by an interrupted run
            folder.mkdir(parents=True)
            (folder / "inputs.json").write_text(json.dumps({"n": len(_write_tests(problem, folder))}))
    return folder, json.loads((folder / "inputs.json").read_text())["n"]


def sample_indices(problem: dict, n: int) -> list[int]:
    if problem["kind"] == "predictions":
        return []  # its one test is the hidden test set
    value = problem.get("samples", 2)
    picked = list(range(int(value))) if isinstance(value, (int, float)) else [int(i) for i in value]
    return [i for i in picked if 0 <= i < n]


def _total_score(scores: list[dict | None]) -> dict:
    scored = [s for s in scores if s]
    correct = sum(int(s["correct"]) for s in scored)
    total = sum(int(s["total"]) for s in scored)
    return {"score": correct / total if total else 0.0, "correct": correct, "total": total, "need": max(float(s["need"]) for s in scored)}


# ---------------------------------------------------------------- running

def _run(solution: Path, problem: dict, folder: Path, n: int, suffix: str, limits: list[float] | None, check=None) -> dict:
    """Run a solution over all tests, stopping at the first failure (a scored wrong answer does
    not stop it: scored problems report the score over every test). Without limits, never TLE.

    `check(i)` is called as soon as test i finishes and returns an error message for a wrong
    answer, so a wrong answer on test 2 is reported without running the remaining tests.
    """
    # The runner's address-space cap is a safety net only; CUDA reserves far more virtual memory
    # than it uses, so a GPU checkpoint runs without it (peak resident memory is still judged)
    as_cap = 0 if "gpu" in problem["needs"] else int(problem["mem_mb"])
    grace = GPU_STARTUP_GRACE if "gpu" in problem["needs"] else STARTUP_GRACE
    cmd = [problem["python"], "-I", str(RUNNER), str(solution), str(problem["entry"]), str(folder), str(n), suffix, str(as_cap)]
    # One thread for BLAS/OpenMP: fair timing on any machine, and no per-thread memory overhead.
    env = {**os.environ, **{k: "1" for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}}
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=tempfile.gettempdir(), env=env)
    sel = selectors.DefaultSelector()
    sel.register(proc.stdout, selectors.EVENT_READ)

    results: list[dict] = []
    first_wa: tuple[int, str] | None = None
    current = None  # (test index, wall clock deadline)
    deadline = time.monotonic() + grace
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
            deadline = time.monotonic() + grace
            if limits and msg.get("mem", 0) > float(problem["mem_mb"]):
                results.append({"test": i, "verdict": "MLE", "time": msg["time"], "mem": msg["mem"]})
                return finish("MLE", failed_test=i, detail=f"peak memory {msg['mem']:.0f} MB, limit {problem['mem_mb']} MB")
            if limits and msg["time"] > limits[i]:
                results.append({"test": i, "verdict": "TLE", "time": msg["time"]})
                return finish("TLE", failed_test=i)
            message, score = check(i) if check else (None, None)
            entry = {"test": i, "verdict": "OK" if message is None else "WA", "time": msg["time"], "mem": msg.get("mem")}
            if score:
                entry["score"] = score
            results.append(entry)
            if message is not None:
                if not score:
                    return finish("WA", failed_test=i, detail=message)
                first_wa = first_wa or (i, message)  # scored problems run every test (F-009)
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
    if first_wa:
        return {"verdict": "WA", "tests": results, "failed_test": first_wa[0], "detail": first_wa[1]}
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


def _load_args(folder: Path, i: int) -> dict:
    import numpy as np

    args = {}
    for name in (f"{i}.npz", f"{i}.hidden.npz"):
        if (folder / name).is_file():
            with np.load(folder / name, allow_pickle=False) as data:
                args.update({k: (v.item() if v.ndim == 0 else v) for k, v in data.items()})
    return args


def _checker(problem: dict, expected_dir: Path, out_dir: Path, got_suffix: str = "out"):
    """A per-test checker returning (message or None, score or None). Expected outputs stay in
    the cache, out of the solution's reach."""
    import numpy as np

    check_file = problem["dir"] / "check.py"
    custom = _import(check_file, f"check_{problem['slug']}").check if check_file.is_file() else None
    tol = float(problem["tolerance"])

    def check(i: int) -> tuple[str | None, dict | None]:
        expected = np.load(expected_dir / f"{i}.expected.npy", allow_pickle=False)
        got = np.load(out_dir / f"{i}.{got_suffix}.npy", allow_pickle=False)
        score = None
        if custom:
            ok, message, *rest = custom(expected, got, _load_args(expected_dir, i))
            score = rest[0] if rest else None
        else:
            ok, message = default_check(expected, got, tol)
        return (None if ok else (message or "wrong answer")), score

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


def time_limits(problem: dict, ref_times: list[float]) -> list[float]:
    """Relative to the reference on this machine, or a fixed budget (`time_budget:` seconds per test,
    for training within a compute budget, D-011)."""
    if problem.get("time_budget"):
        return [float(problem["time_budget"])] * len(ref_times)
    return [max(float(problem["tl_min"]), float(problem["tl_factor"]) * t) for t in ref_times]


MAX_PREDICTIONS_MB = 64


def judge(slug: str, solution: Path, artifacts: Path | None = None, checkpoint: int = 0, variant: int | None = None) -> dict:
    problem = load_problem(slug, with_env=True, checkpoint=checkpoint)
    if problem["kind"] == "text":
        return _judge_text(problem, solution)
    if problem["kind"] == "answer":
        return _judge_answer(problem, solution, variant)
    folder, n, ref_times = prepare(problem)
    if problem["kind"] == "predictions" and solution.suffix != ".py":
        return _judge_predictions(problem, folder, solution)
    limits = time_limits(problem, ref_times)

    with tempfile.TemporaryDirectory(prefix="luna-") as work:
        work = Path(work)
        for i in range(n):
            _link_or_copy(folder / f"{i}.npz", work / f"{i}.npz")
        sol = work / "solution.py"
        shutil.copy(solution, sol)
        res = _run(sol, problem, work, n, "out", limits, check=_checker(problem, folder, work))
        if artifacts is not None:
            res["visuals"] = _draw_samples(problem, folder, n, artifacts, prefix="t", out_dir=work)
    res["n_tests"] = n
    scores = [t["score"] for t in res["tests"] if t.get("score")]
    if scores:
        res["score"] = _total_score(scores)  # {score, correct, total, need}
    if res["verdict"] == "AC":
        res["max_time"] = max((t["time"] for t in res["tests"]), default=0.0)
    return res


def _judge_predictions(problem: dict, folder: Path, file: Path) -> dict:
    """A predictions checkpoint: the submission is an .npy of outputs for the one (hidden) test."""
    import numpy as np

    if file.stat().st_size > MAX_PREDICTIONS_MB * 1024 * 1024:
        return {"verdict": "WA", "detail": f"the file is larger than {MAX_PREDICTIONS_MB} MB", "tests": [], "n_tests": 1}
    with tempfile.TemporaryDirectory(prefix="luna-") as work:
        work = Path(work)
        try:
            got = np.load(file, allow_pickle=False)
            if not isinstance(got, np.ndarray):
                raise ValueError("expected one array saved with np.save, not an .npz archive")
            np.save(work / "0.out.npy", got)
        except Exception as e:  # noqa: BLE001
            return {"verdict": "WA", "detail": f"could not read the predictions: {e}", "tests": [], "n_tests": 1}
        message, score = _checker(problem, folder, work)(0)
    test = {"test": 0, "verdict": "OK" if message is None else "WA", "time": None}
    res = {"verdict": "AC" if message is None else "WA", "tests": [test], "n_tests": 1}
    if message is not None:
        res.update(failed_test=0, detail=message)
    if score:
        test["score"] = score
        res["score"] = _total_score([score])
    return res


def _judge_text(problem: dict, file: Path) -> dict:
    """A text checkpoint: the AI grader scores the answer against the rubric (D-012). Nothing is
    run. A grader that cannot grade gives JUDGE_ERROR, never a verdict on the answer."""
    rubric = grader.load_rubric(problem["dir"])
    try:
        answer = file.read_text(encoding="utf8")
    except UnicodeDecodeError:
        return {"verdict": "WA", "detail": "the answer is not UTF-8 text", "tests": [], "n_tests": 1}
    if not answer.strip():
        return {"verdict": "WA", "detail": "the answer is empty", "tests": [], "n_tests": 1}
    if len(answer) > grader.MAX_ANSWER_CHARS:
        return {"verdict": "WA", "detail": f"the answer is longer than {grader.MAX_ANSWER_CHARS} characters", "tests": [], "n_tests": 1}
    question = problem.get("checkpoint_statement") or problem["statement"]
    try:
        g = grader.grade(question, rubric, answer)
    except grader.GraderError as e:
        return {"verdict": "JUDGE_ERROR", "detail": f"the AI grader could not grade this answer: {e}",
                "ai": {"provider": None, "model": None, "usage": None, "cost_usd": e.cost_usd}}
    need = float(rubric["need"])
    ok = g["correct"] >= need * g["total"] - 1e-9
    score = {"correct": g["correct"], "total": g["total"], "need": need}
    res = {"verdict": "AC" if ok else "WA", "n_tests": 1,
           "tests": [{"test": 0, "verdict": "OK" if ok else "WA", "time": None, "score": score}],
           "score": _total_score([score]), "feedback": {"criteria": g["criteria"], "model": g["model"]},
           "ai": {k: g[k] for k in ("provider", "model", "usage", "cost_usd")}}
    if not ok:
        res.update(failed_test=0, detail=f"{g['correct']} of {g['total']} points; {need:.0%} of the points are needed")
    return res


def variant_params(problem: dict, variant: int | None) -> dict:
    """The parameters of the variant a submission answers; {} for a problem without variants."""
    if not problem["variants"]:
        return {}
    if variant is None:
        raise ValueError(f"{problem['slug']} has variants: say which one with --variant")
    return templates.params(PROBLEMS / problem["slug"], variant)


def answer_page(problem: dict, p: dict) -> tuple[dict, list[dict]]:
    """ref.py's values for the variant and the fields the form shows for them."""
    ref = _import(problem["dir"] / "ref.py", f"ref_{problem['key']}").answer(p)
    return ref, answers.field_specs(problem, ref, render=_filler(problem, p))


def _filler(problem: dict, p: dict):
    """Pages and labels go through Jinja only in a problem with variants; elsewhere `{{` is LaTeX."""
    return (lambda s: templates.render(s, p)) if problem["variants"] else (lambda s: s)


def _judge_answer(problem: dict, file: Path, variant: int | None) -> dict:
    """An answer checkpoint (D-018): each typed field against ref.py's value for the variant.
    Nothing the learner sent is run; entries are read by answers.evaluate."""
    p = variant_params(problem, variant)
    expected, specs = answer_page(problem, p)
    if file.stat().st_size > 256 * 1024:
        return {"verdict": "WA", "detail": "the answer is too large", "tests": [], "n_tests": 1}
    try:
        got = answers.read_submission(file.read_text(encoding="utf8", errors="replace"), specs)
    except answers.AnswerError as e:
        return {"verdict": "WA", "detail": f"the answer cannot be read: {e}", "tests": [], "n_tests": 1}
    rows = []
    for f in specs:
        ok, hint = answers.compare(expected[f["name"]], got[f["name"]], f)
        rows.append({"name": f["name"], "ok": ok, "message": hint})
    correct = sum(r["ok"] for r in rows)
    score = {"correct": correct, "total": len(rows), "need": 1.0}
    ok = correct == len(rows)
    res = {"verdict": "AC" if ok else "WA", "n_tests": 1,
           "tests": [{"test": 0, "verdict": "OK" if ok else "WA", "time": None, "score": score}],
           "score": _total_score([score]), "feedback": {"fields": rows}}
    if not ok:  # no failed_test: a form is one answer, not a test of many
        res["detail"] = f"{correct} of {len(rows)} answers right"
    return res


def page(slug: str, variant: int | None = None) -> dict:
    """What the web shows of one variant: every checkpoint's brief and after pages filled in, and
    the fields of its answer checkpoints. Without variants, the problem as written."""
    base = load_problem(slug)
    p = variant_params(base, variant)
    fill = _filler(base, p)
    out = []
    dirs = checkpoint_dirs(slug)
    for k in range(max(1, len(dirs))):
        c = load_problem(slug, checkpoint=k)
        entry = {"index": k, "statement": fill(c.get("checkpoint_statement", c["statement"])),
                 "after": fill(_read_if(dirs[k] / "after.md")) if dirs else None}
        if c["kind"] == "answer":
            entry["fields"] = answer_page(c, p)[1]
        out.append(entry)
    return {"variant": variant if base["variants"] else None, "checkpoints": out}


def _draw_samples(problem: dict, folder: Path, n: int, dest: Path, prefix: str, out_dir: Path | None) -> list[dict]:
    """Draw the sample tests (only those; F-008 B), with the solution's output when there is one."""
    import numpy as np

    drawn = []
    for i in sample_indices(problem, n):
        got = None
        if out_dir is not None:
            out = out_dir / f"{i}.out.npy"
            if not out.is_file():
                continue  # the run stopped before this test
            got = np.load(out, allow_pickle=False)
        exp_file = folder / f"{i}.expected.npy"  # absent where the reference cannot run (prepare_inputs)
        expected = np.load(exp_file, allow_pickle=False) if exp_file.is_file() else None
        rows = visual.render(problem, _load_args(folder, i), expected, got)
        drawn.append({"test": i, "rows": visual.write(rows, dest, f"{prefix}{i}")})
    return drawn


def samples(slug: str, checkpoint: int = 0) -> dict:
    """Draw the sample tests once per version of the problem; also save each as a .npz to download.
    A predictions checkpoint has no samples but `inputs.npz`: the test set without its answers.
    On a machine that lacks what the checkpoint needs, the samples come without the reference's output."""
    problem = load_problem(slug, checkpoint=checkpoint)
    if problem["kind"] in ("text", "answer"):  # nothing to draw: the brief (and rubric or form) is the whole checkpoint
        return {"dir": "", "samples": [], "reference": None}
    if runnable_here(problem):
        problem["python"] = envs.python_for(problem)
        folder, n, _ = prepare(problem)
    else:
        folder, n = prepare_inputs(problem)
    h = hashlib.sha256(Path(visual.__file__).read_bytes() + Path(__file__).read_bytes())
    if (problem["dir"] / "visual.py").is_file():
        h.update((problem["dir"] / "visual.py").read_bytes())
    dest = folder / f"samples-{h.hexdigest()[:12]}"
    manifest = dest / "manifest.json"
    with _locked(problem["key"]):
        if not manifest.is_file():
            _write_samples(problem, folder, n, dest)
    return {"dir": str(dest.resolve()), **json.loads(manifest.read_text())}


def _write_samples(problem: dict, folder: Path, n: int, dest: Path) -> None:
    import numpy as np

    for old in folder.glob("samples-*"):
        shutil.rmtree(old, ignore_errors=True)
    dest.mkdir(parents=True, exist_ok=True)
    drawn = _draw_samples(problem, folder, n, dest, prefix="s", out_dir=None)
    for entry in drawn:
        i = entry["test"]
        args = {k: np.asarray(v) for k, v in _load_args(folder, i).items()}  # a sample's ground truth ("_" keys) is visible too
        if (folder / f"{i}.expected.npy").is_file() and str(problem.get("sample_expected", True)).lower() != "false":
            args["expected"] = np.load(folder / f"{i}.expected.npy")
        np.savez(dest / f"sample{i}.npz", **args)
        entry["npz"] = f"sample{i}.npz"
    ref = folder / "ref.json"
    manifest = {"samples": drawn, "reference": json.loads(ref.read_text()).get("reference") if ref.is_file() else None}
    if problem["kind"] == "predictions":
        np.savez(dest / "inputs.npz", **{k: v for k, v in _load_args(folder, 0).items() if not k.startswith("_")})
        manifest["inputs"] = "inputs.npz"
    (dest / "manifest.json").write_text(json.dumps(manifest))


def _link_or_copy(src: Path, dst: Path) -> None:
    """A hard link when possible (cheap), else a copy. Comparing st_dev is not enough: two mounts
    of the same filesystem (a sandboxed service's private /tmp and bind mounts) share st_dev but
    refuse links between them (EXDEV)."""
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy(src, dst)


def verify(slugs: list[str]) -> bool:
    """Every checkpoint: the reference must AC, each wrong/ solution must get the verdict its name
    starts with. A checkpoint needing what this machine lacks (e.g. a GPU) is skipped, not failed.
    For a predictions checkpoint, ref.py and wrong/*.py are code whose output is graded as the file.
    Every problem must also have a gist and skills from the syllabus, frontmatter that stays
    valid YAML, as GitHub renders it, and a solve signature on one line (judge/catalog.py)."""
    problems = list_problems()
    slugs = slugs or [p["slug"] for p in problems]
    errors = catalog.check([p for p in problems if p["slug"] in slugs], SYLLABUS, {p["slug"] for p in problems})
    for slug in slugs:
        for f in [PROBLEMS / slug / "problem.md", *(d / "checkpoint.md" for d in checkpoint_dirs(slug))]:
            errors += catalog.unsafe_frontmatter(f, str(f.relative_to(PROBLEMS)))
            meta, statement = parse_frontmatter(f.read_text(encoding="utf8"))
            errors += catalog.wrapped_signature(statement, meta.get("entry", DEFAULTS["entry"]), str(f.relative_to(PROBLEMS)))
    for slug in slugs:
        errors += _template_errors(slug)
    for e in errors:
        print(f"catalog: {e}")
    ok = not errors
    for slug in slugs:
        for k in range(max(1, len(checkpoint_dirs(slug)))):
            ok &= _verify_one(slug, k)
    return ok


def _template_errors(slug: str) -> list[str]:
    """Variants (F-011) only in problems with checkpoints, which an attempt walks with one variant;
    template tags only where the variant's parameters reach: the pages and labels of answer checkpoints."""
    errors = []
    folder = PROBLEMS / slug
    dirs = checkpoint_dirs(slug)
    has = templates.count(folder) > 0
    if has and not dirs:
        errors.append(f"{slug}: variants.py needs the checkpoint layout (an attempt holds the variant); one checkpoint is enough")
    if not dirs and load_problem(slug)["kind"] == "answer":
        errors.append(f"{slug}: an answer problem uses the checkpoint layout (the web shows forms on attempt pages); one checkpoint is enough")
    if has:
        changed = templates.lock_errors(folder)
        if changed is None:
            print(f"note: {slug} has no {templates.LOCK} yet; run `judge.py lock {slug}` when it lands")
        errors += [f"{slug}: {e}" for e in changed or []]
    if not has:  # nothing is rendered, so `{{` is only LaTeX (`{{l'_1}^2`)
        return errors
    if templates.has_tags(parse_frontmatter((folder / "problem.md").read_text(encoding="utf8"))[1]):
        errors.append(f"{slug}: problem.md is the overview every variant shares, so it has no template tags")
    for k, d in enumerate(dirs):
        c = load_problem(slug, checkpoint=k)
        tagged = templates.has_tags(c.get("checkpoint_statement")) or templates.has_tags(_read_if(d / "after.md"))
        if tagged and c["kind"] != "answer":
            errors.append(f"{c['key']}: template tags in its pages, but a {c['kind']} checkpoint does not read the variant")
    return errors


def _verify_one(slug: str, k: int) -> bool:
    problem = load_problem(slug, checkpoint=k)
    name = problem["key"]
    if not runnable_here(problem):
        print(f"{name}: skipped (needs {', '.join(problem['needs'])}; set LUNABITAT_WORKER_CAPS on a machine that has it)")
        return True
    if problem["kind"] == "text":
        return _verify_text(slug, k, problem)
    if problem["kind"] == "answer":
        return _verify_answer(slug, k, problem)
    ok = True
    try:
        res = judge(slug, problem["dir"] / "ref.py", checkpoint=k)
        line = f"{name}: ref {res['verdict']}{_score_text(res)}"
        ok &= res["verdict"] == "AC"
        samples(slug, k)  # a drawing or sample bug fails verification too
    except Exception as e:  # noqa: BLE001
        print(f"{name}: ERROR {e}")
        return False
    for wrong in sorted((problem["dir"] / "wrong").glob("*.py")) if (problem["dir"] / "wrong").is_dir() else []:
        want = wrong.name.split("_", 1)[0].upper()
        r = judge(slug, wrong, checkpoint=k)
        got = r["verdict"]
        line += f", {wrong.name} {got}{_score_text(r)}{'' if got == want else f' (expected {want})'}"
        ok &= got == want
    print(line)
    return ok


def _verify_text(slug: str, k: int, problem: dict) -> bool:
    """A text checkpoint (D-012): ref.md must AC and every wrong/wa_*.md must WA, on each of
    VERIFY_TEXT_RUNS gradings, and the points of one answer may not spread by more than
    TEXT_SPREAD of the total. It calls the AI provider (1 + wrong answers) x runs times."""
    name = problem["key"]
    try:
        grader.load_rubric(problem["dir"])
    except (OSError, ValueError) as e:
        print(f"{name}: ERROR rubric.md: {e}")
        return False
    answers = [(problem["dir"] / "ref.md", "AC")]
    wrong = problem["dir"] / "wrong"
    answers += [(f, f.name.split("_", 1)[0].upper()) for f in sorted(wrong.glob("*.md"))] if wrong.is_dir() else []
    if len(answers) < 2:
        print(f"{name}: ERROR a text checkpoint needs ref.md and at least one wrong/wa_*.md")
        return False
    ok, parts, cost = True, [], 0.0
    for path, want in answers:
        verdicts, points, total = [], [], 0
        for _ in range(VERIFY_TEXT_RUNS):
            r = judge(slug, path, checkpoint=k)
            cost += (r.get("ai") or {}).get("cost_usd") or 0.0
            verdicts.append(r["verdict"])
            if "score" in r:
                points.append(r["score"]["correct"])
                total = r["score"]["total"]
        spread = (max(points) - min(points)) if points else 0
        good = all(v == want for v in verdicts) and len(points) == VERIFY_TEXT_RUNS and spread <= TEXT_SPREAD * total
        label = "ref" if path.name == "ref.md" else path.name
        note = "" if good else f" (expected {want} every time, spread at most {TEXT_SPREAD * total:.1f})"
        parts.append(f"{label} {'/'.join(verdicts)} {points}/{total}{note}")
        ok &= good
    print(f"{name}: " + ", ".join(parts) + f" (AI cost {cost:.4f} USD)")
    return ok


def _verify_answer(slug: str, k: int, problem: dict) -> bool:
    """An answer checkpoint: on every variant, the pages render, ref.py's values AC when typed into
    the form, and every wrong/wa_*.py gets WA. A wrong answer that passes even one variant fails
    verification: the generator must leave out the variants where the mistake goes unseen."""
    name = problem["key"]
    indices = list(range(problem["variants"])) or [None]
    wrong_dir = problem["dir"] / "wrong"
    wrongs = sorted(wrong_dir.glob("*.py")) if wrong_dir.is_dir() else []
    if not wrongs:
        print(f"{name}: ERROR an answer checkpoint needs at least one wrong/wa_*.py")
        return False
    passed = {w.name: [] for w in wrongs}
    with tempfile.TemporaryDirectory(prefix="luna-") as work:
        sub = Path(work) / "answer.json"
        for v in indices:
            try:
                p = variant_params(problem, v)
                page(slug, v)  # every page and label renders
                expected, specs = answer_page(problem, p)
                sub.write_text(json.dumps({"fields": answers.form_values(expected, specs)}))
                r = _judge_answer(problem, sub, v)
                if r["verdict"] != "AC":
                    print(f"{name}: ERROR ref.py gets {r['verdict']} on variant {v}: {r.get('detail')}")
                    return False
                for w in wrongs:
                    if not w.name.startswith("wa_"):
                        print(f"{name}: ERROR {w.name}: a wrong answer is named wa_*.py")
                        return False
                    got = _import(w, f"wrong_{problem['key']}_{w.stem}").answer(p)
                    try:
                        sub.write_text(json.dumps({"fields": answers.form_values(got, specs)}))
                        verdict = _judge_answer(problem, sub, v)["verdict"]
                    except (KeyError, ValueError, TypeError):
                        verdict = "WA"  # a value the form could not even hold
                    if verdict == "AC":
                        passed[w.name].append(v)
            except Exception as e:  # noqa: BLE001
                print(f"{name}: ERROR on variant {v}: {type(e).__name__}: {e}")
                return False
    n = len(indices)
    parts = [f"ref AC on {n} variant{'s' if n > 1 else ''}" if indices != [None] else "ref AC"]
    ok = True
    for w, vs in passed.items():
        parts.append(f"{w} WA" + (f" (expected WA; AC on variants {vs[:8]})" if vs else ""))
        ok &= not vs
    print(f"{name}: " + ", ".join(parts))
    return ok


def _score_text(res: dict) -> str:
    return f" {res['score']['score']:.0%}/{res['score']['need']:.0%}" if "score" in res else ""


def build_envs(prune: bool) -> int:
    """Build the environment of every checkpoint this machine can judge; the Pi never builds
    a GPU problem's environment (gigabytes of CUDA libraries on its SD card)."""
    keys = set()
    for slug in [p["slug"] for p in list_problems()]:
        for k in range(max(1, len(checkpoint_dirs(slug)))):
            p = load_problem(slug, checkpoint=k)
            if not runnable_here(p) or p["kind"] in ("text", "answer"):
                print(f"{p['key']}: skipped ({'no environment: ' + p['kind'] + ' checkpoints run no submitted code' if p['kind'] in ('text', 'answer') else 'needs ' + ', '.join(p['needs'])})")
                continue
            try:
                python = envs.python_for(p)
            except envs.EnvError as e:
                print(f"{p['key']}: {e}", file=sys.stderr)
                return 1
            keys.add(envs.key_of(python))
            print(f"{p['key']}: numpy{''.join(', ' + g for g in p['libraries'])}")
    if prune:
        for name in envs.prune(keys):
            print(f"removed {name}")
    return 0


def main(argv: list[str]) -> int:
    if argv and argv[0] in ("run", "verify", "envs", "samples"):
        try:
            import numpy  # noqa: F401
        except ImportError:
            print(f"numpy is not installed for {sys.executable}. Run `uv sync` at the repository root.", file=sys.stderr)
            return 3
    if not argv or argv[0] not in ("list", "run", "verify", "envs", "samples", "catalog", "coverage", "page", "answer-ref", "lock"):
        print(__doc__)
        return 2
    if argv[0] == "list":
        print(json.dumps(list_problems(), ensure_ascii=False))
        return 0
    if argv[0] == "catalog":
        print(catalog.catalog(list_problems()))
        return 0
    if argv[0] == "coverage":
        print(catalog.coverage(list_problems(), SYLLABUS))
        return 0
    if argv[0] == "envs":
        return build_envs("--prune" in argv)
    if argv[0] == "lock":
        for slug in argv[1:]:
            print(f"{slug}: {templates.write_lock(PROBLEMS / slug)} variants locked")
        return 0
    checkpoint = int(argv[argv.index("--checkpoint") + 1]) if "--checkpoint" in argv else 0
    variant = int(argv[argv.index("--variant") + 1]) if "--variant" in argv else None
    if argv[0] == "page":
        print(json.dumps(page(argv[1], variant), ensure_ascii=False))
        return 0
    if argv[0] == "answer-ref":  # for end-to-end tests: ref.py's values as the form would send them
        problem = load_problem(argv[1], checkpoint=checkpoint)
        expected, specs = answer_page(problem, variant_params(problem, variant))
        print(json.dumps({"fields": answers.form_values(expected, specs)}))
        return 0
    if argv[0] == "samples":
        print(json.dumps(samples(argv[1], checkpoint)))
        return 0
    if argv[0] == "run":
        artifacts = Path(argv[argv.index("--artifacts") + 1]).resolve() if "--artifacts" in argv else None
        try:
            print(json.dumps(judge(argv[1], Path(argv[2]).resolve(), artifacts, checkpoint, variant)))
        except (envs.EnvError, ValueError) as e:
            print(json.dumps({"verdict": "JUDGE_ERROR", "detail": str(e)}))
        return 0
    return 0 if verify(argv[1:]) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
