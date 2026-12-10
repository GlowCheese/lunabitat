# Lunabitat

A Codeforces-style practice judge for computer vision. Problems live in `problems/`, the judge in `judge/`, the web app in `web/` (SvelteKit).

## Run it

Needs [uv](https://docs.astral.sh/uv/) (Python 3.10+), Node 20+ and [pnpm](https://pnpm.io).

```sh
uv sync                                 # creates .venv; the web app picks it up by itself
uv run judge/judge.py verify            # every reference solution must AC
cd web
pnpm install
cp .env.example .env                    # fill in DATABASE_URL (PostgreSQL)
pnpm migrate                            # create or update the tables
pnpm user:create <name>                 # no sign-up page: accounts come from here
pnpm dev                                # http://localhost:5173
```

`pnpm user:create` on an existing name resets its password and signs out its sessions.

## Configuration

Environment variables of the web app (in `web/.env` or the service environment):

| Variable | Default | Meaning |
| --- | --- | --- |
| `LUNABITAT_ROOT` | `..` (from `web/`) | Folder holding `judge/` and `problems/` |
| `DATABASE_URL` | — (required) | PostgreSQL connection string |
| `CF_ACCESS_TEAM_DOMAIN`, `CF_ACCESS_AUD` | empty (check off) | Cloudflare Access verification, production only (DEPLOY.md) |
| `LUNABITAT_ISOLATE` | `1` | `0` runs solutions with the judge's own Python, without per-problem environments |
| `LUNABITAT_PYTHON` | `<root>/.venv/bin/python` if it exists, else `python3` | Python that runs the judge (needs numpy) |
| `LUNABITAT_DATA` | `<root>/data` | Pictures of submissions judged before D-010 (`visuals/<id>/`); newer ones are in the database |
| `LUNABITAT_WORKER` | on | `off`: this web app judges nothing itself, only the judging machines do (D-010) |
| `LUNABITAT_WORKER_NAME` | host name | Name of this machine in the web app |
| `LUNABITAT_WORKER_CAPS` | empty | What this machine offers to problems' `needs:`, comma-separated, e.g. `gpu` |
| `LUNABITAT_WORKER_DELAY` | `5` | Seconds the web app's own judge waits, so a faster judging machine takes the submission first |

## Deploy

Production runs on a Raspberry Pi behind a Cloudflare Tunnel and Cloudflare Access: see [DEPLOY.md](DEPLOY.md).

## Judge from the command line

```sh
uv run judge/judge.py run box-iou my_solution.py
```

## Samples, pictures and scores

`samples: [0, 7]` in a problem's frontmatter picks the visible sample tests (default: the first two). They are drawn on the statement and can be downloaded as `.npz`; after a submission only they are drawn again with its output (`uv run judge/judge.py samples <slug>` draws them by hand). Drawing is `judge/visual.py`: arrays become pictures, small ones also numbers; `tables: [name]` marks arrays that are rows of numbers and `label_maps: [name]` label images (`expected` names the output). A problem with its own `visual.py` draws itself, e.g. boxes or points over the image. `judge/demo.py` builds the illustrative scene many problems use as a sample.

A `check.py` that returns a third value `{"correct", "total", "need"}` makes the problem scored: every test runs and the result is correct/total; `verify` prints the scores of the reference and wrong solutions and refuses a reference below the pass mark.

## Multi-step problems (D-011, D-014)

A problem may be a chain of checkpoints: `problems/<slug>/checkpoints/NN-name/`, each with a `checkpoint.md` (its brief), an optional `after.md` (pages shown once it is AC) and its own gen/ref/check files (format in the `judge/judge.py` docstring). `problem.md` is then an overview. The web runs one attempt per problem at a time (D-014): a walk through the pages of each checkpoint (brief, submit, result, after) that opens the next checkpoint once the previous one is AC, and ends as AC, as the last verdict on the checkpoint where the user finished it, or as unfinished. A `kind: predictions` checkpoint offers its test inputs as a download and takes an `.npy` of outputs. A `kind: answer` checkpoint takes numbers, vectors and matrices typed into a form, exact forms such as `2/3` or `sqrt(2)/2` included (D-018, `judge/answers.py`). A problem with `variants.py` gives each attempt a version of its numbers and wording the learner has not had yet, and verify checks every version (F-011, `judge/templates.py`). A `kind: text` checkpoint takes a written answer, graded by an AI model against the checkpoint's public `rubric.md` (D-012, `judge/grader.py`); it needs `ai`, a machine with the API keys and a monthly budget (`web/.env.example`), and its verify grades `ref.md` and `wrong/wa_*.md` three times each (`LUNABITAT_WORKER_CAPS=ai uv run --env-file web/.env judge/judge.py verify <slug>`). `needs: [gpu]` sends a checkpoint to a GPU machine, and `verify` and `envs` skip it on machines without one (`LUNABITAT_WORKER_CAPS=gpu uv run judge/judge.py verify <slug>` on the desktop). The Pi's service needs `BODY_SIZE_LIMIT=70M` for uploads (in `deploy/lunabitat.service.in`).

## Libraries per problem

A problem may allow extra libraries with `libraries: [opencv]` in its frontmatter. Each name is a dependency group in `pyproject.toml`; versions are pinned by `uv.lock`. Solutions (and the reference solution) run in an environment with numpy plus exactly those groups, synced by uv from the lock into `.cache/envs/` and made read-only, so a library that is not allowed cannot be imported. The `torch` group takes CUDA 13.2 wheels from PyTorch's own index (about 5.6 GB once installed); only a machine that judges `needs: [gpu]` problems ever builds it.

```sh
uv lock                                 # after adding or changing a group in pyproject.toml
uv run judge/judge.py envs              # build every problem's environment ahead of time
uv run judge/judge.py envs --prune      # also delete environments no problem uses any more
```

Set `LUNABITAT_ISOLATE=0` to run solutions with the judge's own Python instead (no isolation).

## Add a problem

See the docstring at the top of `judge/judge.py` for the folder layout, and `problems/AUTHORING.md` for how problems get written and reviewed. A problem is published only when `uv run judge/judge.py verify <slug>` passes: the reference solution must AC, every solution in `wrong/` must get the verdict its filename starts with, and the frontmatter must have a one-line `gist:` and `skills:` taken from `problems/SYLLABUS.md`.

```sh
uv run judge/judge.py catalog     # every problem on one line: slug, tier, rating, skills, gist
uv run judge/judge.py coverage    # how many problems train each skill of the syllabus, and the gaps
```
