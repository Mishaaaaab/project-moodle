#!/bin/sh
# Restore a backup made by backup.sh. Stop Moodle first:
#   docker compose stop php cron nginx
#   docker compose run --rm restore            # newest backup
#   docker compose run --rm restore 20261215-020000
#   docker compose start php cron nginx
set -eu
if [ "${1:-}" != "" ]; then
    SRC="/backups/$1"
else
    SRC="$(ls -1d /backups/2* 2>/dev/null | sort -r | head -n 1)"
fi
[ -d "${SRC}" ] || { echo "[restore] no backup found (${SRC})"; exit 1; }
echo "[restore] using ${SRC}"

( cd "${SRC}" && sha256sum -c SHA256SUMS )

echo "[restore] restoring database ${PGDATABASE}"
pg_restore --clean --if-exists --no-owner --dbname="${PGDATABASE}" "${SRC}/db.dump"

echo "[restore] restoring moodledata"
find /var/moodledata -mindepth 1 -delete
tar -xzf "${SRC}/moodledata.tar.gz" -C /var/moodledata
mkdir -p /var/moodledata/cache /var/moodledata/localcache /var/moodledata/temp /var/moodledata/sessions
# www-data in the Debian-based php image has uid/gid 33
chown -R 33:33 /var/moodledata

echo "[restore] done. Start Moodle and purge caches:"
echo "  docker compose start php cron nginx"
echo "  docker compose exec -u www-data php php admin/cli/purge_caches.php"
