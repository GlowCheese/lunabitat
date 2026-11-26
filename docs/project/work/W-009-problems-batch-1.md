---
id: W-009
kind: work
title: Problem batch 1 (12 problems from the coverage gaps)
summary: Twelve new problems over untouched skills, written by Fable 5.2 composers and checked by Opus 5.5 reviewers (M-007), so the owner has a stock to practise on.
level: tech
status: active
links: [M-007, F-003, D-013]
updated: 2026-11-27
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

**Done** (composed, verify passes under load): `lucas-kanade`, `fundamental-matrix`, `convex-hull`, `stereo-disparity` (reviewers running), `ncc-matching`, `conv-backward` (waiting for a grouped review).

**Still composing**: `canny-edges`, `distance-transform`, `kmeans-colors`, `average-precision`, `undistort-points`, `mlp-backprop`.

**Fable's weekly limit is nearly used up (98%, 2026-11-27).** The owner's rule: a composer cut off by the limit leaves its folder as it is; it resumes after the weekly reset. From now on:
- no new Fable agent;
- reviewer findings are applied by the orchestrator (Opus) rather than sent back to the composers;
- only complete, reviewed problems get committed; unfinished folders stay uncommitted and are listed here.

**Rule since 2026-11-27**: at most 3 agents at once (PROJECT.md). The 12 composers of this batch were started before it.

**Resume after a cut-off**: for each unfinished slug, read its folder and the brief in this item, then start one composer (Fable 5.2, high) to finish it, with at most 3 agents running at once.
