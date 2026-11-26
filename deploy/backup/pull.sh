#!/usr/bin/env bash
# Pulls a backup of the Pi (database + data/) to this machine (D-009). Run on the laptop; the
# systemd timer from deploy/backup/install.sh runs it at boot and every 6 hours.
#
# Nothing is written to the Pi's card: pg_dump runs on the Pi and streams over ssh.
# Settings (all optional) in ~/.config/lunabitat-backup.env:
#   PI=glowo@pi5                       ssh target of the Pi (needs key login)
#   PI_REPO=Programming/lunabitat      the checkout on the Pi, relative to its home
#   BACKUP_DIR=$HOME/lunabitat-backups
#   KEEP=28                            database dumps to keep (about a week at 4 a day)
set -euo pipefail

conf="${LUNABITAT_BACKUP_CONF:-$HOME/.config/lunabitat-backup.env}"
# shellcheck disable=SC1090
[ -f "$conf" ] && . "$conf"
PI="${PI:-glowo@pi5}"
PI_REPO="${PI_REPO:-Programming/lunabitat}"
BACKUP_DIR="${BACKUP_DIR:-$HOME/lunabitat-backups}"
KEEP="${KEEP:-28}"
ssh_opts=(-o BatchMode=yes -o ConnectTimeout=10)

mkdir -p "$BACKUP_DIR/db" "$BACKUP_DIR/data"
stamp="$(date +%Y%m%d-%H%M%S)"
tmp="$BACKUP_DIR/db/.lunabitat-$stamp.dump.part"
trap 'rm -f "$tmp"' EXIT

# The database URL is read on the Pi and never leaves it.
ssh "${ssh_opts[@]}" "$PI" "cd \"\$HOME/$PI_REPO/web\" && url=\$(sed -n 's/^DATABASE_URL=//p' .env | tail -n1 | sed -e 's/^[\"'\'']//' -e 's/[\"'\'']\$//') && [ -n \"\$url\" ] && pg_dump --format=custom --no-owner \"\$url\"" >"$tmp"
[ -s "$tmp" ] || { echo "empty dump" >&2; exit 1; }
mv "$tmp" "$BACKUP_DIR/db/lunabitat-$stamp.dump"

# Pictures of submissions: a mirror (files deleted on the Pi go here too).
if ssh "${ssh_opts[@]}" "$PI" "test -d \"\$HOME/$PI_REPO/data\""; then
	rsync -a --delete -e "ssh ${ssh_opts[*]}" "$PI:$PI_REPO/data/" "$BACKUP_DIR/data/"
else
	echo "note: no data/ folder on the Pi yet" >&2
fi

# Keep the newest $KEEP dumps.
ls -1t "$BACKUP_DIR"/db/lunabitat-*.dump | tail -n +"$((KEEP + 1))" | xargs -r rm -f
echo "backup $stamp: $(du -h "$BACKUP_DIR/db/lunabitat-$stamp.dump" | cut -f1) database, $(du -sh "$BACKUP_DIR/data" | cut -f1) data"
