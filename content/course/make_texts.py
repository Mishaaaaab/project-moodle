"""Course texts for build_course.php -> texts.json.

Objectives, outcomes, task text, rubric and micro-credential text are copied word for word
from MPT_M3 v1.0, PTDT_M3 v1.0 and M3_QuestionBank DRAFT v0.1 (Module 3 package, UKZ, AGILE).
Texts marked "course team" are short navigation/instruction texts written for this Moodle course.
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def p(*paras):
    return "".join(f"<p>{x}</p>" for x in paras)


def ul(items):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def ol(items):
    return "<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"


CREDIT = ('Module 3 content: Prof. Dr. Dukagjin Leka and Dr. Sc. Berat Dermaku, Public University "Kadri Zeka" (UKZ), '
          'AGILE project (Twin Green &amp; Digital Transition). eTextbook chapter (package C6): Selim Daku, Dukagjin Leka '
          'and Refik Ramadani.')

LO_OBJ = [
    "<strong>LO-Obj 1</strong> — Understand the concepts of digitisation, digitalisation and digital transformation and how they reshape public administration, international organisations and diplomatic institutions. (Understand)",
    "<strong>LO-Obj 2</strong> - Identify the main actors, forums and frameworks of global digital governance (multistakeholder model, ITU, WSIS/IGF, UN Global Digital Compact, OECD, EU Digital Decade). (Remember/Understand)",
    "<strong>LO-Obj 3</strong> - Compare national approaches to digital government using international indicators and policy documents. (Analyse)",
    "<strong>LO-Obj 4</strong> - Assess the inclusion, rights and sustainability implications of digital transformation, including the gender digital divide. (Evaluate)",
]
LO = [
    "<strong>LO-1</strong>: Explain, with one example each, the difference between digitisation, digitalisation and digital transformation, and describe two ways digital transformation changes the work of a ministry of foreign affairs or an international organisation.",
    "<strong>LO-2</strong>: Compare the digital government of two countries using the UN E-Government Development Index and its three components (online services, telecommunications infrastructure, human capital), and interpret the main differences.",
    "<strong>LO-3</strong>: Assess one inclusion or governance risk of digital transformation (e.g. the gender digital divide, data protection, platform dependence) and justify 2–3 policy recommendations in a short policy brief.",
]
COMPLETION = [
    "All mandatory activities in the five 5E phases completed.",
    "Final test passed with at least 70% (proposed WP3 threshold).",
    "Practical task (MOOC variant) completed according to the rubric.",
    "Reflection on transfer to own practice submitted (pass/fail).",
]
MICRO = ("Micro-credential: Digital Transformation and Global Governance confirms the achievement of competence in digital "
         "governance analysis. The participant is able to compare how two countries organise digital government using the "
         "UN E-Government Development Index and to identify an inclusion risk of digital transformation. Award conditions: "
         "passing the final activity, completing the reflection and meeting the rubric/quiz criteria at a minimum of 70%. "
         "Level: Intermediate. Workload: 2–3 hours.")


def shell(code, title, links):
    return {
        "name": f"{code} · {title}",
        "summary": p(f"<strong>{code} — {title}</strong>",
                     "Objectives, outcomes and activities will be added from this module's Module Planner (MPT).")
                   + "<p><strong>Links to other modules:</strong></p>" + ul(links)
                   + p("<em>Coming soon.</em>"),
    }


texts = {
    "course_summary": p(
        "<strong>Gender and Digital Transformation in Diplomacy (GDTD-501)</strong> · 5 ECTS · Bachelor (3rd/4th year) / Master (1st year) · blended delivery.",
        'Public University "Kadri Zeka" (UKZ) · AGILE project — Twin Green &amp; Digital Transition. Modules M1–M5, M9 and M10. Module 3 is also MOOC1-M3 of MOOC-1 "Foundations of Green, Sustainable &amp; Digital Transformation" and part of package C6.',
        CREDIT,
        "The course is not opened to guests until the licence terms of the Module 3 package are confirmed with the lecturer."),
    "groups": {
        "Blended": "Students in the blended GDTD-501 course: pre-class, in-class and post-class activities.",
        "MOOC": "Self-paced learners of MOOC-1 (MOOC1-M3): 5E phases, MOOC variant of the practical task, micro-credential.",
        "Debate group A": "Structured debate (slide 19), Group A: states and the UN.",
        "Debate group B": "Structured debate (slide 19), Group B: multistakeholder.",
    },
    "sections": {
        "1": shell("M1", "Introduction to Gender, Technology, and Diplomacy",
                   ["Prepares for M3: Module 3 uses the basic concepts of technology in international relations introduced in M1."]),
        "2": shell("M2", "Gender Perspectives in International Relations",
                   ["Prepares for M3: Module 3 applies the gender lens from M2 to the digital divide and to digital policy."]),
        "3": {
            "name": "M3 · Digital Transformation and Global Governance",
            "summary": (
                p("<strong>Module 3: Digital Transformation and Global Governance</strong> · also MOOC1-M3 (MOOC-1) and package C6.",
                  "This module moves the course from gender perspectives in international relations (Module 2) to the digital side of the twin transition. It explains what digital transformation means for states, public administrations, international organisations and diplomatic institutions, and how the digital domain itself is governed at global level.")
                + "<p><strong>Learning objectives</strong> — upon engaging with this module, students will work toward the following objectives (Bloom's action verbs):</p>"
                + ul(LO_OBJ)
                + "<p><strong>Learning outcomes</strong> — upon successful completion of this module, students will be able to:</p>"
                + ul(LO)
                + p("<strong>Workload:</strong> ~12–13 study hours (≈0.5 ECTS) in the blended format (pre-class 40 min, in-class 2 h, post-class 3–4 h + 25 min); 2–3 h in the self-paced MOOC format.",
                    "<strong>Builds on:</strong> M1 (basic concepts of technology in international relations) and M2 (the gender lens). "
                    "<strong>Prepares for:</strong> M4 (digital diplomacy tools), M5 (the gender digital divide in depth), M9 (global frameworks from a gender-responsive perspective), M10 (the policy brief format is reused in the final policy design project).",
                    "<strong>How to work through it:</strong> the seven parts below follow the 5E model. Each part opens when the previous one is complete. Blended group: parts 2–3 before class, part 4 in class, parts 5–6 after class.",
                    f"<small>{CREDIT}</small>")),
        },
        "4": shell("M4", "Digital Diplomacy and E-Diplomacy",
                   ["Builds on M3: the transformation of ministries and IOs is developed into concrete digital diplomacy tools."]),
        "5": shell("M5", "Gender Equality in Digital Spaces",
                   ["Builds on M3: the gender digital divide introduced in M3 is analysed in depth."]),
        "6": shell("M9", "International Organizations and Gender-Responsive Digital Governance",
                   ["Builds on M3: global frameworks (UN GDC, EU Digital Decade) are revisited from a gender-responsive perspective."]),
        "7": shell("M10", "Policy Design and Future Trends",
                   ["Builds on M3: the policy brief format from M3 is reused in the final policy design project."]),
    },
    "qa_forum": p("Ask questions about the course content, the tasks or Moodle here. Check whether your question has already been answered before posting."),
    "how_page": (
        p("<strong>How this course works</strong>")
        + ul([
            "<strong>Seven modules:</strong> M1–M5, M9 and M10. Module 3 is available in full; the other modules show their links and will open later.",
            "<strong>Two ways to study:</strong> the <em>Blended</em> group combines classes at UKZ with online work; the <em>MOOC</em> group studies Module 3 self-paced. Moodle shows each group its own activities.",
            "<strong>5E structure of Module 3:</strong> Introduction → Engage → Explore → Explain → Elaborate → Evaluate → Closing. Each part opens when the previous one is complete; the progress ticks next to each activity show what is still open.",
            "<strong>Assessment in Module 3:</strong> practical task (Digital Governance Comparison Brief, graded with a rubric; 10% of the course grade), final test (pass mark 70%), reflection (pass/fail). Interactive H5P activities are practice.",
            "<strong>Micro-credential:</strong> MOOC learners who meet the four completion conditions receive the badge <em>Digital Transformation and Global Governance</em>.",
            "<strong>Help:</strong> use the Q&amp;A forum. Course language: English.",
        ])
        + p(f"<small>{CREDIT} Interactive elements were adapted for Moodle with the help of large language models and checked against the package.</small>")),
    "m3_phases": [
        {"name": "3.1 Introduction", "summary": p("Goal, outcome and completion criteria of the module; expectations survey.")},
        {"name": "3.2 Engage", "summary": p("<em>Blended: pre-class (40 min, together with 3.3).</em>", "Which public service did you last use online, and who made it possible? Start with the opening question and a mini-diagnosis (not graded).")},
        {"name": "3.3 Explore", "summary": p("<em>Blended: pre-class.</em>", "Explore the key concepts: association cloud, 8 concept flashcards, three levels of change, and two e-government portals.")},
        {"name": "3.4 Explain", "summary": p("<em>Blended: in class (2 h).</em>", "Interactive lecture, eTextbook chapter and practice activities on frameworks, milestones, the EGDI and the gender digital divide; checkpoint quiz Q4–Q7. Blended group: structured debate and guided data exercise.")},
        {"name": "3.5 Elaborate", "summary": p("<em>Blended: post-class (3–4 h).</em>", "Apply what you learned: branching scenario \"digital by default\" and the practical task Digital Governance Comparison Brief (Blended: full version; MOOC: MOOC variant).")},
        {"name": "3.6 Evaluate", "summary": p("<em>Blended: post-class (25 min).</em>", "Final test (6 questions, pass mark 70%) and a short reflection (pass/fail).")},
        {"name": "3.7 Closing", "summary": p("Results form and the micro-credential <em>Digital Transformation and Global Governance</em>.")},
    ],
    "m3_glance": (
        p("<strong>Main outcome (MOOC1-M3):</strong> The learner compares how two countries organise digital government using the UN EGDI and identifies one inclusion risk of digital transformation.",
          "<strong>Level:</strong> Intermediate (application, case comparison). <strong>Workload:</strong> 2–3 h (MOOC); ~12–13 h in the blended course.")
        + "<p><strong>Learning outcomes</strong></p>" + ul(LO)
        + "<p><strong>Completion conditions</strong></p>" + ol(COMPLETION)
        + p("Meeting these conditions awards the micro-credential badge <em>Digital Transformation and Global Governance</em>.",
            f"<small>{CREDIT}</small>")),
    "expect_intro": p("Three quick questions before you start. Your answers help us adapt the module (course team)."),
    "results_intro": p("The results form from the Module Planner: tell us how the module worked for you. Answers are anonymous."),
    "cloud_intro": p("<strong>Association cloud.</strong> What comes to mind when you hear <em>digital governance</em>? Choose <strong>3 to 5 words</strong> from the closed list. After you answer you will see the class cloud."),
    "cloud_words": ["Digitisation", "Digitalisation", "Digital transformation", "Once-only principle", "Interoperability",
                    "Digital identity", "Data exchange", "Platforms", "Cloud", "Artificial intelligence",
                    "Multistakeholder", "Multilateral", "Digital divide", "Inclusion", "Data protection", "E-waste"],
    "h5p_intro": {
        "M3-01": p("Watch the video and answer the questions in it. Not graded. Source: Video Intro (Engage), questions Q1–Q3."),
        "M3-15": p("Opening question and three true/false questions (Q1–Q3). Not graded: the feedback explains each answer."),
        "M3-02": p("Eight concept → explanation cards (slides 6, 8–10, 15; C6 eTextbook)."),
        "M3-03": p("Drag each consular service into the right level of change (slide 6; questions Q4, Q14)."),
        "M3-04": p("Compare the Estonian and Kosovo state portals: what is different?"),
        "M3-05": p("The 24-slide lecture with five \"check your understanding\" questions (slides 6, 9, 10, 15, 16)."),
        "M3-06": p("Video \"Who governs the digital world?\" with two question stops (Q7, Q11) and a link to the milestones slide."),
        "M3-07": p("Put five milestones of global digital governance in order (slide 11)."),
        "M3-08": p("Actor map: multistakeholder or multilateral? (slide 10)"),
        "M3-09": p("Open the hotspots on the EGDI diagram: components, 2024 data for Estonia and Albania, and the limits of the index (slide 15; eTextbook table 1.3)."),
        "M3-10": p("EU Digital Decade targets (slide 13; eTextbook table 1.2)."),
        "M3-11": p("Checkpoint quiz Q4–Q7: practice mode, feedback after every answer. Question bank DRAFT v0.1."),
        "M3-12": p("The C6 eTextbook chapter, sections 1.2.1–1.4, with one comprehension question at the end of each section."),
        "M3-13": p("You are the analyst: the ministry moves consular services to digital by default. Each branch shows who is left out (slides 9, 14, 16; Q12; X-Road case)."),
        "M3-14": p("The three levels of the digital divide and the gender lens (slide 16)."),
    },
    "debate_intro": (
        p("<strong>Structured debate (slide 19, 30 minutes):</strong> \"Who should govern the digital domain: states, the UN or multistakeholder forums?\"")
        + ul(["<strong>Group A: states and the UN</strong> — legitimacy, sovereignty, equal voice for small states, enforceable commitments.",
              "<strong>Group B: multistakeholder</strong> — expertise, speed, inclusion of civil society and the technical community, an open Internet."])
        + p("Each group posts its opening arguments here (5 minutes preparation, 3 minutes opening each), then the class maps the arguments to the frameworks on slides 10–13.",
            "<strong>Debrief:</strong> Whose voices are missing in each model? Where are women and young people in these processes?")),
    "dataex_intro": (
        p("<strong>Guided data exercise (slide 18): work in pairs · 30 minutes · UN E-Government Knowledgebase.</strong>")
        + ol(["<strong>Choose</strong> Kosovo or Albania, and one EU member state.",
              "<strong>Collect</strong> EGDI, OSI, TII and HCI for both countries.",
              "<strong>Compare:</strong> find the biggest gap between the two countries.",
              "<strong>Explain:</strong> link it to one concept from this module.",
              "<strong>Share</strong> three observations with the class."])
        + p("Tip: note the survey year and the source of every number. If Kosovo is not covered by the survey, explain why and use national or EU benchmark data instead.",
            "Submit your three observations (one submission per student; write your partner's name).")),
    "ptdt_full": (
        p("<strong>Task 1: Digital Governance Comparison Brief</strong> · Individual assignment · Weight: 10% · Time estimate: 3–4 hours (self-paced, post-class).",
          "<strong>CONTEXT / SCENARIO:</strong> Kosovo's Ministry of Foreign Affairs and Diaspora is preparing its position for a regional meeting on digital cooperation in the Western Balkans, linked to the EU Digital Decade targets and the UN Global Digital Compact. You work as a junior policy analyst. The minister's cabinet asks for a short, evidence-based brief: how does the country's digital government compare with a reference country, what is the most important inclusion or governance risk, and what should the ministry recommend?",
          "<strong>WHAT TO DO (STEPS):</strong>")
        + ol([
            "Choose two countries. Country A: Kosovo, Albania or another Western Balkan / partner country. Country B: one EU member state (e.g. Estonia, Denmark or Greece). Justify the choice in 2–3 sentences.",
            "Collect the data. From the UN E-Government Survey 2024 (UN E-Government Knowledgebase), record the EGDI and its three components (Online Services Index, Telecommunications Infrastructure Index, Human Capital Index) for both countries. If a country is not covered by the survey, explain why and use the closest available indicators (e.g. national statistics, EU eGovernment Benchmark).",
            "Read the strategies. Identify the national digital strategy (or digital agenda) of each country and note 2–3 priorities of each.",
            "Compare. Present the indicators in one table and explain the 3 most important differences. Link each difference to a concept from Module 3 (e.g. digital public infrastructure, interoperability, once-only principle, human capital).",
            "Assess one risk. Choose ONE inclusion or governance risk and analyse it for Country A: the gender digital divide (access, skills or participation in digital policymaking), data protection, dependence on foreign platforms, or the environmental footprint of digitalisation. Use at least one gender-disaggregated or inclusion indicator where available (e.g. ITU, OECD, national statistics).",
            "Connect to global governance. Explain how ONE international framework (UN Global Digital Compact, EU Digital Decade / Digital Compass, European Declaration on Digital Rights and Principles, or the IGF process) is relevant to the risk you chose.",
            "Recommend. Write 2–3 concrete, feasible recommendations for the ministry, each with the responsible actor and a measurable indicator of success.",
        ])
        + p("<strong>EXPECTED OUTPUT:</strong> A policy brief that a non-specialist decision-maker can read in five minutes: a one-paragraph summary, a comparison table, the risk analysis, and the recommendations. The work must clearly apply Module 3 concepts rather than only describe the two countries.",
            "<strong>Deliverable format:</strong> Policy brief: max 1,500 words (excluding table and references), PDF, using the Policy Brief Template. Structure: Summary – Comparison table – Risk analysis – Link to global framework – Recommendations – References (APA 7, at least 5 sources, at least 1 academic). File name: <code>M3_&lt;surname&gt;_DigitalGovernanceBrief.pdf</code>. Collect the EGDI data yourself from the UN E-Government Survey 2024.",
            "<strong>Learning outcomes:</strong> LO-1, LO-2, LO-3. <strong>Assessment:</strong> rubric with 6 criteria (see below). Source: PTDT_M3_DigitalGovernanceComparisonBrief v1.0, 04.11.2026.")),
    "ptdt_mooc": (
        p("<strong>Digital Governance Comparison Brief — MOOC variant (MOOC-1, self-study)</strong> · about 1.5 hours.",
          "<strong>Scenario:</strong> You work as a junior policy analyst at Kosovo's Ministry of Foreign Affairs and Diaspora. The minister's cabinet asks for a short, evidence-based brief on how the country's digital government compares with a reference country.",
          "Learners complete steps 1, 2, 4 and 7 only, with one recommendation, in 500–700 words:")
        + ol([
            "<strong>Step 1 — Choose two countries.</strong> Country A: Kosovo, Albania or another Western Balkan / partner country. Country B: one EU member state (e.g. Estonia, Denmark or Greece). Justify the choice in 2–3 sentences.",
            "<strong>Step 2 — Collect the data.</strong> Record the EGDI and its three components (OSI, TII, HCI) for both countries from the UN E-Government Survey 2024. The eTextbook chapter (section 1.2.5, table 1.3) gives the 2024 values for Estonia and Albania. If a country is not covered by the survey, explain why.",
            "<strong>Step 4 — Compare.</strong> Present the indicators in one table and explain the 3 most important differences, each linked to a Module 3 concept.",
            "<strong>Step 7 — Recommend.</strong> Write ONE concrete, feasible recommendation for the ministry, with the responsible actor and a measurable indicator of success.",
        ])
        + p("<strong>Submission:</strong> paste your brief as online text or upload one PDF. <strong>Assessment:</strong> the same rubric, scaled to criteria 1, 2 and 4. Pass condition for the MOOC micro-credential: at least 70% on these criteria.")),
    "reflection": (
        p("<strong>Reflection (Evaluate, pass/fail, mandatory)</strong>",
          "In 1-2 sentences: Name one public or diplomatic service in your own country that could be improved through digital transformation, and one group of people who might be left out if it went \"digital only\". What would you do about it?",
          "<strong>Pass criterion:</strong> the answer names a concrete service AND a concrete group at risk AND one measure.")),
    "microcredential_page": (
        p("<strong>Micro-credential: Digital Transformation and Global Governance</strong>", MICRO)
        + "<p><strong>Completion conditions</strong></p>" + ol(COMPLETION)
        + p("The badge is awarded automatically when the conditions are met. You can see it in your profile under <em>Badges</em>.",
            "<small>Badge image: made by the course team (decorative).</small>")),
    "rubric": [
        ["Data and comparison table (20%)", 20, [
            "All EGDI values and components correct, sourced and dated; clear table.",
            "Values correct with minor omissions in sources.",
            "Some values missing or not sourced.",
            "Data missing, wrong or not sourced."]],
        ["Comparison using concepts (25%)", 25, [
            "Three key differences, each explained with a precise Module 3 concept.",
            "Differences explained; concepts used, some loosely.",
            "Mostly descriptive; few concepts.",
            "Description only; no concepts."]],
        ["Risk analysis incl. gender/inclusion (20%)", 20, [
            "Risk clearly defined, supported by disaggregated evidence, causes and effects analysed.",
            "Risk defined and supported with some evidence.",
            "Risk named with little evidence.",
            "No clear risk or no evidence."]],
        ["Recommendations (20%)", 20, [
            "2–3 specific, feasible measures with actor and measurable indicator.",
            "Feasible measures; indicators partly missing.",
            "General measures without actor or indicator.",
            "No recommendations or not linked to analysis."]],
        ["Global framework (5%)", 5, [
            "Framework accurately described and clearly linked to the risk.",
            "Framework correct; link partly explained.",
            "Framework named only.",
            "Missing or wrong."]],
        ["Structure, clarity, sources (10%)", 10, [
            "Concise, follows the template, correct APA 7, ≥5 sources.",
            "Clear; minor citation errors.",
            "Hard to follow in places; several citation errors.",
            "Unstructured; sources missing."]],
    ],
    "grade_categories": {
        "M1": ["M1 Introduction to Gender, Technology, and Diplomacy (placeholder)", 12],
        "M2": ["M2 Gender Perspectives in International Relations (placeholder)", 12],
        "M3": ["M3 Digital Transformation and Global Governance", 18],
        "M4": ["M4 Digital Diplomacy and E-Diplomacy (placeholder)", 12],
        "M5": ["M5 Gender Equality in Digital Spaces (placeholder)", 12],
        "M9": ["M9 International Organizations and Gender-Responsive Digital Governance (placeholder)", 12],
        "M10": ["M10 Policy Design and Future Trends (placeholder)", 12],
    },
    "microcredential": MICRO,
}

# rubric levels in the order the PHP script expects: [Excellent, Good, Sufficient, Insufficient]
with open(os.path.join(HERE, "texts.json"), "w", encoding="utf-8") as f:
    json.dump(texts, f, ensure_ascii=False, indent=1)
print("texts.json written:", len(json.dumps(texts)), "chars")
