---
id: R-001
kind: reference
title: v3 technical sketch (skill graph, variants, memory, answer kinds)
summary: How the v3 proposals (D-016 to D-019, F-010, F-011) could be built on today's judge and web; the owner picked every recommended option (2026-12-10); a starting point, revised as v3 is built.
level: tech
links: [D-016, D-017, D-018, D-019, F-010, F-011]
updated: 2026-12-10
---
Written while proposing v3 (2026-12-10); the owner then picked the recommended option everywhere. A starting point: revise it as each phase of D-019 is built.

## Skill graph and roadmaps (D-016, F-010)

- `problems/SYLLABUS.md` grows into one file per subject (`cv`, `linalg`, `calculus`, `probability`, `statistics`, `signals`, `ml`). Each skill line gains its prerequisites, e.g. `- svd: … · after: eigen-decomposition, orthogonality`. Cross-subject links are what tie math to CV (`homography-dlt` after `svd`, `least-squares`).
- A block is a heading that groups 3–6 skills and carries a one-line goal, a few external reading links, and the slug of its gate problem. A roadmap is a target block; the page shows the closure of its prerequisites, layered by depth.
- `judge/catalog.py` parses it all. `verify` checks that the graph is acyclic, that every id exists, and that every block has a gate.
- Tiers stay on CV problems. Other subjects use `rating` and their place in the graph.

## Variants (F-011)

- An optional `variants.py` per problem or checkpoint: `make(rng, index) -> params`. Statement parts become templates over `params` (a small Jinja2 subset rendered by the judge, never by the web). The same params reach `gen`, `ref` and `check`.
- Ways a variant can differ: numbers, which quantity is given and which is asked, the order or subset of sub-questions, and the number of checkpoints (`stage`: scaffolded first, merged later, so later reviews have fewer scaffolding steps).
- The pool is K = 30 by default. `judge.py prepare` renders it into the data cache. `verify` runs the reference and every wrong solution on all K, and fails if any variant is degenerate or any wrong solution passes one. CI may sample the pool on PRs and run it in full on `main`.
- Attempts store a `variant` index. Selection: a variant never seen first, otherwise the one seen longest ago.

## Memory (D-017, F-005)

- Review events are derived, not stored. Each graded attempt or submission yields, for each skill of the problem: a timestamp and a grade. The grades are 1 (final WA, or abandoned), 2 (AC after WA, or slow), and 3 (AC on the first submission). Repeating a variant the learner has already seen counts with a lower weight.
- FSRS-6 state (difficulty, stability) per skill, replayed from events with the default parameters. Desired retention is 0.9. Parameters are refit with the FSRS optimizer once a few hundred events exist. Because the state is a replay, changing the parameters needs no migration.
- Implicit credit, after Math Academy's FIRe: a review of skill s also gives a partial review to s's prerequisites, weight 0.5 per level (to tune). Failures only touch the skills the problem lists.
- The Today page gets the due skills (R < 0.9). It picks reviews greedily, preferring the problem whose skills cover the most due ones. It caps reviews per day and adds the next problem of the active roadmap block. Without a database table it is computed on read, which is cheap for one user. Add a cache only if it gets slow.

## Answer kinds and interaction (D-018)

- `number`: named fields, each with abs/rel tolerance and the precision shown to the learner. `matrix`: shape + tolerance. An `up_to: scale | sign` option covers homographies and eigenvectors. `choice`: concept checks only. `expression`: parsed with a restricted grammar in the judge (`sympy` in the judge's own dependency group, never a solution environment). Equivalence is `simplify(a - b) == 0`, with a numeric check at random points of a declared domain as the fallback. The web previews it with KaTeX as the learner types.
- Every checkpoint declares `goal:` and a threshold (the kind's default or `need:`). `verify` fails a page without them. Results name what was wrong.
- Widgets are a fixed set of Svelte components fed by JSON that the generator writes: a slider plot (precomputed curves per slider stop, or a whitelisted expression evaluated client-side), a sampler with a budget (each draw is a server call counted per attempt), a signal viewer and an image viewer. There is no per-problem JavaScript.
- Chained pages: a checkpoint with `uses: previous` is rendered at attempt time. The web calls `judge.py render <slug> <checkpoint> --variant k --previous answers.json`, and the checker gets the same inputs. `verify` runs it on the reference's answers and on perturbed ones.
