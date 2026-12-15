#!/bin/sh
# One backup: PostgreSQL dump + moodledata archive into /backups/<timestamp>/
# Runs inside the "backup" container (postgres:17-alpine). Manual run:
#   docker compose exec backup sh /scripts/backup.sh
set -eu
TS="$(date -u +%Y%m%d-%H%M%S)"
DEST="/backups/${TS}"
mkdir -p "${DEST}"

echo "[backup] ${TS}: dumping database ${PGDATABASE}"
pg_dump --format=custom --no-owner --file="${DEST}/db.dump"

echo "[backup] ${TS}: archiving moodledata (without caches/temp)"
tar -czf "${DEST}/moodledata.tar.gz" -C /var/moodledata \
    --exclude=./cache --exclude=./localcache --exclude=./sessions \
    --exclude=./temp --exclude=./trashdir --exclude=./lock .

( cd "${DEST}" && sha256sum db.dump moodledata.tar.gz > SHA256SUMS )
echo "[backup] ${TS}: done -> ${DEST}"

# Keep only the newest BACKUP_KEEP backups
KEEP="${BACKUP_KEEP:-7}"
ls -1d /backups/2* 2>/dev/null | sort -r | tail -n +"$((KEEP + 1))" | while read -r OLD; do
    echo "[backup] removing old backup ${OLD}"
    rm -rf "${OLD}"
done
