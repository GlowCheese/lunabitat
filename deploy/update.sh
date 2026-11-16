#!/usr/bin/env bash
# Brings this checkout up to date and restarts the service.
# Usage: deploy/update.sh [--verify]     (--verify also re-checks every problem, slow on a Pi)
set -euo pipefail
cd "$(dirname "$0")/.."

git pull --ff-only
uv sync --frozen
uv run judge/judge.py envs --prune
if [ "${1:-}" = "--verify" ]; then
	# A problem whose check misbehaves on this machine is reported, but does not stop the deploy.
	uv run judge/judge.py verify || echo "WARNING: some problems failed verification (see above); deploying anyway."
fi

(
	cd web
	pnpm install --frozen-lockfile
	pnpm migrate
	# Build next to the running site, then swap: a failed build leaves the site untouched.
	rm -rf build.new
	LUNABITAT_BUILD_OUT=build.new pnpm build
	rm -rf build.old
	if [ -d build ]; then mv build build.old; fi
	mv build.new build
)

if systemctl cat lunabitat >/dev/null 2>&1; then
	# -n: never wait for a password (the deploy runner has no terminal); see DEPLOY.md for the sudoers rule.
	sudo -n systemctl restart lunabitat
	sleep 2
	systemctl --no-pager --lines=5 status lunabitat
else
	echo "Built. The service is not installed yet: run deploy/install-service.sh"
fi
