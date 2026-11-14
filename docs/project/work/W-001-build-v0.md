---
id: W-001
kind: work
title: Build v0 — judge, first problems, SvelteKit web
summary: First runnable v0: Python judge, a first batch of tier-1 problems verified by reference solutions, and a SvelteKit site to browse, filter and submit.
level: tech
status: active
links: [F-001, F-002, F-003, D-001, D-002, D-003]
updated: 2026-11-14
---
**Goal**: v0 per D-001, F-001, F-002, F-003.

**Plan**
1. `judge/`: Python runner; verdicts AC/WA/TLE/RTE; time limit relative to the reference solution's time on the same machine (works on the Pi5 without calibration).
2. `problems/<slug>/`: `problem.md` (frontmatter + statement), `gen.py` (seeded tests), `ref.py`; `judge/verify.py` requires ref to AC (F-003).
3. `web/`: SvelteKit (adapter-node); list + filters + similar, problem page, submit via form action calling the judge.
4. Grow to 30–50 problems in later sessions.

**Done**: judge (`judge/judge.py`); 8 tier-1 problems verified with wrong solutions (`python3 judge/judge.py verify`); SvelteKit app in `web/` (problemset with filters and random pick, problem page with submit and similar problems, submissions, live verdict page); server modules exercised end to end against the real judge.

Owner ran it locally (2026-11-14): verify all AC, submissions judged AC and WA end to end in the browser.

**Problems**: 30 (25 tier 1, 5 tier 2), all verified with deliberate wrong solutions. Tier 2 uses hidden ground truth (`_` keys in `gen.py`) and percentage thresholds in `check.py`.

**Libraries** (D-006): per-problem allowlist, isolated read-only uv environments in `judge/envs.py`; `count-coins`, `classify-shapes`, `document-corners` allow `opencv`. Tested here only with a simulated install (no network).

**Next**: owner runs `uv lock` and `uv run judge/judge.py verify` (builds the environments); owner tries the new problems; then deploy on the Pi5. Ideas for more tier 2: seven-segment reader, panorama stitching, lane lines.

**Traps**: cloud sessions may have no npm/PyPI access; test through the owner's dev server in the browser.
