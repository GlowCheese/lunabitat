#!/usr/bin/env bash
# Checks out the commit the Pi runs and rebuilds what depends on it. The worker calls this by
# itself (LUNABITAT_WORKER_FOLLOW=1), then restarts; it only runs in the worker's own checkout.
# Usage: deploy/worker/update.sh <commit>
set -euo pipefail
cd "$(dirname "$0")/../.."

git fetch --quiet origin
git checkout --quiet --detach --force "${1:?usage: update.sh <commit>}"
uv sync --frozen
uv run judge/judge.py envs --prune
(cd web && pnpm install --frozen-lockfile --prod)
