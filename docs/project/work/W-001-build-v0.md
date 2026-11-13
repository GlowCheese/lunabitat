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

**Next**: owner runs `npm install && npm run dev` (npm was blocked here, so the app has never been built: expect small fixes); grow to 30–50 problems, adding tier 2.

**Traps**: npm is blocked in the cloud session that started this, so `web/` could not be installed or built there; components were checked with the Svelte autofixer only.
