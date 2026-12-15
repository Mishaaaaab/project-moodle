<?php  // Moodle configuration file (GDTD-501).
// No secrets here: everything sensitive is read from the container environment (.env).

unset($CFG);
global $CFG;
$CFG = new stdClass();

$CFG->dbtype    = 'pgsql';
$CFG->dblibrary = 'native';
$CFG->dbhost    = getenv('DB_HOST') ?: 'db';
$CFG->dbname    = getenv('POSTGRES_DB');
$CFG->dbuser    = getenv('POSTGRES_USER');
$CFG->dbpass    = getenv('POSTGRES_PASSWORD');
$CFG->prefix    = 'mdl_';
$CFG->dboptions = [
    'dbpersist' => 0,
    'dbport'    => 5432,
    'dbsocket'  => '',
];

$CFG->wwwroot   = getenv('MOODLE_WWWROOT') ?: 'https://gdtd501.localhost';
$CFG->dataroot  = '/var/moodledata';
$CFG->admin     = 'admin';
$CFG->directorypermissions = 02770;

// TLS is terminated by Caddy; Moodle sees plain HTTP from nginx.
$CFG->sslproxy = true;

// nginx is configured to route unknown paths to r.php (Moodle routing engine).
$CFG->routerconfigured = true;

// Outgoing mail goes to the Mailpit test SMTP server.
$CFG->smtphosts      = 'mailpit:1025';
$CFG->noreplyaddress = 'noreply@gdtd501.test';

// Security hardening.
$CFG->preventexecpath = true;
$CFG->pathtophp       = '/usr/local/bin/php';
$CFG->pathtogs        = '/usr/bin/gs';

require_once(__DIR__ . '/lib/setup.php');
// There is no php closing tag in this file, it is intentional.
