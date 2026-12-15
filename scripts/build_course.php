<?php
// Builds the GDTD-501 course: 7 module sections, Module 3 in full (7 subsections by 5E),
// Blended/MOOC groups, H5P activities, choice, forum, assignments with the PTDT rubric,
// reflection (pass/fail), feedback forms, completion, access restrictions, gradebook, badge.
// Run: docker compose exec -u www-data php php /opt/gdtd501/scripts/build_course.php [--rebuild]
define('CLI_SCRIPT', true);
require('/var/www/moodle/config.php');
require_once($CFG->dirroot . '/course/lib.php');
require_once($CFG->dirroot . '/group/lib.php');
require_once($CFG->libdir . '/gradelib.php');
require_once($CFG->libdir . '/grade/grade_category.php');
require_once($CFG->libdir . '/grade/grade_item.php');
require_once($CFG->libdir . '/grade/grade_scale.php');
require_once($CFG->dirroot . '/grade/grading/lib.php');
require_once($CFG->libdir . '/badgeslib.php');
require_once($CFG->libdir . '/completionlib.php');

\core\session\manager::set_user(get_admin());
$gen = \core\test\phpunit\phpunit_util::get_data_generator();
$texts = json_decode(file_get_contents('/opt/gdtd501/content/course/texts.json'), true, 512, JSON_THROW_ON_ERROR);
$H5PDIR = '/opt/gdtd501/content/h5p/build';
$SHORT = 'GDTD-501';

function out($s) { echo $s, "\n"; }
function html_list(array $items) { return '<ul><li>' . implode('</li><li>', $items) . '</li></ul>'; }

// ---------------------------------------------------------------- course
if ($old = $DB->get_record('course', ['shortname' => $SHORT])) {
    if (!in_array('--rebuild', $argv)) {
        out("Course $SHORT already exists (id $old->id). Use --rebuild to delete and recreate it.");
        exit(1);
    }
    delete_course($old, false);
    out("Deleted old course $old->id");
}
$course = $gen->create_course([
    'fullname' => 'Gender and Digital Transformation in Diplomacy',
    'shortname' => $SHORT,
    'summary' => $texts['course_summary'],
    'summaryformat' => FORMAT_HTML,
    'format' => 'topics',
    'numsections' => 7,
    'enablecompletion' => 1,
    'showcompletionconditions' => 1,
    'lang' => 'en',
    'newsitems' => 5,
]);
out("Course created: id $course->id");

// ---------------------------------------------------------------- groups
$groups = [];
foreach (['Blended', 'MOOC', 'Debate group A', 'Debate group B'] as $g) {
    $groups[$g] = groups_create_group((object) ['courseid' => $course->id, 'name' => $g,
        'description' => $texts['groups'][$g] ?? '']);
}
$debategrouping = groups_create_grouping((object) ['courseid' => $course->id, 'name' => 'Debate groups (slide 19)']);
groups_assign_grouping($debategrouping, $groups['Debate group A']);
groups_assign_grouping($debategrouping, $groups['Debate group B']);
out('Groups: Blended, MOOC, Debate A/B');

// ---------------------------------------------------------------- sections M1..M10
foreach ($texts['sections'] as $num => $sec) {
    $s = $DB->get_record('course_sections', ['course' => $course->id, 'section' => $num], '*', MUST_EXIST);
    course_update_section($course, $s, ['name' => $sec['name'], 'summary' => $sec['summary'], 'summaryformat' => FORMAT_HTML]);
}
out('7 module sections named');

// ---------------------------------------------------------------- helpers
function add_mod($modname, $sectionnum, array $record) {
    global $gen, $course;
    $record += ['course' => $course->id, 'section' => $sectionnum, 'introformat' => FORMAT_HTML, 'visible' => 1];
    $inst = $gen->create_module($modname, $record);
    out(sprintf('  + %-12s cm %-4d %s', $modname, $inst->cmid, $record['name']));
    return $inst;
}
function set_availability($cmid, $tree) {
    global $DB;
    $DB->set_field('course_modules', 'availability', json_encode($tree), ['id' => $cmid]);
}
// A subsection's restriction belongs on its delegated section (that is what the
// "Restrict access" form of a subsection edits, and what the course page explains to students).
function set_subsection_availability($cmid, $tree) {
    global $DB;
    $instance = $DB->get_field('course_modules', 'instance', ['id' => $cmid]);
    $DB->set_field('course_sections', 'availability', json_encode($tree),
        ['component' => 'mod_subsection', 'itemid' => $instance]);
    $DB->set_field('course_modules', 'availability', null, ['id' => $cmid]);
}
function cond_completion($cmid) { return ['type' => 'completion', 'cm' => (int) $cmid, 'e' => COMPLETION_COMPLETE]; }
function cond_group($gid) { return ['type' => 'group', 'id' => (int) $gid]; }
function tree_all(array $c) { return ['op' => '&', 'c' => $c, 'showc' => array_fill(0, count($c), true)]; }
function tree_any(array $c) { return ['op' => '|', 'c' => $c, 'show' => true]; }
function h5p($sectionnum, $file, $name, $intro, $graded) {
    global $H5PDIR;
    $rec = [
        'name' => $name, 'intro' => $intro,
        'packagefilepath' => '../../../..' . "$H5PDIR/$file.h5p", // generator prepends dirroot
        'enabletracking' => 1, 'grademethod' => 1, // highest attempt
        'displayoptions' => 15,
        'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionview' => 1,
    ];
    if ($graded) {
        $rec['grade'] = 100;
        $rec['completionusegrade'] = 1;
    } else {
        $rec['grade'] = 0;
    }
    return add_mod('h5pactivity', $sectionnum, $rec);
}

// ---------------------------------------------------------------- header (section 0)
$qa = add_mod('forum', 0, ['name' => 'Q&A forum', 'intro' => $texts['qa_forum'], 'type' => 'general']);
$how = add_mod('page', 0, ['name' => 'How this course works', 'intro' => '', 'content' => $texts['how_page'],
    'contentformat' => FORMAT_HTML]);

// ---------------------------------------------------------------- Module 3 subsections
$phases = $texts['m3_phases'];
$subsec = [];
foreach ($phases as $i => $ph) {
    $sub = add_mod('subsection', 3, ['name' => $ph['name']]);
    $sec = $DB->get_record('course_sections', ['component' => 'mod_subsection', 'itemid' => $sub->id], '*', MUST_EXIST);
    course_update_section($course, $sec, ['summary' => $ph['summary'], 'summaryformat' => FORMAT_HTML]);
    $subsec[$i + 1] = ['cm' => $sub->cmid, 'num' => $sec->section];
}
$S = fn($n) => $subsec[$n]['num'];
$mandatory = []; // phase => [cmids visible to everyone]

// 1 Introduction
$intro = add_mod('page', $S(1), ['name' => 'Module 3 at a glance: goal, outcomes, completion',
    'intro' => '', 'content' => $texts['m3_glance'], 'contentformat' => FORMAT_HTML,
    'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionview' => 1]);
$expect = add_mod('feedback', $S(1), ['name' => 'Expectations survey', 'intro' => $texts['expect_intro'],
    'anonymous' => 2, 'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionsubmit' => 1]);
$fbgen = $gen->get_plugin_generator('mod_feedback');
$fbgen->create_item_multichoice($expect, ['name' => 'How much do you already know about digital government?',
    'label' => 'knowledge', 'values' => "Nothing yet\nA little\nQuite a lot\nA lot", 'required' => 1]);
$fbgen->create_item_textarea($expect, ['name' => 'What do you expect to learn in this module?', 'label' => 'expect', 'required' => 0]);
$fbgen->create_item_multichoice($expect, ['name' => 'How will you study this module?', 'label' => 'mode',
    'values' => "Blended (with classes at UKZ)\nSelf-paced (MOOC-1)", 'required' => 1]);
$mandatory[1] = [$intro->cmid, $expect->cmid];

// 2 Engage
$engage = h5p($S(2), 'M3-15_Engage_QuestionSet_MiniDiagnosis', 'Mini-diagnosis: three true/false questions (not graded)',
    $texts['h5p_intro']['M3-15'], false);
$mandatory[2] = [$engage->cmid];
if (file_exists("$H5PDIR/M3-01_Engage_InteractiveVideo.h5p")) {
    $iv1 = h5p($S(2), 'M3-01_Engage_InteractiveVideo', 'Video: What is digital governance?', $texts['h5p_intro']['M3-01'], false);
    $mandatory[2][] = $iv1->cmid;
}

// 3 Explore
$cloud = add_mod('choice', $S(3), ['name' => 'Association cloud: digital governance',
    'intro' => $texts['cloud_intro'], 'allowmultiple' => 1, 'showresults' => 3, 'publish' => 0,
    'option' => $texts['cloud_words'], 'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionsubmit' => 1]);
$dc = h5p($S(3), 'M3-02_Explore_DialogCards', '8 key concepts (flashcards)', $texts['h5p_intro']['M3-02'], false);
$lv = h5p($S(3), 'M3-03_Explore_DragDrop_Levels', 'Three levels of change: consular services', $texts['h5p_intro']['M3-03'], true);
$jx = h5p($S(3), 'M3-04_Explore_ImageJuxtaposition_Portals', 'Compare two portals: Estonia and Kosovo', $texts['h5p_intro']['M3-04'], false);
$mandatory[3] = [$cloud->cmid, $dc->cmid, $lv->cmid, $jx->cmid];

// 4 Explain
$cp = h5p($S(4), 'M3-05_Explain_CoursePresentation', 'Interactive lecture (24 slides)', $texts['h5p_intro']['M3-05'], false);
$mandatory[4] = [$cp->cmid];
if (file_exists("$H5PDIR/M3-06_Explain_InteractiveVideo.h5p")) {
    $iv2 = h5p($S(4), 'M3-06_Explain_InteractiveVideo', 'Video: Who governs the digital world?', $texts['h5p_intro']['M3-06'], false);
    $mandatory[4][] = $iv2->cmid;
}
$book = h5p($S(4), 'M3-12_Explain_InteractiveBook_eTextbook', 'eTextbook chapter (interactive book)', $texts['h5p_intro']['M3-12'], false);
$sortp = h5p($S(4), 'M3-07_Explain_SortParagraphs_Milestones', 'Milestones of global digital governance', $texts['h5p_intro']['M3-07'], true);
$actors = h5p($S(4), 'M3-08_Explain_DragDrop_ActorMap', 'Actor map: multistakeholder or multilateral?', $texts['h5p_intro']['M3-08'], true);
$egdi = h5p($S(4), 'M3-09_Explain_ImageHotspots_EGDI', 'The EGDI explained (2024 data)', $texts['h5p_intro']['M3-09'], false);
$blanks = h5p($S(4), 'M3-10_Explain_FillBlanks_DigitalDecade', 'EU Digital Decade targets', $texts['h5p_intro']['M3-10'], true);
$gender = h5p($S(4), 'M3-14_Explain_DragText_GenderDivide', 'The gender digital divide: access, skills, use', $texts['h5p_intro']['M3-14'], true);
$check = h5p($S(4), 'M3-11_Explain_QuestionSet_Checkpoint', 'Checkpoint quiz Q4-Q7 (practice)', $texts['h5p_intro']['M3-11'], true);
$mandatory[4] = array_merge($mandatory[4], [$book->cmid, $sortp->cmid, $actors->cmid, $egdi->cmid, $blanks->cmid, $gender->cmid, $check->cmid]);
$debate = add_mod('forum', $S(4), ['name' => 'In class: structured debate - who should govern the digital domain?',
    'intro' => $texts['debate_intro'], 'type' => 'general', 'groupmode' => VISIBLEGROUPS, 'groupingid' => $debategrouping,
    'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionposts' => 1]);
set_availability($debate->cmid, tree_all([cond_group($groups['Blended'])]));
$dataex = add_mod('assign', $S(4), ['name' => 'In class: guided data exercise (pairs, three observations)',
    'intro' => $texts['dataex_intro'], 'assignsubmission_onlinetext_enabled' => 1, 'assignsubmission_file_enabled' => 0,
    'grade' => 0, 'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionsubmit' => 1]);
set_availability($dataex->cmid, tree_all([cond_group($groups['Blended'])]));

// 5 Elaborate
$bs = h5p($S(5), 'M3-13_Elaborate_BranchingScenario_DigitalByDefault', 'Scenario: digital by default - who is left out?', $texts['h5p_intro']['M3-13'], false);
$mandatory[5] = [$bs->cmid];
$ptdt = add_mod('assign', $S(5), ['name' => 'Practical task: Digital Governance Comparison Brief',
    'intro' => $texts['ptdt_full'], 'assignsubmission_file_enabled' => 1, 'assignsubmission_onlinetext_enabled' => 0,
    'assignsubmission_file_maxfiles' => 1, 'assignsubmission_file_filetypes' => '.pdf',
    'grade' => 100, 'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionsubmit' => 1]);
set_availability($ptdt->cmid, tree_all([cond_group($groups['Blended'])]));
$mooc = add_mod('assign', $S(5), ['name' => 'Practical task (MOOC variant): Digital Governance Comparison Brief',
    'intro' => $texts['ptdt_mooc'], 'assignsubmission_onlinetext_enabled' => 1, 'assignsubmission_file_enabled' => 1,
    'assignsubmission_file_maxfiles' => 1, 'assignsubmission_file_filetypes' => '.pdf',
    'grade' => 100, 'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionusegrade' => 1, 'completionpassgrade' => 1]);
set_availability($mooc->cmid, tree_all([cond_group($groups['MOOC'])]));

// 6 Evaluate - final quiz is created by build_quiz.php (question bank import); reflection here
$scaleid = $DB->insert_record('scale', (object) ['courseid' => $course->id, 'userid' => get_admin()->id,
    'name' => 'GDTD Pass/Fail', 'scale' => 'Fail,Pass', 'description' => 'Pass/fail scale for the Module 3 reflection',
    'descriptionformat' => FORMAT_HTML, 'timemodified' => time()]);
$refl = add_mod('assign', $S(6), ['name' => 'Reflection: transfer to your own country (pass/fail)',
    'intro' => $texts['reflection'], 'assignsubmission_onlinetext_enabled' => 1, 'assignsubmission_file_enabled' => 0,
    'grade' => -$scaleid, 'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionusegrade' => 1, 'completionpassgrade' => 1]);
$mandatory[6] = [$refl->cmid];

// 7 Closing
$results = add_mod('feedback', $S(7), ['name' => 'Results form: your feedback on Module 3', 'intro' => $texts['results_intro'],
    'anonymous' => 1, 'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionsubmit' => 1]);
$fbgen->create_item_multichoice($results, ['name' => 'Overall, how useful was Module 3 for you?', 'label' => 'useful',
    'values' => "Not useful\nSomewhat useful\nUseful\nVery useful", 'required' => 1]);
$fbgen->create_item_numeric($results, ['name' => 'About how many hours did you spend on the module?', 'label' => 'hours',
    'rangefrom' => 0, 'rangeto' => 20, 'required' => 1]);
$fbgen->create_item_textarea($results, ['name' => 'Which activity helped you most, and why?', 'label' => 'best', 'required' => 0]);
$fbgen->create_item_textarea($results, ['name' => 'Where did you get stuck or stop? What should we improve?', 'label' => 'improve', 'required' => 0]);
$mc = add_mod('page', $S(7), ['name' => 'Your micro-credential: Digital Transformation and Global Governance',
    'intro' => '', 'content' => $texts['microcredential_page'], 'contentformat' => FORMAT_HTML,
    'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionview' => 1]);
$mandatory[7] = [$results->cmid, $mc->cmid];

// ---------------------------------------------------------------- restrictions between phases
// Phase n opens when the everyone-activities of phase n-1 are complete.
for ($n = 2; $n <= 7; $n++) {
    $conds = array_map('cond_completion', $mandatory[$n - 1]);
    if ($n == 6) {
        // after Elaborate: the brief of your own group must be submitted/passed
        $conds[] = tree_any([cond_completion($ptdt->cmid), cond_completion($mooc->cmid)]);
    }
    set_subsection_availability($subsec[$n]['cm'], tree_all($conds));
}
rebuild_course_cache($course->id, true);
out('Access restrictions set (each 5E phase opens after the previous one)');

// ---------------------------------------------------------------- rubric (PTDT)
function make_rubric($cmid, array $criteria, $name) {
    $context = context_module::instance($cmid);
    $gm = get_grading_manager($context, 'mod_assign', 'submissions');
    $gm->set_active_method('rubric');
    $controller = $gm->get_controller('rubric');
    $data = new stdClass();
    $data->name = $name;
    $data->description_editor = ['text' => 'PTDT_M3_DigitalGovernanceComparisonBrief v1.0 (04.11.2026). Level points = criterion weight x 100% / 80% / 60% / 0%, so the total converts directly into a percentage.', 'format' => FORMAT_HTML];
    $data->status = gradingform_controller::DEFINITION_STATUS_READY;
    $crit = [];
    $i = 1;
    foreach ($criteria as [$desc, $weight, $levels]) {
        $lv = [];
        $j = 1;
        // levels: Insufficient, Sufficient, Good, Excellent (ascending score)
        foreach ([[0, 3], [0.6, 2], [0.8, 1], [1.0, 0]] as [$factor, $li]) {
            $lv["NEWID$j"] = ['score' => round($weight * $factor, 2), 'definition' => $levels[$li], 'definitionformat' => FORMAT_PLAIN];
            $j++;
        }
        $crit["NEWID$i"] = ['sortorder' => $i, 'description' => $desc, 'descriptionformat' => FORMAT_PLAIN, 'levels' => $lv];
        $i++;
    }
    $data->rubric = ['criteria' => $crit, 'options' => [
        'sortlevelsasc' => 1, 'lockzeropoints' => 1, 'alwaysshowdefinition' => 1, 'showdescriptionteacher' => 1,
        'showdescriptionstudent' => 1, 'showscoreteacher' => 1, 'showscorestudent' => 1, 'enableremarks' => 1,
        'showremarksstudent' => 1]];
    $controller->update_definition($data);
}
$R = $texts['rubric'];
make_rubric($ptdt->cmid, $R, 'PTDT rubric: Digital Governance Comparison Brief (6 criteria)');
make_rubric($mooc->cmid, [$R[0], $R[1], $R[3]], 'PTDT rubric, MOOC variant (criteria 1, 2, 4)');
out('Rubrics created (6 criteria / MOOC 3 criteria, 4 levels)');

// pass grade 70% for the MOOC variant
$gi = grade_item::fetch(['itemtype' => 'mod', 'itemmodule' => 'assign', 'iteminstance' => $mooc->id, 'courseid' => $course->id]);
$gi->gradepass = 70;
$gi->update();
$gi = grade_item::fetch(['itemtype' => 'mod', 'itemmodule' => 'assign', 'iteminstance' => $refl->id, 'courseid' => $course->id]);
$gi->gradepass = 2; // "Pass" on the Fail,Pass scale
$gi->update();

// ---------------------------------------------------------------- gradebook categories
$top = grade_category::fetch_course_category($course->id);
$top->aggregation = GRADE_AGGREGATE_WEIGHTED_MEAN;
$top->update();
$cats = [];
foreach ($texts['grade_categories'] as $key => [$fullname, $weight]) {
    $c = new grade_category(['courseid' => $course->id, 'fullname' => $fullname, 'aggregation' => GRADE_AGGREGATE_WEIGHTED_MEAN], false);
    $c->insert();
    $c->load_grade_item();
    $c->grade_item->aggregationcoef = $weight;
    $c->grade_item->update();
    $cats[$key] = $c;
}
$practice = new grade_category(['courseid' => $course->id, 'fullname' => 'M3 practice (H5P)', 'aggregation' => GRADE_AGGREGATE_MEAN,
    'parent' => $cats['M3']->id], false);
$practice->insert();
$practice->load_grade_item();
$practice->grade_item->aggregationcoef = 20;
$practice->grade_item->update();
foreach (grade_item::fetch_all(['courseid' => $course->id, 'itemtype' => 'mod']) ?: [] as $item) {
    if ($item->itemmodule === 'h5pactivity') {
        $item->set_parent($practice->id);
    } else if ($item->itemmodule === 'assign' && (int) $item->iteminstance === (int) $ptdt->id) {
        $item->set_parent($top->id);
        $item->aggregationcoef = 10; // 10% of the final course grade (PTDT)
        $item->update();
    } else if ($item->itemmodule === 'assign' && (int) $item->iteminstance === (int) $mooc->id) {
        $item->set_parent($cats['M3']->id);
        $item->aggregationcoef = 0; // MOOC-only, counts for the badge, not for the GDTD-501 grade
        $item->update();
    } else if ($item->itemmodule === 'assign' && (int) $item->iteminstance === (int) $refl->id) {
        $item->set_parent($cats['M3']->id);
        $item->aggregationcoef = 20;
        $item->update();
    }
}
out('Gradebook: one category per module; M3 practical task = 10% of the course grade');

// ---------------------------------------------------------------- save ids for the next scripts
$state = ['courseid' => $course->id, 'evaluate_section' => $S(6), 'closing_section' => $S(7),
    'mandatory' => $mandatory, 'mooc_cmid' => $mooc->cmid, 'refl_cmid' => $refl->cmid, 'ptdt_cmid' => $ptdt->cmid,
    'groups' => $groups, 'subsections' => $subsec];
set_config('buildstate', json_encode($state), 'local_gdtd501');
out('State saved. Next: build_quiz.php, then build_badge.php');
