#!/bin/sh
# Daily backup scheduler for the "backup" container.
INTERVAL_HOURS="${BACKUP_INTERVAL_HOURS:-24}"
echo "[backup] scheduler started, every ${INTERVAL_HOURS} h"
# First run 10 minutes after start, then every INTERVAL_HOURS
sleep 600
while true; do
    sh /scripts/backup.sh || echo "[backup] FAILED"
    sleep $((INTERVAL_HOURS * 3600))
done
