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

## Deploy (Raspberry Pi)

The site runs as a systemd service under your own user, listening on `127.0.0.1:9293` only, and is published at `https://lunabitat.glowo.io.vn` through a Cloudflare Tunnel (D-007).

First time, on the Pi:

```sh
uv self update                                   # a uv that knows Python 3.14
git clone https://github.com/GlowCheese/lunabitat ~/Programming/lunabitat
cd ~/Programming/lunabitat
cp web/.env.example web/.env                     # DATABASE_URL=postgres://lunabitat:…@localhost:5432/lunabitat
deploy/update.sh                                 # install, migrate, build, prepare judge environments
(cd web && pnpm user:create <name>)              # if the database has no account yet
deploy/install-service.sh                        # install + start lunabitat.service (asks for sudo)
```

Then add the hostname to the tunnel in `/etc/cloudflared/config.yml`, above the final catch-all rule:

```yaml
ingress:
  - hostname: lunabitat.glowo.io.vn
    service: http://localhost:9293
  # … other hostnames …
  - service: http_status:404
```

```sh
cloudflared tunnel route dns <tunnel-name> lunabitat.glowo.io.vn   # once, creates the DNS record
sudo systemctl restart cloudflared
```

### Cloudflare Access (required)

The hostname must sit behind Cloudflare Access (D-007). In the Cloudflare Zero Trust dashboard, add a **self-hosted application** for `lunabitat.glowo.io.vn` with an **Allow** policy that includes only your email (one-time PIN login is enough). Then copy two values into the Pi's `web/.env`:

```
CF_ACCESS_TEAM_DOMAIN=<team>.cloudflareaccess.com   # Zero Trust → Settings → team domain
CF_ACCESS_AUD=<Application Audience (AUD) tag>      # the application's Overview / Basic information
```

and restart (`sudo systemctl restart lunabitat`). With these set, the app verifies the Access token on every request and answers 403 to anything that did not pass through Access. Leave them empty on your development machine.

Every later update: `deploy/update.sh` (add `--verify` to re-check all problems). Logs: `journalctl -u lunabitat -f`.

Run the service as a normal user, never root: root ignores the read-only judge environments.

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
