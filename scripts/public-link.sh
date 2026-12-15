#!/bin/sh
# Temporary public https link to the local Moodle (Cloudflare quick tunnel, no account).
#   sh scripts/public-link.sh start    open the link and switch Moodle to it
#   sh scripts/public-link.sh stop     close the link, back to the local address
# The link works only while this computer is on, and it is a new one after every start.
set -eu
cd "$(dirname "$0")/.."
LOCAL_URL="https://$(grep '^MOODLE_HOST=' .env | cut -d= -f2- | tr -d '\r')"

set_wwwroot() {
    sed -i "s#^MOODLE_WWWROOT=.*#MOODLE_WWWROOT=$1#" .env
    docker compose up -d --force-recreate php cron >/dev/null 2>&1
    i=0
    until docker compose logs php 2>&1 | grep -q "ready to handle"; do
        i=$((i + 1)); [ $i -lt 60 ] || { echo "php did not start"; exit 1; }
        sleep 1
    done
    docker compose exec -T -u www-data php php admin/cli/purge_caches.php
}

case "${1:-}" in
start)
    docker compose --profile public up -d --force-recreate tunnel >/dev/null 2>&1
    URL=""; i=0
    while [ -z "$URL" ]; do
        URL="$(docker compose --profile public logs tunnel 2>&1 | grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' | grep -v '//api\.' | head -n 1 || true)"
        i=$((i + 1)); [ $i -lt 60 ] || { echo "no link from Cloudflare, see: docker compose --profile public logs tunnel"; exit 1; }
        [ -n "$URL" ] || sleep 1
    done
    set_wwwroot "$URL"
    echo "Public link: $URL"
    ;;
stop)
    docker compose --profile public rm -sf tunnel >/dev/null 2>&1
    set_wwwroot "$LOCAL_URL"
    echo "Link closed. Local address: $LOCAL_URL"
    ;;
*)
    echo "usage: sh scripts/public-link.sh start|stop"; exit 2 ;;
esac
