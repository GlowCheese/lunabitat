---
id: W-012
kind: work
title: v3 phase 1 (D-019): skill graph, number and matrix answers, variants, first linear-algebra blocks
summary: The first round of D-019 A, which goes end to end on a small subject. It covers the skill graph with prerequisites and blocks, the number and matrix answer kinds, variants, and linear-algebra blocks 1–3 with their problems and gates.
level: tech
status: active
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

**Next**: step 3 (answer kinds) and step 4 (variants). In parallel, the ideas agent for blocks 1–3.

**Traps**: skill ids are global, so moving a skill to another file breaks no problem. A gate is an ordinary multi-step problem until the roadmap page exists (phase 2).
