# Authoring problems

How new problems are written (D-013, M-007). The session that talks to the owner orchestrates; a composer agent writes each problem and a separate reviewer agent checks it. The folder format is the docstring of `judge/judge.py`; the skill vocabulary is `problems/SYLLABUS.md`.

## 1. Pick (ideas agent, orchestrator, owner)

Ideas come first and the owner picks (PROJECT.md): an ideas agent (Agent tool, `model: "fable"`, `effort: "high"`) proposes problems for the active version from the coverage map and the catalog, each with the idea the solver should come away with; the orchestrator vets them (duplicates, fit, cost) and reports to the owner, who chooses. Only the chosen ones are composed. The ideas agent and the orchestrator use:

1. `uv run judge/judge.py coverage`: skills with no problem (`-`) or only one, in the tiers of the active version (`docs/project/versions/`), unless the owner asked for something specific.
2. `uv run judge/judge.py catalog`: every problem on one line. Find the 2–3 nearest problems: same skills, `similar:`, same tier and rating band.
3. Decide per problem: slug, tier, rating, target skills (new skills go into SYLLABUS.md first), the one idea the solver should come away with, and what makes it different from the nearest problems.

## 2. Compose (composer agent)

One agent per problem, Agent tool with `model: "fable"`, `effort: "high"`. The brief carries the decisions of step 1, the slugs of the nearest problems, and asks it to read: the `judge/judge.py` docstring, this file, and the nearest problems' folders. It writes `problems/<slug>/`, runs `uv run judge/judge.py verify <slug>` until it passes, and reports the files, the skills, and how each wrong solution fails. At most 3 agents (composers and reviewers together) run at once; more only when the owner agrees (PROJECT.md). Reviewers run one at a time, never two together; a reviewer may take two or three related problems.

House style, from the existing bank:

- **Statement** (English, D-004): a short opening on why the technique matters in real vision; the exact definition (formula, conventions: `x` is the column, borders, rounding, ties); `## Task` with the `solve` signature, on one line (the web reads one line; verify checks), and every constraint gen.py uses; `## Judging` when the check is not exact equality; `## Example` small enough to verify by hand; `## Note` pointing at the efficient idea or the classic pitfall, never at a complete solution.
- **Formulas in LaTeX** (KaTeX renders them on the web): `$…$` inside a sentence, `$$…$$` on lines of their own for a displayed formula, one formula per block. Mathematical symbols, inequalities and constraints are LaTeX too (`$\theta$`, `$\sigma^2$`, `$(-\pi/2, \pi/2]$`, `$1 \le H, W \le 2048$`). Code stays code in backticks: argument and function names as the solver types them, shapes such as `(H, W)`, dtypes, numpy calls, and Python in ```python blocks. A literal dollar sign is `\$`. `problems/blob-moments/problem.md` is the model.
- **Frontmatter**: `title`, `tier`, `rating` (800–1600 so far; harder than the nearest problems only if it really is), `tags` (coarse, the web's filter), `similar`, `skills`, `gist` (one line, what is computed, no ` #`), `composer` (the composer's model, e.g. `Fable 5.2`), plus `libraries`, `needs`, `samples`, `tolerance` as needed. The orchestrator adds `reviewer` (the reviewer's model, e.g. `Opus 5.5`) once the review's findings are applied; the problem page shows both.
- **Tests** (gen.py, seeded): hand-made edge cases first (1×1, borders, ties, empty, extremes), then random ones growing to the largest size the constraints allow. When efficiency is part of the point, the largest tests make the naive method TLE; otherwise keep them small enough to judge quickly on the Pi.
- **wrong/**: one file per classic mistake, named by the verdict it must get (`wa_flipped_kernel.py`, `tle_python_loops.py`). Each must fail on its own mistake, not by accident. It must also fail on every machine: CI's runner, the Pi and the desktop differ in how numpy compares with plain Python, so a `tle_` file needs a wide margin over the limit on the desktop (a 2× margin failed on CI), and an `mle_` file must not rely on numpy keeping a temporary it may reuse in place (keep the big arrays in variables).
- **Tier 2**: synthetic photos with the nuisances real images have (uneven light, noise, distractors), judged by accuracy over a batch; a `visual.py` when a picture explains a failure.
- **Tier 3** (D-011): checkpoints, `needs: [gpu]`, `time_budget`, and a metric threshold below the reference's worst of 3 seeds; GPU problems are verified on the desktop.
- **Multi-step texts** (D-014): `problem.md` is an overview (context, goal, what each checkpoint asks for) that gives away nothing a later checkpoint reveals, checkpoint titles included, since the overview lists them. Each `checkpoint.md` is the brief its pages open with (the samples show on its first page); `after.md` is what the solver reads once the checkpoint is AC: what the result means, and the lead-in to the next one. Split long pages with a `<!-- page -->` line.
- **Written answers** (`kind: text`, D-012): the checkpoint asks a question whose answer is prose (why a design works, what a failure shows). Its folder holds `rubric.md` (`need:` in the frontmatter, then numbered criteria `1. **[points] Title.** what earns the points`), `ref.md` (a good answer, must AC) and `wrong/wa_*.md` (plausible weak answers, each missing something the rubric asks for, must WA). Criteria name observable content, not style, so two gradings agree; the rubric is shown on the submit page, so it gives away the expected points, not the answer's wording. Verify calls the AI provider three times per answer (`LUNABITAT_WORKER_CAPS=ai uv run --env-file web/.env judge/judge.py verify <slug>`) and fails when a grading disagrees or the points spread by more than a fifth.

## 3. Review (reviewer agent)

A fresh agent, Agent tool with `model: "opus"`, `effort: "high"`, given the slug and this checklist. It reads and runs but does not edit, and reports findings by severity with the file and line.

- **Duplicate**: compare with the catalog lines that share a skill and with the nearest problems. The new problem must train something they do not: a new skill, or a clearly harder use of one.
- **Answer leaks**: hidden data (`_` keys, predictions labels) unreachable from the solution and absent from `inputs.npz`; samples and examples that do not hand over the answer to the hidden tests; a Note that hints without giving the algorithm in code; no shortcut that passes without the skill (a constant output, the answer recoverable from input order, dtype or seed).
- **Statement against code**: every formula and convention matches ref.py; constraints match gen.py; the example's output is what ref.py returns (run it).
- **Tests**: edge cases present; each wrong solution fails for its named reason; time limits separate the intended method from the naive one only where intended; thresholds of scored problems leave the reference a margin and reject the wrong solutions.
- **Fit**: tier and rating in line with the nearest problems; skills accurate and from the syllabus; gist one true line; the statement serves the axis in `docs/project/STORY.md`.

## 4. Land (orchestrator)

Send the findings back to the composer (SendMessage) or fix small ones directly; review again after substantial changes. Then `uv run judge/judge.py verify` over the whole bank. Verify exercises the judge only, so also open the problem in the web: the dev server (`.claude/launch.json`, `web-dev`) against `lunabitat_dev` after `pnpm migrate`, with every checkpoint's page drawn and `ref.py` submitted to each through the page. For one-step problems `web/scripts/e2e-problems.mjs <slug>…` does it: page and samples, `ref.py` AC, the first wrong solution failing. For multi-step problems `web/scripts/e2e-attempt-refs.mjs <slug>…` does it: an attempt with each checkpoint's `ref.py`, ending Accepted, then every page opened and checked for formulas that did not render. Then commit the problems.
