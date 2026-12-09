---
id: W-011
kind: work
title: AI grader for written answers (D-012)
summary: A `text` checkpoint kind graded by an AI model against a public rubric, RouteAPI first and OpenRouter on failure, with a monthly spend cap and verify runs that prove the rubric separates good and bad answers.
level: tech
status: blocked
links: [D-012, D-011, M-001, M-006]
updated: 2026-12-09
---

**Goal**: D-012 A. Owner asked to build it next (2026-12-09).

**Plan**:
1. Judge: `kind: text` (no code runs; implies `needs: [ai]`). Folder holds `rubric.md` (`need:` + numbered criteria `**[points] title**`), `ref.md` (must AC), `wrong/wa_*.md` (must WA). `judge/grader.py`: OpenAI-compatible chat call, RouteAPI then OpenRouter (403/429/5xx/timeout; 401 logged as config error), temperature 0, JSON per criterion (points, comment, quote checked against the answer), usage and cost.
2. Verify: grade ref and each wrong answer 3 times; every run must agree, spread ≤ 20% of the points. Skipped without the `ai` cap, like GPU.
3. Worker: keys reach the judge only for `ai` jobs (no solution code runs there); monthly cap from `ai_usage` (migration 006) before grading; `feedback` column for the criteria.
4. Web: textarea submit, rubric shown, per-criterion result, "Grade again" (resubmits the same text).
5. Test with a mock OpenAI server, then real keys (owner fills `.env`), then propose the first real text checkpoint to the owner.

**Done** (branch `claude/ai-grader`): steps 1–4. Judge `text` kind and `judge/grader.py`; verify with 3 gradings; migration 006 (`feedback`, `ai_usage`) applied to `lunabitat_dev`; worker cap and keys; web textarea, rubric, per-criterion result, Grade again. Tested with a fixture and a mock provider: fallback 503 → OpenRouter, both down → JUDGE_ERROR, budget refusal, the whole attempt through the dev web. M-008 describes it; CPU verify of the bank passes; `pnpm check` clean.

**Waits for the owner**: keys, model ids and budget in `web/.env` (desktop, for verify) and on the Pi with `LUNABITAT_WORKER_CAPS=ai`; then a real-key test. D-015: where the first real text checkpoint goes.

**Traps**: the worker strips `*_KEY` from the judge's env on purpose; keep it that way for code kinds. An answer may contain instructions to the grader: wrap it, tell the model to ignore them, and check quotes.
