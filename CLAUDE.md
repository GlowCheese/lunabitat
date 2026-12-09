# CLAUDE.md

## Project knowledge

Everything about the product (features, mechanisms, decisions, issues, versions, work in progress) lives in `docs/project/`, kept by the `wayfold` skill. At the start of every session, load that skill and run `node ~/.claude/skills/wayfold/check.mjs docs/project --start` (inbox, work in progress, what waits for the owner, open issues); then read items by id (`F-012`, `M-003`, `D-031`, which code comments may also cite) only when the task needs them. Owner-level items are the owner's call: propose, don't decide.

@docs/project/STORY.md
@docs/project/PROJECT.md

## Repo

- `judge/judge.py` — judge CLI (`list`, `run <slug> <file>`, `verify [slug…]`, `catalog`, `coverage`); its docstring is the problem format. Python env is managed with uv (`pyproject.toml`): `uv sync`, then `uv run judge/judge.py verify` after touching any problem.
- `problems/<slug>/` — one folder per problem; statements in English (D-004), formulas in LaTeX (`$…$`, `$$…$$`; KaTeX renders them server-side in `web/src/lib/server/markdown.ts`). Every `problem.md` declares `skills:` from `problems/SYLLABUS.md` and a one-line `gist:` (verify checks). New problems: follow `problems/AUTHORING.md` (composer and reviewer agents, D-013). Optional `visual.py` draws a test, `samples:`/`tables:`/`label_maps:` steer the drawing (README). `libraries: [group]` in the frontmatter allows extra libraries (D-006): groups live in `pyproject.toml`, environments are built by `judge/envs.py`; run `uv lock` after changing a group.
- `web/` — SvelteKit app (adapter-node); `pnpm dev`, `pnpm check`, `pnpm build && node build`. Calls the judge through `LUNABITAT_PYTHON`, else `.venv/bin/python`, else `python3`.
- `web/migrations/*.sql` — schema, applied in order by `pnpm migrate`; never edit an applied file, add a new one. Deploys migrate production only: after merging a migration, run `pnpm migrate` for `lunabitat_dev` too. `pnpm user:create <name>` makes accounts. `DATABASE_URL` lives in `web/.env` (owner fills it): production uses database `lunabitat` on the Pi, the dev machine `lunabitat_dev` on the same server.
- `DEPLOY.md` — production setup and updates. `deploy/` — `update.sh` (pull, install, migrate, build, restart) and `install-service.sh` (systemd unit from `lunabitat.service.in`); `deploy/worker/` makes another machine judge (D-010); `deploy/backup/` backups to the laptop (D-009). Production: Pi5, user `glowo`, `127.0.0.1:9293`, public at `https://lunabitat.glowo.io.vn` via cloudflared (D-007).
- Judging (D-010): `web/src/lib/server/jobs/core.js` is the one worker loop, plain JS; the web runs it in-process on the Pi (`jobs/local.ts`), other machines through `web/scripts/worker.js` (`pnpm worker`). It needs a real PostgreSQL to test (claims, LISTEN/NOTIFY). `.claude/launch.json` `web-dev` runs the dev server with `LUNABITAT_WORKER_CAPS=gpu`, so it judges GPU checkpoints too. `web/scripts/e2e-attempt.mjs` walks a whole attempt at `linear-to-cnn` through the running dev web as the dev test account (`DEV_TEST_USER`/`DEV_TEST_PASSWORD` in `web/.env`, never printed). `web/scripts/e2e-problems.mjs <slug>…` checks one-step problems the same way, and `web/scripts/e2e-attempt-refs.mjs <slug>…` walks any multi-step problem with its references, reading every page.
- `.github/workflows/ci.yml` — CI on every PR (`web`: pnpm check + build; `judge`: verify); on `main`, the `deploy` job runs `deploy/update.sh` on the Pi's self-hosted runner (label `pi5`). CI is the check the cloud session cannot run itself (D-008).
