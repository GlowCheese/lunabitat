---
id: W-005
kind: work
title: Prepare v2 (tiers 3–4)
summary: v2 started; D-009, D-010, D-011, D-012 accepted; next is the worker (D-010) and the multi-step problem format (D-011).
level: tech
status: active
links: [v2, D-009, D-010, D-011, D-012]
updated: 2026-11-26
---

**Done**: v1 released, v2 active, F-005 deferred, F-007/8/9 shipped. D-009 A: backups and quiet logs (`deploy/backup/`, `deploy/pi-quiet-logs.sh`, M-004), merged in #12; the owner still runs the setup (sudo).

**Next, in order**:
1. D-010 worker (branch `claude/workers`): code, migration 003, deploy/worker, DEPLOY.md, M-005 written; SQL and the worker loop tested against a local PostgreSQL 16 with a shim driver (claims, fencing, requeue on stop, no secrets in the solution's env). The owner tested it on the desktop against `lunabitat_dev` (2026-11-26): the worker judges inside the sandbox. Fixed along the way: hard links across mounts (EXDEV) and fetching from a private repo (deploy key). After merge: run create-role on `lunabitat` for each machine, point its `.env` at `lunabitat`, set FOLLOW=1, add its deploy key. Plan was:
   - Migration 003: `workers`, `submission_files`, claim columns, a `needs` column, a `settings` row with the deployed commit, and an insert trigger that NOTIFYs.
   - One worker core in `web/src/lib/server/jobs/core.js`, plain JS so `web/scripts/worker.js` runs it without a build. The web runs it in-process on the Pi with a delay.
   - Claim checks: commit matches the Pi's, caps cover `needs`, load is low unless gpu. Lease of 60 s, heartbeat every 10 s, fencing by an attempt id. On SIGTERM, release the claim.
   - Solutions get an env without DATABASE_URL.
   - The worker checkout is separate from the dev checkout and follows the Pi's commit by itself.
   - systemd unit runs as the owner with ProtectHome=tmpfs + binds, Nice, CPUWeight, MemoryMax.
   - Phase 2: sample drawing as jobs.
2. D-011 format: a problem is a list of checkpoints, each with a submission kind and a grader. Passing one unlocks the next, with its own statement and data. A job is one (submission, checkpoint). Start with only the kinds the first tier-3 problem needs.
3. D-012 AI grader: an OpenAI-compatible client, RouteAPI first, OpenRouter on error. Keys, base URL and spend cap go in `.env` placeholders. Rubric checks run in verify.
4. First tier-3 problems with PyTorch (cu13 wheels for sm_120).

**RouteAPI** (docs: https://www.routeapi.ai/docs/en/quick-start/):
- OpenAI-compatible at `https://api.routeapi.ai/v1`, with a Bearer token.
- Fall back to OpenRouter on 403 (balance or quota), 429, 502/503 and timeouts.
- On 401, also fall back, and log it as a config error.
- Model ids differ per provider (`gpt-5.5` vs `openai/gpt-5.5`), so the config maps one grader model to an id per provider.
- The token's quota and model limits are set in the RouteAPI console (owner). The app keeps its own monthly cap too.
- `.env` placeholders: `ROUTEAPI_API_KEY`, `OPENROUTER_API_KEY`, `AI_GRADER_MODEL`, `AI_MONTHLY_BUDGET_USD`.

**Traps**:
- The 5060 Ti needs PyTorch built for Blackwell.
- The laptop GPU (Maxwell) gets no PyTorch after 2.14, so the laptop is CPU-only.
- Training is nondeterministic, so thresholds need seed runs.
- AI grading needs a spend cap.
- The web cannot be run in the cloud session (no package installs). Test on the dev machine against `lunabitat_dev` before merging: merging deploys.
