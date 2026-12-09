---
id: W-005
kind: work
title: Prepare v2 (tiers 3–4)
summary: v2 started; D-009 to D-014 accepted; worker, multi-step format and catalog done; six tier-3 problems on main; next are the AI grader (D-012) and more tier-3/4 problems.
level: tech
status: active
links: [v2, D-009, D-010, D-011, D-012, D-013]
updated: 2026-12-09
---

**Done**: v1 released, v2 active, F-005 deferred, F-007/8/9 shipped. D-009 A: backups and quiet logs (`deploy/backup/`, `deploy/pi-quiet-logs.sh`, M-004), merged in #12; the owner still runs the setup (sudo).

D-014 A (a multi-step problem done as one attempt of pages) is built on branch `claude/first-tier3` together with linear-to-cnn rewritten for it (M-006). The owner tests it on the desktop's dev web, then the branch goes to a PR.

**Next, in order**:
1. D-010 worker: done (#15, #16). Desktop (gpu) and laptop (CPU, waits 2 s) judge production, the Pi waits 5 s; M-005 describes it.
2. D-011 format (branch `claude/checkpoints`): judge and web done, M-006 written. Tested with a fixture problem (code, predictions, needs gpu, time budget) and with the worker through a local PostgreSQL. After merge, the owner re-runs `deploy/install-service.sh` on the Pi (BODY_SIZE_LIMIT for uploads). Next: the first tier-3 problem. Design:
   - A checkpoint is a sub-folder `problems/<slug>/checkpoints/NN-<name>/`. Each holds the same files a problem has today (statement part, gen/ref/check, optional visual.py), plus a `kind:` (code, predictions; later model, notebook, interactive, text).
   - A problem without checkpoints is one checkpoint, so the 42 current problems stay valid.
   - Submissions get a `checkpoint` column; `judge.py run --checkpoint N`.
   - The web shows a checkpoint's statement and files only after the previous one is AC.
   - Tier-3 `code` kind = today's judge with `libraries: [torch]`, `needs: [gpu]`, an absolute time budget instead of the reference factor, and a metric threshold set below the reference's worst of 3 seeds.
   - `predictions` = an uploaded .npy checked against hidden labels; it runs on any machine.
   - `judge.py envs` and `verify` skip problems whose `needs` this machine lacks, so the Pi never builds a torch environment and CI skips GPU problems. GPU problems are verified on the desktop (`LUNABITAT_WORKER_CAPS=gpu uv run judge/judge.py verify <slug>`).
   - The `torch` group (cu132 wheels, the driver's CUDA 13.2) is locked; environments are built with `uv sync`, which knows PyTorch's index.
3. D-012 AI grader: an OpenAI-compatible client, RouteAPI first, OpenRouter on error. Keys, base URL and spend cap go in `.env` placeholders. Rubric checks run in verify.
4. **What the owner wants from new problems now (2026-11-27): tiers 3–4, for v2.** Tiers 1–2 are already dense and the owner practises them daily; batch 1 (W-009) went mostly to tier 1, which the owner accepted as gap-filling and a bridge to tier 3. After the Fable reset, finish W-009's four cut-off problems, then compose tier 3–4 problems (`learning`, `cnn`, `dense`, `deploy`, `real-data` topics), as AUTHORING step 1 already says.
   Tier-3 problems on main (2026-12-09): `linear-to-cnn`, then batch 2 (#27, #28): `keypoint-heatmaps`, `unet-segmentation`, `grid-detector`, `batchnorm-deep-net`, `transfer-learning`; batch 1 is finished too (60 problems). More come from the coverage gaps of the `learning`, `cnn`, `dense` and `deploy` topics, through the ideas step of M-007 (a Fable ideas agent proposes, the owner picks). Tier 4 waits for the owner's photos (F-004).

**RouteAPI** (docs: https://www.routeapi.ai/docs/en/quick-start/):
- OpenAI-compatible at `https://api.routeapi.ai/v1`, with a Bearer token.
- Fall back to OpenRouter on 403 (balance or quota), 429, 502/503 and timeouts.
- On 401, also fall back, and log it as a config error.
- Model ids differ per provider (`gpt-5.5` vs `openai/gpt-5.5`), so the config maps one grader model to an id per provider.
- The token's quota and model limits are set in the RouteAPI console (owner). The app keeps its own monthly cap too.
- `.env` placeholders: `ROUTEAPI_API_KEY`, `OPENROUTER_API_KEY`, `AI_GRADER_MODEL`, `AI_MONTHLY_BUDGET_USD`.

D-013 A (catalog, coverage, syllabus, composer and reviewer agents) is in place (M-007); new problems follow `problems/AUTHORING.md`. The owner continues in Claude Code on the desktop.

**Traps**:
- The 5060 Ti needs PyTorch built for Blackwell.
- The laptop GPU (Maxwell) gets no PyTorch after 2.14, so the laptop is CPU-only.
- Training is nondeterministic, so thresholds need seed runs.
- AI grading needs a spend cap.
- The web cannot be run in the cloud session (no package installs). Test on the dev machine against `lunabitat_dev` before merging: merging deploys.
