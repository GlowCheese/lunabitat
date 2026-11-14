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

On the Raspberry Pi, build once and run the server:

```sh
cd web && pnpm install && pnpm migrate && pnpm build
HOST=0.0.0.0 PORT=3000 pnpm start       # node --env-file=.env build
```

Environment variables (all optional):

| Variable | Default | Meaning |
| --- | --- | --- |
| `LUNABITAT_ROOT` | `..` (from `web/`) | Folder holding `judge/` and `problems/` |
| `DATABASE_URL` | — (required) | PostgreSQL connection string, in `web/.env` |
| `LUNABITAT_PYTHON` | `<root>/.venv/bin/python` if it exists, else `python3` | Python that runs the judge (needs numpy) |

## Judge from the command line

```sh
uv run judge/judge.py run box-iou my_solution.py
```

## Libraries per problem

A problem may allow extra libraries with `libraries: [opencv]` in its frontmatter. Each name is a dependency group in `pyproject.toml`; versions are pinned by `uv.lock`. Solutions (and the reference solution) run in an environment with numpy plus exactly those groups, built by uv under `.cache/envs/` and made read-only, so a library that is not allowed cannot be imported.

```sh
uv lock                                 # after adding or changing a group in pyproject.toml
uv run judge/judge.py envs              # build every problem's environment ahead of time
uv run judge/judge.py envs --prune      # also delete environments no problem uses any more
```

Set `LUNABITAT_ISOLATE=0` to run solutions with the judge's own Python instead (no isolation).

## Add a problem

See the docstring at the top of `judge/judge.py` for the folder layout. A problem is published only when `uv run judge/judge.py verify <slug>` passes: the reference solution must AC and every solution in `wrong/` must get the verdict its filename starts with.
