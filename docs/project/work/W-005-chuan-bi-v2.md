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
1. D-010 worker. Workers connect to Postgres on the Pi over LAN (a pg_hba entry per machine, the owner adds it). LISTEN/NOTIFY instead of polling. Claim = one `UPDATE … SKIP LOCKED` that sets the worker, a lease and an attempt token. A heartbeat extends the lease; results are accepted only with the current token. Pictures go into a table instead of `data/`, so any machine can write them and pg_dump backs them up. Sample drawing moves to the workers, so the Pi stops caching 1.8 GB of tests on the card.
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
