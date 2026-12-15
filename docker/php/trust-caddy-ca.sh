#!/bin/sh
# Adds Caddy's local root CA (tls internal) to the container's trusted certificates, so that
# Moodle can call its own HTTPS address (router checks, self-requests). Runs as root, then
# hands over to the real command (php-fpm, or the cron loop as www-data) without waiting:
# if Caddy has not created its CA yet, a background job installs it as soon as it appears.
CA=/caddy-data/caddy/pki/authorities/local/root.crt

install_ca() {
    cp "$CA" /usr/local/share/ca-certificates/caddy-local-root.crt
    update-ca-certificates >/dev/null 2>&1 && echo "[trust-caddy-ca] Caddy local CA trusted"
}

if [ -f "$CA" ]; then
    install_ca
else
    echo "[trust-caddy-ca] Caddy CA not there yet; will trust it when Caddy creates it"
    (
        i=0
        while [ ! -f "$CA" ] && [ $i -lt 600 ]; do sleep 2; i=$((i + 1)); done
        [ -f "$CA" ] && install_ca
    ) &
fi

if [ "$1" = "--as-www-data" ]; then
    shift
    exec setpriv --reuid=www-data --regid=www-data --init-groups "$@"
fi
exec "$@"
