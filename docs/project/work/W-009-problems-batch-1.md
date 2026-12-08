---
id: W-009
kind: work
title: Problem batch 1 (12 problems from the coverage gaps)
summary: Twelve new problems over untouched skills, written by Fable 5.2 composers and checked by Opus 5.5 reviewers (M-007), so the owner has a stock to practise on.
level: tech
status: active
links: [M-007, F-003, D-013]
updated: 2026-12-08
---

**Goal**: the owner asked for many more problems to practise on. Branch `claude/problems-batch-1`.

**Pick** (slug, tier, rating, skills):
- `canny-edges` t1 1700: canny
- `distance-transform` t1 1800: distance-transform
- `ncc-matching` t1 1500: ncc
- `kmeans-colors` t1 1200: kmeans
- `convex-hull` t1 1300: convex-hull
- `average-precision` t1 1500: average-precision
- `undistort-points` t1 1500: lens-distortion
- `lucas-kanade` t1 1600: optical-flow
- `fundamental-matrix` t1 1700: epipolar-geometry
- `stereo-disparity` t2 1500: stereo-disparity
- `mlp-backprop` t3 1500: backprop (numpy, CPU)
- `conv-backward` t1 1700: conv-layer

The shared brief is in the scratchpad (`batch/COMMON.md`), so it is gone after a reboot; the list above is what matters.

**Steps**: composers in parallel; a reviewer per problem; fixes; a sequential verify on a quiet machine (the composers ran under load); the dev web check; commit; ask before the PR.

**Reviewed, fixed and committed** (quiet verify of the whole bank passes; all eight checked through the dev web with `web/scripts/e2e-problems.mjs`): `fundamental-matrix`, `convex-hull`, `lucas-kanade`, `stereo-disparity`, `ncc-matching`, `canny-edges`, `conv-backward`, `undistort-points`.

**Fable's weekly limit is nearly used up (98%, 2026-11-27).** The owner's rule: a composer cut off by the limit leaves its folder as it is; it resumes after the weekly reset. From now on:
- no new Fable agent;
- reviewer findings are applied by the orchestrator (Opus) rather than sent back to the composers;
- only complete, reviewed problems get committed; unfinished folders stay uncommitted and are listed here.

**Rule since 2026-11-27**: at most 3 agents at once, and reviewers one at a time (PROJECT.md). The 12 composers of this batch were started before it.

**Cut off by the Fable limit** (resets 2026-11-30 06:00, Asia/Ho_Chi_Minh): `mlp-backprop` (no `problem.md` yet), `distance-transform`, `average-precision`, `kmeans-colors` (no `problem.md` yet). No composer is running now.

**Resume after a cut-off**: in the session that started them, send each cut-off composer a message to continue. The ids: `mlp-backprop` a134064dfd964bfa4, `distance-transform` a7ac4989cc1318973, `average-precision` a7c8b09e120e58958, `kmeans-colors` ad872bbd0efafead0. A reboot on 2026-11-27 wiped the scratchpad, including the shared briefs (COMMON.md, REVIEW.md); the composers keep their own context. Otherwise, for each unfinished slug, read its folder and the brief in this item, then start one composer (Fable 5.2, high) to finish it, with at most 3 agents running at once.

**Note**: the owner meant new problems for v2 (tiers 3–4); this batch is mostly tier 1, kept as gap-filling and a bridge (W-005).

**2026-12-08**: PR #23 merged the eight finished problems. Branch `claude/problems-batch-1-rest`. The old composers could not be resumed: they belonged to an earlier session. New composers (Fable 5.2, high) finish `mlp-backprop`, `distance-transform` and `average-precision` from their folders; `kmeans-colors` follows when a slot frees (at most 3 agents). Then one reviewer at a time.

**2026-12-08, later**: the three new composers were lost when the Claude Code process exited, before writing much (one file each in `average-precision` and `distance-transform`). Paused: the owner now wants Claude to work mainly with them, and problem ideas to go through an ideas agent and the owner first (PROJECT.md). The four folders stay uncommitted.

**2026-12-08, resumed** at the owner's request: three fresh composers finish `mlp-backprop`, `distance-transform` and `average-precision` (the lost ones could not be resumed). `kmeans-colors` waits.

**Progress**: `average-precision` composed (verify passes), under review; `mlp-backprop` composed (ref 99% against a 95% bar), waiting for review (one reviewer at a time); `distance-transform` composed (a tuned O(H²·W) numpy column scan also passes; for the reviewer to weigh), waiting for review.
