#!/bin/sh
# Runs Moodle cron (admin/cli/cron.php) once a minute.
# Before Moodle is installed cron.php exits with an error; the loop just retries.
while true; do
    php /var/www/moodle/admin/cli/cron.php 2>&1 | tail -n 2
    sleep 60
done
