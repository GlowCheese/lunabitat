#!/usr/bin/env bash
# Installs the backup timer on the laptop (D-009): deploy/backup/pull.sh at boot and every
# 6 hours, as your user. Run once, as your normal user (it uses sudo for the unit files).
set -euo pipefail

repo="$(cd "$(dirname "$0")/../.." && pwd)"
user="$(id -un)"
[ "$(id -u)" -ne 0 ] || { echo "Run this as your normal user, not root." >&2; exit 1; }

sudo tee /etc/systemd/system/lunabitat-backup.service >/dev/null <<UNIT
[Unit]
Description=Pull a lunabitat backup from the Pi
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
User=$user
ExecStart=$repo/deploy/backup/pull.sh
UNIT

sudo tee /etc/systemd/system/lunabitat-backup.timer >/dev/null <<UNIT
[Unit]
Description=Pull a lunabitat backup at boot and every 6 hours

[Timer]
OnBootSec=3min
OnCalendar=*-*-* 00/6:00:00
Persistent=true

[Install]
WantedBy=timers.target
UNIT

sudo systemctl daemon-reload
sudo systemctl enable --now lunabitat-backup.timer
echo "Installed. First backup now:"
sudo systemctl start lunabitat-backup.service
journalctl -u lunabitat-backup --no-pager -n 5
