# Lunabitat

A Codeforces-style practice judge for computer vision. Problems live in `problems/`, the judge in `judge/`, the web app in `web/` (SvelteKit).

## Run it

Needs [uv](https://docs.astral.sh/uv/) (Python 3.10+), Node 20+ and [pnpm](https://pnpm.io).

```sh
uv sync                                 # creates .venv; the web app picks it up by itself
uv run judge/judge.py verify            # every reference solution must AC
cd web
pnpm install
pnpm dev                                # http://localhost:5173
```

On the Raspberry Pi, build once and run the server:

```sh
cd web && pnpm install && pnpm build
HOST=0.0.0.0 PORT=3000 node build
```

Environment variables (all optional):

| Variable | Default | Meaning |
| --- | --- | --- |
| `LUNABITAT_ROOT` | `..` (from `web/`) | Folder holding `judge/` and `problems/` |
| `LUNABITAT_DATA` | `<root>/data` | Where submissions are stored |
| `LUNABITAT_PYTHON` | `<root>/.venv/bin/python` if it exists, else `python3` | Python that runs the judge (needs numpy) |

## Judge from the command line

```sh
uv run judge/judge.py run box-iou my_solution.py
```

## Add a problem

See the docstring at the top of `judge/judge.py` for the folder layout. A problem is published only when `uv run judge/judge.py verify <slug>` passes: the reference solution must AC and every solution in `wrong/` must get the verdict its filename starts with.
