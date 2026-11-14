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
