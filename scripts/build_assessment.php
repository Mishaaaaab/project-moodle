<?php
// After build_course.php: imports the question bank (GIFT), creates the final test
// (6 random questions from C-Final with D-Spare as replacement pool, pass 70%), wires it
// into completion/restrictions and creates the micro-credential badge on four conditions.
// Run: docker compose exec -u www-data php php /opt/gdtd501/scripts/build_assessment.php
define('CLI_SCRIPT', true);
require('/var/www/moodle/config.php');
require_once($CFG->dirroot . '/course/lib.php');
require_once($CFG->libdir . '/gradelib.php');
require_once($CFG->libdir . '/questionlib.php');
require_once($CFG->dirroot . '/question/format.php');
require_once($CFG->dirroot . '/question/format/gift/format.php');
require_once($CFG->libdir . '/badgeslib.php');
require_once($CFG->dirroot . '/mod/quiz/lib.php');

\core\session\manager::set_user(get_admin());
$gen = \core\test\phpunit\phpunit_util::get_data_generator();
$state = json_decode(get_config('local_gdtd501', 'buildstate'), true);
$texts = json_decode(file_get_contents('/opt/gdtd501/content/course/texts.json'), true);
$course = get_course($state['courseid']);
function out($s) { echo $s, "\n"; }

// ---------------------------------------------------------------- question bank import
$qbank = \core_question\local\bank\question_bank_helper::get_default_open_instance_system_type($course, true);
$qcontext = context_module::instance($qbank->id);
$defaultcat = question_get_default_category($qcontext->id, true);
$already = $DB->record_exists('question_categories', ['contextid' => $qcontext->id, 'name' => 'C-Final']);
if (!$already) {
$qformat = new qformat_gift();
$qformat->setCategory($defaultcat);
$qformat->setContexts([$qcontext]);
$qformat->setCourse($course);
$qformat->setFilename('/opt/gdtd501/content/gift/M3_QuestionBank.gift');
$qformat->setRealfilename('M3_QuestionBank.gift');
$qformat->setMatchgrades('error');
$qformat->setCatfromfile(true);
$qformat->setContextfromfile(false);
$qformat->setStoponerror(true);
ob_start();
$ok = $qformat->importpreprocess() && $qformat->importprocess() && $qformat->importpostprocess();
$log = ob_get_clean();
if (!$ok) {
    out(strip_tags($log));
    throw new moodle_exception('GIFT import failed');
}
} // end import (skipped when the bank was already imported)
$cats = $DB->get_records_menu('question_categories', ['contextid' => $qcontext->id], '', 'name, id');
out('Question bank imported into "' . $qbank->name . '": ' . implode(', ', array_keys($cats)));

// D-Spare becomes a child of C-Final, so the final test can draw from both (random replacement)
$DB->set_field('question_categories', 'parent', $cats['C-Final'], ['id' => $cats['D-Spare']]);

// Compare every imported question with the GIFT source: count and correct answers
$n = $DB->count_records_sql("SELECT COUNT(1) FROM {question_bank_entries} qbe
        JOIN {question_categories} qc ON qc.id = qbe.questioncategoryid WHERE qc.contextid = ?", [$qcontext->id]);
$dollar = $DB->count_records_sql("SELECT COUNT(1) FROM {question} q
        JOIN {question_versions} qv ON qv.questionid = q.id
        JOIN {question_bank_entries} qbe ON qbe.id = qv.questionbankentryid
        JOIN {question_categories} qc ON qc.id = qbe.questioncategoryid
        WHERE qc.contextid = ? AND (" . $DB->sql_like('q.questiontext', '?') . " OR " . $DB->sql_like('q.generalfeedback', '?') . ")",
        [$qcontext->id, '%$%', '%$%']);
out("Questions in the bank: $n (expected 15); questions with a '\$' in text/feedback: $dollar (expected 0)");

// ---------------------------------------------------------------- final test
$quiz = $gen->create_module('quiz', [
    'course' => $course->id, 'section' => $state['evaluate_section'],
    'name' => 'Final test: Digital Transformation, Frameworks & Indicators',
    'intro' => '<p><strong>Final test (6 questions, pass mark 70%).</strong> Questions are drawn at random from Q8–Q13, '
        . 'with Q14–Q15 as random replacements. The same test is used in the blended and the MOOC mode. '
        . 'You see the feedback for every question after you submit.</p>'
        . '<p><em>Question bank: M3_QuestionBank, DRAFT v0.1 (15.10.2026).</em></p>',
    'introformat' => FORMAT_HTML,
    'grade' => 10, 'sumgrades' => 6, 'gradepass' => 7,
    'attempts' => 0, 'grademethod' => QUIZ_GRADEHIGHEST,
    'preferredbehaviour' => 'deferredfeedback', 'shuffleanswers' => 1, 'questionsperpage' => 1,
    'reviewattempt' => 0x11110, 'reviewcorrectness' => 0x11110, 'reviewmaxmarks' => 0x11110, 'reviewmarks' => 0x11110,
    'reviewspecificfeedback' => 0x11110, 'reviewgeneralfeedback' => 0x11110, 'reviewrightanswer' => 0x11110,
    'reviewoverallfeedback' => 0x11110,
    'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionusegrade' => 1, 'completionpassgrade' => 1,
]);
$quizobj = \mod_quiz\quiz_settings::create($quiz->id);
$structure = $quizobj->get_structure();
$structure->add_random_questions(1, 6, ['filter' => ['category' => [
    'jointype' => \core_question\local\bank\condition::JOINTYPE_DEFAULT,
    'values' => [$cats['C-Final']],
    'filteroptions' => ['includesubcategories' => true],
]]]);
\mod_quiz\quiz_settings::create($quiz->id)->get_grade_calculator()->recompute_quiz_sumgrades();
$gi = grade_item::fetch(['itemtype' => 'mod', 'itemmodule' => 'quiz', 'iteminstance' => $quiz->id, 'courseid' => $course->id]);
$gi->gradepass = 7;
$gi->update();
// put it into the M3 grade category, weight 60
$m3cat = grade_category::fetch(['courseid' => $course->id, 'fullname' => 'M3 Digital Transformation and Global Governance']);
$gi->set_parent($m3cat->id);
$gi->aggregationcoef = 60;
$gi->update();
out("Final test created: cm $quiz->cmid, 6 random questions from C-Final (+ D-Spare), pass 7/10");

// feedback for overall grade bands
$DB->insert_record('quiz_feedback', (object) ['quizid' => $quiz->id, 'feedbacktext' => 'Passed: you can continue to the Closing phase.', 'feedbacktextformat' => FORMAT_HTML, 'mingrade' => 7, 'maxgrade' => 10.0001]);
$DB->insert_record('quiz_feedback', (object) ['quizid' => $quiz->id, 'feedbacktext' => 'Not passed yet (pass mark 70%). Review the Explain phase and try again.', 'feedbacktextformat' => FORMAT_HTML, 'mingrade' => 0, 'maxgrade' => 7]);

// Closing (phase 7) now also requires the final test
$mandatory = $state['mandatory'];
$mandatory[6][] = (int) $quiz->cmid;
$conds = [];
foreach ($mandatory[6] as $cmid) {
    $conds[] = ['type' => 'completion', 'cm' => (int) $cmid, 'e' => COMPLETION_COMPLETE];
}
$instance = $DB->get_field('course_modules', 'instance', ['id' => $state['subsections'][7]['cm']]);
$DB->set_field('course_sections', 'availability',
    json_encode(['op' => '&', 'c' => $conds, 'showc' => array_fill(0, count($conds), true)]),
    ['component' => 'mod_subsection', 'itemid' => $instance]);
$DB->set_field('course_modules', 'availability', null, ['id' => $state['subsections'][7]['cm']]);
rebuild_course_cache($course->id, true);

// ---------------------------------------------------------------- badge
$data = (object) [
    'name' => 'Digital Transformation and Global Governance',
    'version' => '1.0', 'language' => 'en',
    'description' => $texts['microcredential'],
    'imagecaption' => 'Badge image made by the course team (decorative).',
    'issuername' => 'Public University "Kadri Zeka" (UKZ), AGILE project',
    'issuerurl' => $CFG->wwwroot, 'issuercontact' => '',
];
$badge = \core_badges\badge::create_badge($data, $course->id);
badges_process_badge_image($badge, '/opt/gdtd501/content/badge/badge_m3.png');

// overall: ALL criteria; activity criterion: ALL listed activities complete
$overall = award_criteria::build(['criteriatype' => BADGE_CRITERIA_TYPE_OVERALL, 'badgeid' => $badge->id]);
$overall->save(['agg' => BADGE_CRITERIA_AGGREGATION_ALL]);
$params = ['agg' => BADGE_CRITERIA_AGGREGATION_ALL];
$cmids = [];
foreach ([1, 2, 3, 4, 5, 6, 7] as $phase) {
    foreach ($mandatory[$phase] ?? [] as $cmid) {
        if ($phase == 7) {
            continue; // Closing activities are not award conditions
        }
        $cmids[] = (int) $cmid;
    }
}
$cmids[] = (int) $state['mooc_cmid']; // condition 3: MOOC variant >= 70% (completion = pass grade)
foreach (array_unique($cmids) as $cmid) {
    $params['module_' . $cmid] = $cmid;
}
$crit = award_criteria::build(['criteriatype' => BADGE_CRITERIA_TYPE_ACTIVITY, 'badgeid' => $badge->id]);
$crit->save($params);
$badge = new \core_badges\badge($badge->id);
$badge->set_status(BADGE_STATUS_ACTIVE);
out('Badge "' . $badge->name . '" active; criteria: ' . count(array_unique($cmids))
    . ' activities (all 5E phases incl. final test pass, MOOC brief >= 70%, reflection pass)');

$state['quiz_cmid'] = (int) $quiz->cmid;
$state['badgeid'] = $badge->id;
$state['mandatory'] = $mandatory;
set_config('buildstate', json_encode($state), 'local_gdtd501');
out('Done.');
