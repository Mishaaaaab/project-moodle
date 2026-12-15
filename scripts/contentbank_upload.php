<?php
// Stores every Module 3 .h5p package in the course Content bank (for reuse in MOOC-1 and package C6).
// Skips packages that are already there (same name). Run after build_course.php:
// docker compose exec -u www-data php php /opt/gdtd501/scripts/contentbank_upload.php
define('CLI_SCRIPT', true);
require('/var/www/moodle/config.php');

\core\session\manager::set_user(get_admin());
$state = json_decode(get_config('local_gdtd501', 'buildstate'), true);
$context = context_course::instance($state['courseid']);
$cb = new \core_contentbank\contentbank();
$fs = get_file_storage();
$dir = '/opt/gdtd501/content/h5p/build';
$added = 0;
foreach (glob("$dir/*.h5p") as $path) {
    $name = basename($path);
    if ($DB->record_exists('contentbank_content', ['contextid' => $context->id, 'name' => $name])) {
        echo "skip  $name (already in the content bank)\n";
        continue;
    }
    // the content bank takes a stored file from the user's draft area
    $draftid = file_get_unused_draft_itemid();
    $file = $fs->create_file_from_pathname([
        'contextid' => context_user::instance($USER->id)->id, 'component' => 'user', 'filearea' => 'draft',
        'itemid' => $draftid, 'filepath' => '/', 'filename' => $name,
    ], $path);
    $content = $cb->create_content_from_file($context, $USER->id, $file);
    echo "added $name (content id {$content->get_id()})\n";
    $added++;
}
$total = $DB->count_records('contentbank_content', ['contextid' => $context->id]);
echo "Content bank of the course: $total items ($added added now)\n";
