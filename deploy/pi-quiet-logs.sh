#!/usr/bin/env bash
# Keeps the system journal in RAM on the Pi, so logs stop writing to the SD card (D-009).
# Logs then last until the next reboot only. Run once on the Pi: deploy/pi-quiet-logs.sh
# Undo: sudo rm /etc/systemd/journald.conf.d/lunabitat.conf && sudo systemctl restart systemd-journald
set -euo pipefail

sudo mkdir -p /etc/systemd/journald.conf.d
sudo tee /etc/systemd/journald.conf.d/lunabitat.conf >/dev/null <<'CONF'
# Written by lunabitat deploy/pi-quiet-logs.sh (D-009): keep the journal in RAM.
[Journal]
Storage=volatile
RuntimeMaxUse=64M
CONF
sudo systemctl restart systemd-journald
journalctl --disk-usage
echo "The journal now lives in RAM (/run/log/journal). Old logs on the card stay until you remove /var/log/journal."
