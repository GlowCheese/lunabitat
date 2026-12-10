# Deploy (Raspberry Pi)

The site runs as a systemd service under your own user, listening on `127.0.0.1:9293` only, and is published at `https://lunabitat.glowo.io.vn` through a Cloudflare Tunnel, behind Cloudflare Access (D-007). Configuration variables are listed in the README.

## First time, on the Pi

```sh
uv self update                                   # a uv that knows Python 3.14
git clone https://github.com/GlowCheese/lunabitat ~/Programming/lunabitat
cd ~/Programming/lunabitat
cp web/.env.example web/.env                     # DATABASE_URL=postgres://lunabitat:…@localhost:5432/lunabitat
deploy/update.sh                                 # install, migrate, build, prepare judge environments
(cd web && pnpm user:create <name>)              # if the database has no account yet
deploy/install-service.sh                        # install + start lunabitat.service (asks for sudo)
```

## Cloudflare Access (required)

The hostname must sit behind Cloudflare Access (D-007). Set it up **before** the tunnel rule below, so the site is never online without it. In the Cloudflare Zero Trust dashboard, add a **self-hosted application** for `lunabitat.glowo.io.vn` with an **Allow** policy that includes only your email (one-time PIN login is enough). Then copy two values into the Pi's `web/.env`:

```
CF_ACCESS_TEAM_DOMAIN=<team>.cloudflareaccess.com   # Zero Trust → Settings → team domain
CF_ACCESS_AUD=<Application Audience (AUD) tag>      # the application's Overview / Basic information
```

and restart (`sudo systemctl restart lunabitat`) if the service is already running. With these set, the app verifies the Access token on every request and answers 403 to anything that did not pass through Access. Leave them empty on your development machine.

## Tunnel

Add the hostname to the tunnel in `/etc/cloudflared/config.yml`, above the final catch-all rule:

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

## Updates and logs

Every later update: `deploy/update.sh` (add `--verify` to re-check all problems). Logs: `journalctl -u lunabitat -f`.

Run the service as a normal user, never root: root ignores the read-only judge environments.

## Automatic deploys (D-008)

GitHub Actions (`.github/workflows/ci.yml`) checks every pull request: `web` runs `pnpm check` and `pnpm build`, `judge` runs `judge.py verify`. When both pass on `main`, the `deploy` job runs `deploy/update.sh` on a self-hosted runner on the Pi. The runner only makes outbound connections to GitHub; no port is opened. `update.sh` builds into `web/build.new` and swaps it in, so a failed build leaves the running site alone.

One-time setup on the Pi:

1. **Let the deploy restart the service without a password** (only this one command):

   ```sh
   echo "$(id -un) ALL=(root) NOPASSWD: $(command -v systemctl) restart lunabitat" | sudo tee /etc/sudoers.d/lunabitat
   sudo chmod 440 /etc/sudoers.d/lunabitat
   sudo visudo -cf /etc/sudoers.d/lunabitat          # must print "parsed OK"
   ```

2. **Re-render the service** so it points at node's real path (a node path under `/run/user/…`, from fnm, disappears at reboot): `deploy/install-service.sh`.

3. **Register the runner.** On GitHub: repository **Settings → Actions → Runners → New self-hosted runner**, pick **Linux / ARM64**, and run the download commands it shows **from your home directory** (`cd ~` first: the runner must not live inside the repository). Then configure it with the label the workflow expects (the token is on that page; don't share it):

   ```sh
   cd ~/actions-runner
   ./config.sh --url https://github.com/GlowCheese/lunabitat --token <TOKEN> --name pi5 --labels pi5 --unattended
   ```

4. **Give the runner a PATH with node, pnpm and uv** (it does not read your shell profile):

   ```sh
   echo "$(dirname "$(readlink -f "$(command -v node)")"):$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" > ~/actions-runner/.path
   PATH="$(cat ~/actions-runner/.path)" bash -c 'command -v node pnpm uv'    # must print three paths
   ```

   Use node's real directory (pnpm lives there too when installed with corepack or npm), never a `/run/user/…` path from fnm: it is gone after a reboot.

5. **Run it as a service** under your user: `cd ~/actions-runner && sudo ./svc.sh install "$(id -un)" && sudo ./svc.sh start`.

6. **Protect `main`.** Repository **Settings → Rules → Rulesets → New branch ruleset** for `main`: require a pull request before merging, and require the status checks `web` and `judge` (they can be picked once the workflow has run once).

After that, merging a pull request is the deploy: watch it in the **Actions** tab. GitHub emails you when a run fails (Settings → Notifications → Actions). Runner logs: `journalctl -u 'actions.runner.*' -f`.

## Backups and the SD card (D-009)

The Pi runs from an SD card, so it writes as little as possible and the laptop keeps the copies.

**On the Pi, once**: `deploy/pi-quiet-logs.sh` keeps the system journal in RAM (logs then last until reboot).

**On the laptop, once**:

```sh
ssh-keygen -t ed25519                     # skip if ~/.ssh/id_ed25519 exists
ssh-copy-id glowo@<pi-address>            # key login to the Pi
git clone https://github.com/GlowCheese/lunabitat ~/Programming/lunabitat
mkdir -p ~/.config && echo 'PI=glowo@<pi-address>' > ~/.config/lunabitat-backup.env   # e.g. glowo@192.168.1.20
~/Programming/lunabitat/deploy/backup/install.sh
```

From then on the laptop pulls a backup at boot and every 6 hours while it is on: `pg_dump` runs on the Pi and streams over ssh (nothing is written to the card), and `data/` (pictures of submissions) is mirrored. Copies live in `~/lunabitat-backups/`; the newest 28 dumps are kept. Other settings are listed at the top of `deploy/backup/pull.sh`. Logs: `journalctl -u lunabitat-backup`.

**Restore** (onto a fresh Pi set up as above, service stopped):

```sh
scp ~/lunabitat-backups/db/lunabitat-<newest>.dump glowo@<pi-address>:/tmp/   # from the laptop
rsync -a ~/lunabitat-backups/data/ glowo@<pi-address>:Programming/lunabitat/data/
# on the Pi:
cd ~/Programming/lunabitat/web && pg_restore --clean --if-exists --no-owner -d "$(sed -n 's/^DATABASE_URL=//p' .env)" /tmp/lunabitat-<newest>.dump
sudo systemctl restart lunabitat
```

## Judging machines (D-010)

The Pi judges by itself. The desktop and the laptop can judge too: each machine that is on takes waiting submissions from the Pi's database. A submission that needs no GPU goes to the laptop first, then to the desktop after 2 seconds (`LUNABITAT_WORKER_DELAY`), then to the Pi after 5 seconds; the desktop takes GPU submissions at once. A submission whose problem `needs: [gpu]` waits until a machine with a GPU is on. A machine only judges with the same commit as the Pi, and it updates itself when the Pi deploys.

**On the Pi, once per machine** (`<ip>` is the machine's address on the home network, e.g. from `hostname -I` on it):

```sh
deploy/worker/create-role.sh <ip>
```

The first run asks you to choose a password for the `lunabitat_worker` role. The script then lets that address in (`pg_hba.conf`) and prints the `DATABASE_URL` to use. The role can only read and judge submissions; it cannot see accounts or sessions.

**On the machine** (it needs git, node, pnpm and uv):

```sh
~/Programming/lunabitat/deploy/worker/install.sh    # from any checkout; makes ~/lunabitat-worker
nano ~/lunabitat-worker/web/.env                    # put the password and the Pi's address in DATABASE_URL
~/Programming/lunabitat/deploy/worker/install.sh    # again: prepares the environments, starts the service
```

The first run also prints a read-only deploy key to add on GitHub (repository **Settings → Deploy keys**). The service cannot see your own git credentials, and it needs the key to follow the Pi's commit.

`install.sh` finds a usable GPU by itself (compute capability 7.5 or newer, so the laptop's 830M does not count) and writes `LUNABITAT_WORKER_CAPS=gpu` when it finds one. The service has a few protections:

- It runs as you, but sees only its own checkout and the tool caches, not the rest of your home folder.
- It has low CPU and I/O priority and at most 60% of the RAM (`LUNABITAT_WORKER_MEMORY` changes that).
- While the machine is busy (load above `LUNABITAT_WORKER_MAX_LOAD`, default 0.6 per CPU) it leaves ordinary submissions to the Pi, so your own work does not distort the timings.

Logs: `journalctl -u lunabitat-worker -f`. To stop judging on a machine: `sudo systemctl disable --now lunabitat-worker`. A submission it was judging goes back to the queue. If a machine dies mid-judging, another one takes the submission after about a minute.


## AI grading (D-012)

Written answers (checkpoints with `kind: text`) are graded by an AI model (M-008). Only the Pi grades them, because it is always on: add to the Pi's `web/.env`

```sh
LUNABITAT_WORKER_CAPS=ai          # the Pi has no GPU, so ai alone
ANTHROPIC_API_KEY=                # Claude Sonnet 5.5, tried first
ROUTEAPI_API_KEY=                 # Sonnet's second try, Gemini 4 Hydrogen's first
OPENROUTER_API_KEY=               # the last try for both
AI_MONTHLY_BUDGET_USD=5           # without it the Pi refuses to grade
```

then `sudo systemctl restart lunabitat`. The log line `[worker pi5] ready: caps [ai]` says it took. A missing key only skips that provider. Each grading costs about 1–2 US cents; what was spent is in the `ai_usage` table:

```sh
cd ~/Programming/lunabitat/web && psql "$(sed -n 's/^DATABASE_URL=//p' .env)" -c "select date_trunc('month', created_at) as month, count(*), sum(cost_usd) from ai_usage group by 1 order by 1"
```

The keys reach the judge only for these jobs, never for code that runs a submission. The other machines need none of this.
