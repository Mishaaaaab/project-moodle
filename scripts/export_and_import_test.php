<?php
// 1) Course backup .mbz WITHOUT user data -> /var/moodledata/gdtd501-export/
// 2) Reuse test: import only the Module 3 section (with its 5E sub-sections) into an empty
//    course "MOOC-1 test" and compare the activities.
// Run: docker compose exec -u www-data php php /opt/gdtd501/scripts/export_and_import_test.php
define('CLI_SCRIPT', true);
require('/var/www/moodle/config.php');
require_once($CFG->dirroot . '/backup/util/includes/backup_includes.php');
require_once($CFG->dirroot . '/backup/util/includes/restore_includes.php');
require_once($CFG->dirroot . '/course/lib.php');

\core\session\manager::set_user(get_admin());
$admin = get_admin();
$state = json_decode(get_config('local_gdtd501', 'buildstate'), true);
$course = get_course($state['courseid']);
$outdir = $CFG->dataroot . '/gdtd501-export';
check_dir_exists($outdir);

// ---------------------------------------------------------------- 1. .mbz without users
$bc = new backup_controller(backup::TYPE_1COURSE, $course->id, backup::FORMAT_MOODLE,
    backup::INTERACTIVE_NO, backup::MODE_GENERAL, $admin->id);
foreach (['users' => 0, 'role_assignments' => 0, 'comments' => 0, 'userscompletion' => 0,
          'logs' => 0, 'grade_histories' => 0, 'badges' => 1, 'groups' => 1] as $name => $value) {
    $plan = $bc->get_plan();
    if ($plan->setting_exists($name)) {
        $setting = $plan->get_setting($name);
        if ($setting->get_status() == base_setting::NOT_LOCKED) {
            $setting->set_value($value);
        }
    }
}
$bc->execute_plan();
$file = $bc->get_results()['backup_destination'];
$mbz = $outdir . '/GDTD-501_course_backup_no_users.mbz';
$file->copy_content_to($mbz);
$bc->destroy();
printf("Course backup: %s (%.1f MB, users: no)\n", basename($mbz), filesize($mbz) / 1048576);

// ---------------------------------------------------------------- 2. import Module 3 into "MOOC-1 test"
if ($old = $DB->get_record('course', ['shortname' => 'MOOC1-TEST'])) {
    delete_course($old, false);
}
$target = create_course((object) [
    'fullname' => 'MOOC-1 test', 'shortname' => 'MOOC1-TEST', 'category' => $course->category,
    'format' => 'topics', 'numsections' => 1, 'enablecompletion' => 1,
    'summary' => 'Empty course to test that Module 3 can be imported into MOOC-1 without rework.',
]);

$m3 = $DB->get_record('course_sections', ['course' => $course->id, 'section' => 3], '*', MUST_EXIST);
$bc = new backup_controller(backup::TYPE_1COURSE, $course->id, backup::FORMAT_MOODLE,
    backup::INTERACTIVE_NO, backup::MODE_IMPORT, $admin->id);
$plan = $bc->get_plan();
$sec0 = $DB->get_record('course_sections', ['course' => $course->id, 'section' => 0], '*', MUST_EXIST);
$keep = [$m3->id, $sec0->id]; // section 0 only for the course question bank (used by the final test)
foreach ($DB->get_records('course_sections', ['course' => $course->id, 'component' => 'mod_subsection']) as $s) {
    $keep[] = $s->id; // the 5E sub-sections of Module 3
}
foreach ($DB->get_records('course_sections', ['course' => $course->id]) as $s) {
    $name = 'section_' . $s->id . '_included';
    if ($plan->setting_exists($name)) {
        $plan->get_setting($name)->set_value(in_array($s->id, $keep) ? 1 : 0);
    }
}
// from section 0 take only the question bank module, not the forums and pages of GDTD-501
foreach (get_fast_modinfo($course)->get_cms() as $cm) {
    $name = $cm->modname . '_' . $cm->id . '_included';
    if ($cm->sectionnum == 0 && $cm->modname !== 'qbank' && $plan->setting_exists($name)) {
        $plan->get_setting($name)->set_value(0);
    }
}
$bc->execute_plan();
$backupid = $bc->get_backupid();
$bc->destroy();

$rc = new restore_controller($backupid, $target->id, backup::INTERACTIVE_NO, backup::MODE_IMPORT,
    $admin->id, backup::TARGET_EXISTING_ADDING);
$rc->execute_precheck();
$rc->execute_plan();
$rc->destroy();

// compare: activities of Module 3 in the source and in the target
$count = function ($courseid, $sectionnums = null) {
    $mi = get_fast_modinfo($courseid);
    $types = [];
    foreach ($mi->get_cms() as $cm) {
        if ($sectionnums !== null && !in_array($cm->get_section_info()->id, $sectionnums)) {
            continue;
        }
        $types[$cm->modname] = ($types[$cm->modname] ?? 0) + 1;
    }
    ksort($types);
    return $types;
};
$m3ids = array_values(array_diff($keep, [$sec0->id]));
$src = $count($course->id, $m3ids);
$tsec0 = $DB->get_field('course_sections', 'id', ['course' => $target->id, 'section' => 0]);
$tids = $DB->get_fieldset_select('course_sections', 'id', 'course = ? AND id <> ?', [$target->id, $tsec0]);
$dst = $count($target->id, $tids);
// the imported quiz must use the imported question bank, not the one of GDTD-501
$tquiz = $DB->get_record_sql("SELECT q.id FROM {quiz} q WHERE q.course = ?", [$target->id]);
$tcm = get_coursemodule_from_instance('quiz', $tquiz->id);
$refs = $DB->get_records('question_set_references', ['usingcontextid' => context_module::instance($tcm->id)->id]);
$own = 0;
foreach ($refs as $r) {
    $ctx = context::instance_by_id($r->questionscontextid);
    $own += ($ctx->get_course_context()->instanceid == $target->id) ? 1 : 0;
}
echo "Final test in MOOC-1 test: " . count($refs) . " random slots, $own use the imported question bank\n";
echo "Module 3 in GDTD-501: " . json_encode($src) . "\n";
echo "Imported into MOOC-1 test (course id $target->id): " . json_encode($dst) . "\n";
echo ($src == $dst ? "Import test: OK, same activities" : "Import test: DIFFERENT") . "\n";
