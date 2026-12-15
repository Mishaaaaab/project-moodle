<?php
// Validates every .h5p in content/h5p/build with Moodle's own H5P core:
// package check + deployment + semantic filtering of content.json (what the player does).
// Run: docker compose exec -u www-data php php /opt/gdtd501/scripts/validate_h5p.php
define('CLI_SCRIPT', true);
require('/var/www/moodle/config.php');

\core\session\manager::set_user(get_admin());
$fs = get_file_storage();
$context = context_system::instance();
$factory = new \core_h5p\factory();
$framework = $factory->get_framework();
$core = $factory->get_core();

$dir = '/opt/gdtd501/content/h5p/build';
$files = glob($dir . '/*.h5p');
sort($files);
$failed = 0;
foreach ($files as $i => $path) {
    $name = basename($path);
    $record = [
        'contextid' => $context->id, 'component' => 'local_gdtd501', 'filearea' => 'validate',
        'itemid' => time() + $i, 'filepath' => '/', 'filename' => $name,
    ];
    $file = $fs->create_file_from_pathname($record, $path);
    $config = (object) ['frame' => 0, 'export' => 0, 'embed' => 0, 'copyright' => 0];
    $id = \core_h5p\helper::save_h5p($factory, $file, $config);
    $errors = $framework->getMessages('error') ?: [];
    if ($id) {
        $content = $core->loadContent($id);
        $core->filterParameters($content);
        $errors = array_merge($errors, $framework->getMessages('error') ?: []);
    }
    $msgs = array_map(fn($e) => is_object($e) ? ($e->message ?? json_encode($e)) : (string) $e, $errors);
    if (!$id || $msgs) {
        $failed++;
        echo "FAIL  $name\n";
        foreach (array_unique($msgs) as $m) {
            echo "      - " . strip_tags($m) . "\n";
        }
    } else {
        echo "OK    $name  (h5p id $id, main library {$content['library']['name']} "
            . "{$content['library']['majorVersion']}.{$content['library']['minorVersion']})\n";
    }
    // clean up the validation copy
    if ($id) {
        $DB->delete_records('h5p', ['id' => $id]);
    }
    $file->delete();
}
echo count($files) . " packages, $failed failed\n";
exit($failed ? 1 : 0);
