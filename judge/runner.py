"""Runs one solution over a folder of tests, in its own process.

Usage: python3 -I runner.py <solution.py> <entry> <tests_dir> <n> <out_suffix> <mem_mb>

For each test i it loads <tests_dir>/<i>.npz as keyword arguments, calls <entry>(**args),
saves the result to <tests_dir>/<i>.<out_suffix>.npy and reports one JSON line on the
private channel (the original stdout). The solution's own prints are discarded.
"""

import importlib.util
import json
import os
import resource
import sys
import time
import traceback


def main() -> None:
    solution, entry, tests_dir, n, suffix, mem_mb = sys.argv[1:7]
    n, mem_mb = int(n), int(mem_mb)

    # Private channel: keep the real stdout, send everything else the solution prints to /dev/null.
    channel = os.fdopen(os.dup(1), "w", buffering=1)
    devnull = os.open(os.devnull, os.O_WRONLY)
    os.dup2(devnull, 1)
    sys.stdout = open(os.devnull, "w")

    def report(**kw):
        channel.write(json.dumps(kw) + "\n")
        channel.flush()

    # The memory limit is judged on peak resident memory (reported per test below). The address
    # space cap is only a safety net: virtual size counts reserved-but-unused memory (thread
    # stacks, allocator arenas), so capping it at the limit itself fails innocent solutions.
    if mem_mb > 0:
        try:
            limit = (4 * mem_mb + 1024) * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
        except (ValueError, OSError):
            pass

    import numpy as np

    try:
        spec = importlib.util.spec_from_file_location("solution", solution)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        fn = getattr(module, entry)
    except BaseException:
        report(test=-1, status="error", detail=_tail(traceback.format_exc()))
        return

    for i in range(n):
        with np.load(os.path.join(tests_dir, f"{i}.npz"), allow_pickle=False) as data:
            args = {k: (v.item() if v.ndim == 0 else v) for k, v in data.items()}
        report(test=i, status="start")
        try:
            t0 = time.perf_counter()
            out = fn(**args)
            elapsed = time.perf_counter() - t0
        except BaseException:
            report(test=i, status="error", detail=_tail(traceback.format_exc()))
            return
        try:
            arr = np.asarray(out)
            if arr.dtype == object:
                raise TypeError(f"output is not a numeric array (got {type(out).__name__})")
            np.save(os.path.join(tests_dir, f"{i}.{suffix}.npy"), arr, allow_pickle=False)
        except BaseException:
            report(test=i, status="error", detail=_tail(traceback.format_exc()))
            return
        peak_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # Linux reports KiB
        report(test=i, status="done", time=elapsed, mem=peak_mb)


def _tail(text: str, lines: int = 12) -> str:
    return "\n".join(text.strip().splitlines()[-lines:])


if __name__ == "__main__":
    main()
