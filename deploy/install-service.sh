#!/usr/bin/env bash
# Installs and starts the systemd service for this checkout. Run once, as the user that owns it.
# Usage: deploy/install-service.sh        (PORT and ORIGIN can be overridden from the environment)
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
port="${PORT:-9293}"
origin="${ORIGIN:-https://lunabitat.glowo.io.vn}"

if [ "$(id -u)" -eq 0 ]; then
	echo "Run this as your normal user, not root (it uses sudo where needed)." >&2
	exit 1
fi
# Resolve to real paths: version managers such as fnm put node on a per-shell path under
# /run/user that disappears at reboot.
node="$(readlink -f "$(command -v node)")" || { echo "node is not on PATH" >&2; exit 1; }
uv="$(readlink -f "$(command -v uv)")" || { echo "uv is not on PATH" >&2; exit 1; }
[ -f "$repo/web/.env" ] || { echo "Missing $repo/web/.env (copy web/.env.example and fill in DATABASE_URL)" >&2; exit 1; }
[ -d "$repo/web/build" ] || { echo "No build yet: run deploy/update.sh first" >&2; exit 1; }

path="$(dirname "$node"):$(dirname "$uv"):/usr/local/bin:/usr/bin:/bin"
sed -e "s|@USER@|$(id -un)|g" -e "s|@REPO@|$repo|g" -e "s|@PATH@|$path|g" \
	-e "s|@PORT@|$port|g" -e "s|@ORIGIN@|$origin|g" -e "s|@NODE@|$node|g" \
	"$repo/deploy/lunabitat.service.in" | sudo tee /etc/systemd/system/lunabitat.service >/dev/null

sudo systemctl daemon-reload
sudo systemctl enable --now lunabitat
sleep 2
systemctl --no-pager --lines=10 status lunabitat
echo
echo "Listening on http://127.0.0.1:$port — point cloudflared at it (see README, Deploy)."
