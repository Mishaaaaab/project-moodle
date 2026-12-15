# PHP-FPM 8.3 image with Moodle code.
# Moodle 5.3 requires PHP 8.3-8.4 (64-bit), sodium, max_input_vars >= 5000
# (https://moodledev.io/general/releases/5.3).
FROM php:8.3-fpm-bookworm

ARG MOODLE_BRANCH=MOODLE_503_STABLE

# System libraries for the PHP extensions + tools Moodle uses (ghostscript for PDF annotation)
RUN apt-get update && apt-get install -y --no-install-recommends \
        git unzip ca-certificates ghostscript \
        libpq-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev \
        libicu-dev libzip-dev libxml2-dev \
    && docker-php-ext-configure gd --with-freetype --with-jpeg \
    && docker-php-ext-install -j"$(nproc)" pgsql pdo_pgsql gd intl zip soap exif opcache \
    && rm -rf /var/lib/apt/lists/*
# Already compiled into the official php image: ctype, curl, dom, fileinfo, iconv,
# mbstring, openssl, pcre, simplexml, sodium, spl, xml, json.

COPY --from=composer:2 /usr/bin/composer /usr/local/bin/composer

# Moodle code from the official repository, stable branch
RUN git clone --depth 1 --branch "${MOODLE_BRANCH}" https://github.com/moodle/moodle.git /var/www/moodle \
    && cd /var/www/moodle \
    && composer install --no-dev --classmap-authoritative --no-interaction --no-progress \
    && rm -rf .git \
    && chown -R root:www-data /var/www/moodle \
    && chmod -R 0755 /var/www/moodle

# moodledata lives outside the web root
RUN mkdir -p /var/moodledata && chown www-data:www-data /var/moodledata && chmod 0770 /var/moodledata

COPY moodle.ini /usr/local/etc/php/conf.d/zz-moodle.ini
COPY fpm-pool.conf /usr/local/etc/php-fpm.d/zz-moodle.conf
COPY moodle-cron-loop.sh /usr/local/bin/moodle-cron-loop
COPY moodle-install.sh /usr/local/bin/moodle-install
COPY trust-caddy-ca.sh /usr/local/bin/trust-caddy-ca
RUN chmod +x /usr/local/bin/moodle-cron-loop /usr/local/bin/moodle-install /usr/local/bin/trust-caddy-ca

WORKDIR /var/www/moodle
