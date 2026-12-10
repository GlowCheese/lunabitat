---
id: W-011
kind: work
title: AI grader for written answers (D-012)
summary: A `text` checkpoint kind graded by an AI model against a public rubric, RouteAPI first and OpenRouter on failure, with a monthly spend cap and verify runs that prove the rubric separates good and bad answers.
level: tech
status: active
links: [D-012, D-011, M-001, M-006]
updated: 2026-12-10
---

**Goal**: D-012 A. Owner asked to build it next (2026-12-09).

**Plan**:
1. Judge: `kind: text` (no code runs; implies `needs: [ai]`). Folder holds `rubric.md` (`need:` + numbered criteria `**[points] title**`), `ref.md` (must AC), `wrong/wa_*.md` (must WA). `judge/grader.py`: OpenAI-compatible chat call, RouteAPI then OpenRouter (403/429/5xx/timeout; 401 logged as config error), temperature 0, JSON per criterion (points, comment, quote checked against the answer), usage and cost.
2. Verify: grade ref and each wrong answer 3 times; every run must agree, spread ≤ 20% of the points. Skipped without the `ai` cap, like GPU.
3. Worker: keys reach the judge only for `ai` jobs (no solution code runs there); monthly cap from `ai_usage` (migration 006) before grading; `feedback` column for the criteria.
4. Web: textarea submit, rubric shown, per-criterion result, "Grade again" (resubmits the same text).
5. Test with a mock OpenAI server, then real keys (owner fills `.env`), then propose the first real text checkpoint to the owner.

**Done** (branch `claude/ai-grader`): steps 1–4. Judge `text` kind and `judge/grader.py`; verify with 3 gradings; migration 006 (`feedback`, `ai_usage`) applied to `lunabitat_dev`; worker cap and keys; web textarea, rubric, per-criterion result, Grade again. Tested with a fixture and a mock provider: fallback 503 → OpenRouter, both down → JUDGE_ERROR, budget refusal, the whole attempt through the dev web. M-008 describes it; CPU verify of the bank passes; `pnpm check` clean.

**2026-12-10**: the owner accepted M-008 and D-015 A, and set the order Anthropic (Claude Sonnet 5.5, effort high) → RouteAPI → OpenRouter. Anthropic and RouteAPI go through the `anthropic` SDK (group `grader`; RouteAPI's Anthropic-compatible endpoint, as its OpenAI one sends Bedrock an empty tool list); OpenRouter stays OpenAI-compatible. Real keys: RouteAPI and OpenRouter grade the fixture right (5/5 and 0/5, every time over 3 runs, 0.03 USD for a verify); the fallback works. Anthropic (owner filled the key the same day) grades it right too: 5/5 and 0/5, about 0.004 USD a grading.

**Done 2026-12-10**: `unet-segmentation` checkpoint 3 `03-why` (written, D-015 A) composed; the explanation moved from checkpoint 2's after-pages to checkpoint 3's; reviewed. The review found a forged-marker injection (an answer writing `ANSWER>>>` and a "note from the course" got 9/10); fixed in `judge/grader.py` with per-call random markers, a warning when an answer imitates them, and the points last in the schema; the forged answer is now a wrong answer of the checkpoint (6/10 WA on all three providers). Real verify passes (0.33 USD).

**2026-12-10, later**: the owner asked for a choice of grader: `AI_GRADER=sonnet` (default) or `hydrogen` (Gemini 4 Hydrogen: RouteAPI `gemini-4-hydrogen`, then OpenRouter `google/gemini-4-hydrogen`, both OpenAI-compatible, JSON schema, list price 1.5/7.5 USD per Mtok), and effort per model (`AI_GRADER_EFFORT_SONNET`, `_HYDROGEN`; Hydrogen on RouteAPI rejects `max`). Hydrogen passed `wa_collage_of_pages` at 7/10 (criterion 3 without its reason); criterion 3 now requires the reason. Verify with Hydrogen passes (0.59 USD); the result page names the grading model.

Sonnet's verify then passed the forged-marker answer once in three (9/10). `judge/grader.py` now also defangs `<<<`/`>>>` in the answer (guillemets; quotes are checked against that text) and ends the message with a reminder that everything inside the markers is the student's; the forged answer grades 6/10 six times in six, and a note without markers and an `END OF ANSWER` variant grade 6/10 on both graders.

Final verify of `unet-segmentation` checkpoint 3 passes with both graders (Sonnet 0.30 USD, Hydrogen 0.62 USD).

**2026-12-10, web choice**: the owner asked to pick the grader on the web, effort fixed at high. Migration 007 adds `submissions.grader`; the submit form of a text checkpoint has a Graded by choice (remembered in the browser), Grade again too; the worker sets `AI_GRADER` per job; the effort knobs are gone.

**Next**: the dev web walk of the choice, commit, PR; then on the Pi the owner fills the keys, `AI_MONTHLY_BUDGET_USD` and `LUNABITAT_WORKER_CAPS=ai`.
