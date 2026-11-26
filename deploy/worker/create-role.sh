#!/usr/bin/env bash
# On the Pi: lets one judging machine (D-010) into the database, as the lunabitat_worker role.
# Usage: deploy/worker/create-role.sh <machine-ip>        e.g. 192.168.1.30; run once per machine
# The first run asks you to choose the role's password; it goes into that machine's web/.env.
set -euo pipefail
cd "$(dirname "$0")"

ip="${1:?usage: create-role.sh <machine-ip>}"
db="${LUNABITAT_DB:-lunabitat}"
su_psql() { sudo -u postgres psql -v ON_ERROR_STOP=1 -qAt "$@"; }

if [ "$(su_psql -c "select 1 from pg_roles where rolname = 'lunabitat_worker'")" != 1 ]; then
	su_psql -c "create role lunabitat_worker login"
	echo "Choose a password for lunabitat_worker (you will put it in the machine's web/.env):"
	su_psql -c '\password lunabitat_worker'
fi
su_psql -c "grant connect on database \"$db\" to lunabitat_worker"
su_psql -d "$db" -f grants.sql

hba="$(su_psql -c 'show hba_file')"
line="host $db lunabitat_worker $ip/32 scram-sha-256"
if ! sudo grep -qxF "$line" "$hba"; then
	echo "$line" | sudo tee -a "$hba" >/dev/null
	echo "Added to $hba: $line"
fi
sudo systemctl reload postgresql

listen="$(su_psql -c 'show listen_addresses')"
if [ "$listen" = localhost ] || [ "$listen" = 127.0.0.1 ]; then
	echo "WARNING: PostgreSQL only listens on $listen; set listen_addresses = '*' in postgresql.conf and restart it."
fi
echo "Done. On the machine: DATABASE_URL=postgres://lunabitat_worker:<password>@$(hostname -I | awk '{print $1}'):5432/$db"
