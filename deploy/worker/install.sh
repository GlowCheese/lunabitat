#!/usr/bin/env bash
# Makes this machine a judging machine (D-010): its own checkout at ~/lunabitat-worker that follows
# the Pi's commit, and a systemd service. Run as your normal user (it uses sudo for the service).
# Usage: deploy/worker/install.sh          run again after editing ~/lunabitat-worker/web/.env
set -euo pipefail

src="$(cd "$(dirname "$0")/../.." && pwd)"
dir="${LUNABITAT_WORKER_DIR:-$HOME/lunabitat-worker}"
[ "$(id -u)" -ne 0 ] || { echo "Run this as your normal user, not root." >&2; exit 1; }
for tool in git node pnpm uv; do
	command -v "$tool" >/dev/null || { echo "$tool is not on PATH" >&2; exit 1; }
done

if [ ! -d "$dir/.git" ]; then
	git clone --quiet "$(git -C "$src" remote get-url origin)" "$dir"
	# Start at the commit of the checkout this script runs from (e.g. a branch being tested);
	# with LUNABITAT_WORKER_FOLLOW=1 the worker then moves to whatever the Pi runs.
	want="$(git -C "$src" rev-parse HEAD)"
	git -C "$dir" checkout --quiet --detach "$want" 2>/dev/null \
		|| echo "note: $want is not on GitHub yet; the worker starts at the default branch" >&2
fi

# The service cannot see your git credentials (your home folder is hidden from it), so the
# worker's checkout fetches with its own read-only deploy key, kept inside that checkout.
key="$dir/.worker-key"
if [ ! -f "$key" ]; then
	ssh-keygen -q -t ed25519 -N '' -C "lunabitat-worker@$(hostname)" -f "$key"
	printf '/.worker-key\n/.worker-key.pub\n/.worker-known-hosts\n' >>"$dir/.git/info/exclude"
fi
repo="$(git -C "$src" remote get-url origin | sed -E 's#^(https://github.com/|git@github.com:)##; s#\.git$##')"
git -C "$dir" remote set-url origin "git@github.com:$repo.git"
git -C "$dir" config core.sshCommand \
	"ssh -i $key -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=$dir/.worker-known-hosts"
if ! git -C "$dir" ls-remote -q origin HEAD >/dev/null 2>&1; then
	echo "Add this key to GitHub so the worker can follow the Pi's commit: https://github.com/$repo/settings/keys"
	echo "(Add deploy key, any title, leave \"Allow write access\" off):"
	echo
	cat "$key.pub"
	echo
	echo "Then run this script again."
	exit 0
fi

envfile="$dir/web/.env"
if [ ! -f "$envfile" ]; then
	caps=""
	# PyTorch needs compute capability 7.5 or newer (Turing); older GPUs count as no GPU.
	cc="$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>/dev/null | head -n1 || true)"
	if [ -n "$cc" ] && awk -v c="$cc" 'BEGIN { exit !(c >= 7.5) }'; then caps=gpu; fi
	cat >"$envfile" <<ENV
# Judging machine (D-010). The password is the one chosen on the Pi with deploy/worker/create-role.sh.
DATABASE_URL=postgres://lunabitat_worker:PASSWORD@PI_HOST:5432/lunabitat
LUNABITAT_WORKER_NAME=$(hostname)
LUNABITAT_WORKER_CAPS=$caps
# Seconds before taking a submission that needs no GPU: the GPU machine leaves those to the others
# (the Pi waits 5); GPU submissions it takes at once.
LUNABITAT_WORKER_DELAY=$([ -n "$caps" ] && echo 2 || echo 0)
LUNABITAT_WORKER_FOLLOW=1
ENV
	chmod 600 "$envfile"
fi
if [ ! -r "$envfile" ] || [ "$(stat -c %U "$envfile")" != "$(id -un)" ]; then
	echo "$envfile must be yours and readable (edited with sudo?): sudo chown $(id -un): $envfile && chmod 600 $envfile" >&2
	exit 1
fi
if grep -q 'PASSWORD@PI_HOST' "$envfile"; then
	echo "Fill in DATABASE_URL in $envfile, then run this script again."
	exit 0
fi

echo "Preparing $dir (Python environments, packages)…"
(cd "$dir" && uv sync --frozen && uv run judge/judge.py envs && cd web && pnpm install --frozen-lockfile --prod)

# Real paths: version managers such as fnm put tools on per-shell paths that vanish at reboot.
node="$(readlink -f "$(command -v node)")"
uv="$(readlink -f "$(command -v uv)")"
pnpm="$(readlink -f "$(command -v pnpm)")"
rw=""
for d in "$HOME/.local/share/uv" "$HOME/.cache/uv" "$HOME/.local/share/pnpm" "$HOME/.cache/pnpm" "$HOME/.cache/node"; do
	mkdir -p "$d" # the caches uv, pnpm and corepack write to
	rw="$rw $d"
done
ro=""
for d in "$(dirname "$(dirname "$node")")" "$(dirname "$uv")" "$(dirname "$pnpm")"; do
	case " $rw $ro " in *" $d "*) continue ;; esac
	case "$d" in "$HOME/.local/share/pnpm"*|"$HOME/.cache/node"*) continue ;; esac # already writable
	ro="$ro $d"
done
ro="${ro# }"
path="$(dirname "$node"):$(dirname "$uv"):$(dirname "$pnpm"):/usr/local/bin:/usr/bin:/bin"

sed -e "s|@USER@|$(id -un)|g" -e "s|@DIR@|$dir|g" -e "s|@PATH@|$path|g" -e "s|@NODE@|$node|g" \
	-e "s|@MEM@|${LUNABITAT_WORKER_MEMORY:-60%}|g" -e "s|@RW@|${rw# }|g" -e "s|@RO@|$ro|g" \
	"$dir/deploy/worker/lunabitat-worker.service.in" | sudo tee /etc/systemd/system/lunabitat-worker.service >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now lunabitat-worker
sudo systemctl restart lunabitat-worker
sleep 3
journalctl -u lunabitat-worker --no-pager -n 5
