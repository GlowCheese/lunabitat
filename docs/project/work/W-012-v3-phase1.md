---
id: W-012
kind: work
title: v3 phase 1 (D-019): skill graph, number and matrix answers, variants, first linear-algebra blocks
summary: The first round of D-019 A, which goes end to end on a small subject. It covers the skill graph with prerequisites and blocks, the number and matrix answer kinds, variants, and linear-algebra blocks 1–3 with their problems and gates.
level: tech
status: blocked
links: [D-019, D-016, F-010, F-011, D-018, R-001]
updated: 2026-12-10
---
**Goal**: phase 1 of D-019 A. Design sketch in R-001.

**Plan**:
1. Draft the linear-algebra skill map (`problems/syllabus/linalg.md`, 8 blocks, 33 skills) for the owner's review.
2. Syllabus format: one file per subject under `problems/syllabus/`, with the CV topics moved to `cv.md`. Add `· after:` on skills and `goal:`/`read:`/`gate:` on blocks. `judge/catalog.py` parses it, and verify checks the ids and that the graph has no cycles. Move `least-squares`, `svd-least-squares` and `pca` into linalg, and add the CV `after:` links. Update the references in `SYLLABUS.md`, AUTHORING, CLAUDE.md and M-007.
3. Judge and web: the `number` and `matrix` kinds (tolerances, `up_to: scale|sign`); `expression` waits for the first problem that needs it (D-018 A).
4. Variants (F-011): `variants.py`, statement templates, a pool of 30 checked by verify, and the variant stored on each attempt.
5. Problems for blocks 1–3 (vectors, linear-maps, linear-systems): practice problems and one gate each, through M-007.
6. Walk them on the dev web, then PRs.

**Done**: step 1, approved by the owner (2026-12-10). Step 2: `problems/syllabus/cv.md` and `linalg.md`. `judge/catalog.py` parses prerequisites, blocks and gates, and verify checks ids, cycles, gates, and `subject:` against `tier:`. The web shows the subject where a CV problem shows its tier.

Steps 3 and 4: the judge (`judge/answers.py`, `judge/templates.py`, the `page` and `answer-ref` commands) and the web (migration 008 `variant` on attempts and submissions, the answer form with a browser draft, per-field results). Tested on a fixture with 5 variants: verify, the dev web walk (`e2e-attempt-refs.mjs` types ref's values), and the browser. The ideas agent proposed 11 practice problems and 3 gates for blocks 1–3.

The owner picked all 15 ideas (2026-12-10):
- **vectors**: mix-two-colours 800, descriptor-angles 900, split-along-a-line 1000, cross-product-lines 1200, gate vectors-gate 1200.
- **linear-maps**: columns-of-a-matrix 800, build-a-transform 1000, rows-and-transposes 1100, rotate-about-centre 1200, gate linear-maps-gate 1200.
- **linear-systems**: eliminate-by-hand 1000, area-scale-and-inverse 1200, count-the-solutions 1300 (span), lu-partial-pivoting 1400 (code), gate linear-systems-gate 1300.

All are answer checkpoints with variants, except the LU one.

Free-shape fields no longer show the expected shape in a wrong answer's hint. Judge additions met while composing: LaTeX strings inside `tex`, `make(rng, index)`, parameters and `variants.py` kept per process, and `variants.lock` (`judge.py lock`), which verify checks so released variants never change under attempts.

Composed, reviewed (Opus) and walked on the dev web: `mix-two-colours`, `descriptor-angles`, `split-along-a-line`, `cross-product-lines` (block `vectors`) and `columns-of-a-matrix` (block `linear-maps`). The review fixes after Fable's limit ran out were applied by the orchestrator.

**Waiting for Fable** (owner, 2026-12-10): a PR for what is done now; the remaining 10 problems wait for Fable, while the owner tries the first five.

**Next**: Fable's limit resets 2026-12-14 06:00. Left: `vectors-gate`, the other four of `linear-maps` (`build-a-transform`, `rows-and-transposes`, `rotate-about-centre`, `linear-maps-gate`) and all five of `linear-systems`. Then the `gate:` lines in `linalg.md`, the bank verify, the dev web walk and a PR. The shared composer brief (rules learnt in review: no guessable fields, rejection rules written out in `variants.py`, `make(rng, index)` to spread modes) lives in the session scratchpad; its rules are now in `problems/AUTHORING.md`.

**Traps**: skill ids are global, so moving a skill to another file breaks no problem. A gate is an ordinary multi-step problem until the roadmap page exists (phase 2).
