#!/bin/sh
# Installs the Moodle database from the command line and applies site settings.
# Run:  docker compose exec -u www-data php moodle-install
# config.php is provided by the repository (reads .env), so the CLI installer used is
# admin/cli/install_database.php (admin/cli/install.php refuses to run when config.php exists).
set -e
cd /var/www/moodle

: "${MOODLE_ADMIN_PASSWORD:?MOODLE_ADMIN_PASSWORD is not set in .env}"

php admin/cli/install_database.php \
    --agree-license \
    --lang=en \
    --fullname="${SITE_FULLNAME:-GDTD-501 Moodle}" \
    --shortname="${SITE_SHORTNAME:-GDTD501}" \
    --summary="AGILE project course platform (Public University Kadri Zeka)" \
    --adminuser="${MOODLE_ADMIN_USER:-admin}" \
    --adminpass="${MOODLE_ADMIN_PASSWORD}" \
    --adminemail="${MOODLE_ADMIN_EMAIL:-admin@gdtd501.test}" \
    --supportemail="${MOODLE_ADMIN_EMAIL:-admin@gdtd501.test}"

CFG="php admin/cli/cfg.php"
# Self-registration off, no guest auto-login, completion tracking and badges on
$CFG --name=registerauth --set=''
$CFG --name=lockoutthreshold --set=10
$CFG --name=autologinguests --set=0
$CFG --name=enablecompletion --set=1
$CFG --name=enablebadges --set=1
$CFG --name=badges_allowcoursebadges --set=1
# Mobile app access (to check H5P on a phone)
$CFG --name=enablewebservices --set=1
$CFG --name=enablemobilewebservice --set=1
# Daily automated course backups (no user data), kept 7 versions
$CFG --component=backup --name=backup_auto_active --set=1
$CFG --component=backup --name=backup_auto_weekdays --set=1111111
$CFG --component=backup --name=backup_auto_hour --set=2
$CFG --component=backup --name=backup_auto_minute --set=0
$CFG --component=backup --name=backup_auto_users --set=0
$CFG --component=backup --name=backup_auto_max_kept --set=7

# Download the current H5P content types from the H5P hub
php admin/cli/scheduled_task.php --execute='\core\task\h5p_get_content_types_task' || true

php admin/cli/purge_caches.php
echo "Moodle installed: ${MOODLE_WWWROOT}"
