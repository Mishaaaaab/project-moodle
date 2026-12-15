"""Build all Module 3 H5P packages into content/h5p/build/.

Usage:
  python build_all.py                      # all elements that need no video
  python build_all.py --engage-video PATH --explain-video PATH   # + the two Interactive Videos
                     [--engage-vtt PATH] [--explain-vtt PATH]

Every text below is taken from the Module 3 package (slides, eTextbook chapter,
question bank); the source is named in each element's description.
"""
import argparse
import html
import json
import os
import re

import docx

from h5plib import Builder, Libraries, Package, sub

HERE = os.path.dirname(os.path.abspath(__file__))
H5P = os.path.dirname(HERE)
ASSETS = os.path.join(H5P, "assets")
BUILD = os.path.join(H5P, "build")
DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads")
TEXTBOOK = os.path.join(DOWNLOADS, "M3_LectureText_eTextbook_DigitalTransformationGlobalGovernance.docx")
SLIDES_MD = os.path.join(H5P, "..", "..", "..", "src", "M3_DigitalTransformationGlobalGovernance_Slides.md")

LIBS = Libraries()
REPORT = []  # rows for the mapping table


def p(text):
    return f"<p>{html.escape(text, quote=False)}</p>"


def mc(question, answers, feedback, title):
    """Multiple choice; answers = list of (text, correct). Feedback shown after every answer."""
    return sub("H5P.MultiChoice", {
        "question": p(question),
        "answers": [{"text": f"<div>{html.escape(t, quote=False)}</div>", "correct": c,
                     "tipsAndFeedback": {"tip": "", "chosenFeedback": "", "notChosenFeedback": ""}}
                    for t, c in answers],
        "overallFeedback": [{"from": 0, "to": 100, "feedback": feedback}],
        "behaviour": {"enableRetry": True, "enableSolutionsButton": True, "type": "single",
                      "singlePoint": True, "randomAnswers": True, "passPercentage": 100},
    }, title)


def truefalse(question, correct, fb_right, fb_wrong, title):
    return sub("H5P.TrueFalse", {
        "question": p(question),
        "correct": "true" if correct else "false",
        "behaviour": {"enableRetry": True, "enableSolutionsButton": True,
                      "feedbackOnCorrect": fb_right, "feedbackOnWrong": fb_wrong},
    }, title)


def save(code, title, main, params_in, pkg, phase, source, lo, gender=False, graded=False):
    b = Builder(LIBS)
    params = b.build_params(main, params_in)
    out = os.path.join(BUILD, f"{code}.h5p")
    pkg.write(out, LIBS, params, b.used, extra_title=title)
    REPORT.append({"code": code, "title": title, "type": main, "phase": phase, "source": source,
                   "lo": lo, "gender": gender, "graded": graded,
                   "size_kb": round(os.path.getsize(out) / 1024)})
    print(f"  {code}.h5p  {main:<26} {os.path.getsize(out)//1024:>6} KB  {title}")


# ---------------------------------------------------------------------------
# Question bank (wording copied word for word; $ removed)
# ---------------------------------------------------------------------------
QB = {
    1: ("Scanning paper archives into PDF files is the same as digital transformation.", False,
        "Scanning is digitisation: information is converted into digital form. Digital transformation changes how an organisation works and delivers its services."),
    2: ("Global Internet governance is managed by a single UN agency.", False,
        "Many actors are involved: states, the ITU, the Internet Governance Forum, technical bodies, companies and civil society. This is called the multistakeholder model."),
    3: ("Globally, fewer women than men use the Internet.", True,
        "ITU data show a persistent gender gap in Internet use, larger in low-income countries. This is one dimension of the gender digital divide."),
}
QB_MC = {
    4: ("Which example best describes digitalisation?",
        [("Scanning paper visa forms into PDF files", False),
         ("Replacing counter queues with an online visa application that is processed digitally", True),
         ("Buying new computers for an embassy", False),
         ("Printing an e-mail to archive it", False)],
        "Digitalisation uses digital technology to change a process. Scanning is only digitisation; buying hardware alone changes no process."),
    5: ("What does the \"once-only\" principle mean?",
        [("Each public service can be used only once per year", False),
         ("Citizens and businesses provide the same information to public administrations only once", True),
         ("Each ministry may have only one website", False),
         ("A digital signature can be used only once", False)],
        "Under the once-only principle, administrations re-use data they already hold (with safeguards) instead of asking people for it again."),
    6: ("What is Estonia's X-Road?",
        [("A national social network for citizens", False),
         ("A data-exchange layer that lets public and private information systems exchange data securely", True),
         ("A motorway toll system", False),
         ("The national cybersecurity agency", False)],
        "X-Road is a classic example of digital public infrastructure: it connects databases so services can share data securely."),
    7: ("Which process created the Internet Governance Forum (IGF)?",
        [("The Treaty of Lisbon", False),
         ("The World Summit on the Information Society (Tunis Agenda, 2005)", True),
         ("The G7 summit", False),
         ("The Paris Agreement", False)],
        "The IGF was established by the WSIS Tunis Agenda (2005) as a multistakeholder forum convened by the UN Secretary-General."),
    11: ("What does the \"multistakeholder\" model of digital governance mean?",
         [("Only states take decisions", False),
          ("Only technology companies set the rules", False),
          ("Governments, the private sector, civil society and the technical community take part in shaping policy", True),
          ("Only the United Nations decides", False)],
         "The multistakeholder model, promoted by WSIS and the IGF, brings several groups of actors into policy dialogue. It is often contrasted with purely multilateral (state-only) decision-making."),
}


def qb_mc(n):
    q, answers, fb = QB_MC[n]
    return mc(q, answers, fb, f"Q{n}")


# ---------------------------------------------------------------------------
# Elements
# ---------------------------------------------------------------------------
def e02_dialog_cards():
    cards = [
        ("Digitisation", "Converting information from analogue to digital form. Example: scanning paper visa forms into PDF files."),
        ("Digitalisation", "Using digital technology to change a process. Example: an online visa application that is processed digitally."),
        ("Digital transformation", "Organisation-wide change of services, structures and culture, built around data and users. Example: a ministry redesigns all consular services as one user-centred digital platform."),
        ("Once-only principle", "Citizens and businesses provide the same information to public administrations only once. Administrations re-use data they already hold (with safeguards) instead of asking people for it again."),
        ("Interoperability", "Systems of different institutions exchange data securely. Example: Estonia's X-Road, a data-exchange layer that connects the databases of public and private institutions."),
        ("Digital public infrastructure (DPI)", "Shared building blocks that many services can use, like roads for the digital state: digital identity, data exchange and digital payments."),
        ("Multistakeholder model", "Governments, private sector, civil society and the technical community shape policy together. Examples: the Internet Governance Forum (IGF), technical bodies managing the Internet's names and standards."),
        ("EGDI", "The UN E-Government Development Index combines three equally weighted indices: Online Services (OSI), Telecommunications Infrastructure (TII) and Human Capital (HCI). Score from 0 to 1. It shows capacity, not who actually uses services."),
    ]
    params = {
        "title": "<p>Key concepts of Module 3</p>",
        "description": p("Read the concept, think of your own explanation, then turn the card. "
                         "Sources: slides 6, 8, 9, 10, 15 and the C6 eTextbook chapter."),
        "dialogs": [{"text": f'<p style="text-align: center;"><strong>{html.escape(t)}</strong></p>',
                     "answer": f'<p style="text-align: center;">{html.escape(a)}</p>',
                     "tips": {}} for t, a in cards],
        "behaviour": {"enableRetry": True, "disableBackwardsNavigation": False, "scaleTextNotCard": False,
                      "randomCards": False},
    }
    save("M3-02_Explore_DialogCards", "M3 Explore: 8 key concepts (Dialog Cards)", "H5P.Dialogcards", params,
         Package("M3 Explore: 8 key concepts", "H5P.Dialogcards"), "Explore",
         "Slides 6, 8-10, 15; C6 eTextbook 1.2.1-1.2.4", "LO-1, LO-2")


def dnd(pkg_title, bg_file, size, zones, items, task_text, feedback_ok):
    """zones: list of (label, x%, y%, w_em, h_em, tip); items: list of (text, zone_index, x%, y%, w_em, h_em)."""
    pkg = Package(pkg_title, "H5P.DragQuestion")
    bg = pkg.image(os.path.join(ASSETS, bg_file))
    elements = []
    for text, _zone, x, y, w, h in items:
        elements.append({
            "type": sub("H5P.AdvancedText", {"text": f"<p>{html.escape(text)}</p>"}, text[:40]),
            "x": x, "y": y, "width": w, "height": h,
            "dropZones": [str(i) for i in range(len(zones))],
            "backgroundOpacity": 100, "multiple": False,
        })
    dropzones = []
    for zi, (label, x, y, w, h, tip) in enumerate(zones):
        dropzones.append({
            "label": f"<div>{html.escape(label)}</div>", "showLabel": False,
            "x": x, "y": y, "width": w, "height": h,
            "correctElements": [str(i) for i, it in enumerate(items) if it[1] == zi],
            "backgroundOpacity": 0,
            "tipsAndFeedback": {"tip": tip, "feedbackOnCorrect": "", "feedbackOnIncorrect": ""},
            "single": False, "autoAlign": True,
        })
    params = {
        "question": {"settings": {"background": bg, "size": {"width": size[0], "height": size[1]}},
                     "task": {"elements": elements, "dropZones": dropzones}},
        "overallFeedback": [{"from": 0, "to": 99, "feedback": "Not yet: check the definitions in the headers and try again."},
                            {"from": 100, "to": 100, "feedback": feedback_ok}],
        "behaviour": {"enableRetry": True, "enableCheckButton": True, "singlePoint": False,
                      "applyPenalties": False, "enableScoreExplanation": True, "dropZoneHighlighting": "dragging",
                      "autoAlignSpacing": 2, "enableFullScreen": True, "showScorePoints": True, "showTitle": True},
    }
    return pkg, params


def e03_dnd_levels():
    zy, zh = 43.0, 19.5
    zones = [("Digitisation", 1.5, zy, 17.4, zh, "Information is only converted into digital form."),
             ("Digitalisation", 34.5, zy, 17.4, zh, "One process is changed with digital technology."),
             ("Digital transformation", 67.5, zy, 17.4, zh, "The whole organisation and its services change.")]
    w, h = 13.4, 4.4
    xs = [1, 25.75, 50.5, 75.25]
    texts = [
        ("Scanning paper visa forms into PDF files", 0),
        ("An online visa application that is processed digitally", 1),
        ("Consular appointments moved online, with automatic status tracking", 1),
        ("A ministry redesigns all consular services as one user-centred digital platform", 2),
        ("Digitising the ministry's paper archives", 0),
        ("Visa form filled in online, routed to the officer and paid by card", 1),
        ("Services organised around user needs, re-using data the state already holds", 2),
    ]
    items = []
    for i, (t, z) in enumerate(texts):
        row, col = divmod(i, 4)
        items.append((t, z, xs[col], 1.5 + row * 13.5, w, h))
    pkg, params = dnd("M3 Explore: three levels of change (consular services)", "dnd_levels_bg.png", (900, 600),
                      zones, items, "", "Well done! Scanning is digitisation; an online, digitally processed "
                      "service is digitalisation; redesigning the whole organisation around data and users is "
                      "digital transformation.")
    save("M3-03_Explore_DragDrop_Levels", "M3 Explore: sort consular services into three levels of change",
         "H5P.DragQuestion", params, pkg, "Explore", "Slide 6; questions Q4, Q14; eTextbook 1.2.1", "LO-1")


def e08_dnd_actors():
    zones = [("Multistakeholder model", 2, 40.5, 26.4, 17.0, "Several groups of actors take part."),
             ("Multilateral model", 51, 40.5, 26.4, 17.0, "States negotiate and decide.")]
    texts = [("Internet Governance Forum (IGF)", 0),
             ("ITU (International Telecommunication Union)", 1),
             ("Technical bodies managing the Internet's names and standards", 0),
             ("UN General Assembly resolutions", 1),
             ("Global Digital Compact, negotiated by member states", 1)]
    w, h = 16.6, 3.6
    xs = [1.5, 34.5, 67.5]
    items = []
    for i, (t, z) in enumerate(texts):
        row, col = divmod(i, 3)
        items.append((t, z, xs[col], 2 + row * 13, w, h))
    pkg, params = dnd("M3 Explain: actor map of global digital governance", "dnd_actors_bg.png", (900, 560),
                      zones, items, "", "Correct. The IGF and technical bodies are examples of the multistakeholder "
                      "model; the ITU, UN General Assembly resolutions and the Global Digital Compact negotiated by "
                      "member states are multilateral. Most real arrangements mix the two models.")
    save("M3-08_Explain_DragDrop_ActorMap", "M3 Explain: actor map - multistakeholder or multilateral?",
         "H5P.DragQuestion", params, pkg, "Explain", "Slide 10; eTextbook 1.2.3", "LO-1 (LO-Obj 2)")


def e04_juxtaposition(shot_ee, shot_ks, date_label):
    pkg = Package("M3 Explore: two e-government portals", "H5P.ImageJuxtaposition")
    params = {
        "taskDescription": (f"<p>Compare two state portals: <strong>eesti.ee</strong> (Estonia) and "
                            f"<strong>e-Kosova</strong> (Kosovo). Move the slider. <strong>What is different?</strong> "
                            f"Look at how services are organised, how you log in (digital identity), language options "
                            f"and help for people who need assistance. Screenshots taken by the course team on {date_label}.</p>"),
        "imageBefore": {
            "imageBefore": sub("H5P.Image", {"file": pkg.image(shot_ee, "portal_estonia.png"),
                                             "alt": f"Screenshot of the Estonian state portal eesti.ee, {date_label}",
                                             "decorative": False}, "eesti.ee"),
            "labelBefore": f"Estonia: eesti.ee ({date_label})"},
        "imageAfter": {
            "imageAfter": sub("H5P.Image", {"file": pkg.image(shot_ks, "portal_kosovo.png"),
                                            "alt": f"Screenshot of the Kosovo state portal e-Kosova, {date_label}",
                                            "decorative": False}, "e-Kosova"),
            "labelAfter": f"Kosovo: e-Kosova ({date_label})"},
        "behavior": {"startingPosition": 50, "sliderOrientation": "horizontal"},
    }
    save("M3-04_Explore_ImageJuxtaposition_Portals", "M3 Explore: Estonia and Kosovo e-government portals",
         "H5P.ImageJuxtaposition", params, pkg, "Explore",
         "MPT Explore phase; team's own dated screenshots; eTextbook 1.3 (e-Kosova)", "LO-2")


def slide_texts():
    with open(SLIDES_MD, encoding="utf-8") as f:
        raw = f.read()
    slides = {}
    for block in raw.split("=== Slide ")[1:]:
        num, rest = block.split(" ===", 1)
        lines = [l for l in rest.strip().splitlines() if l and not l.startswith("[NOTES]") and not l.strip().isdigit()]
        slides[int(num)] = lines
    return slides


def e05_course_presentation():
    st = slide_texts()
    pkg = Package("M3 Explain: interactive lecture (24 slides)", "H5P.CoursePresentation")
    questions = {
        6: mc("A ministry redesigns all consular services as one user-centred digital platform. Which level of change is this?",
              [("Digitisation", False), ("Digitalisation", False), ("Digital transformation", True)],
              "Slide 6: digital transformation is an organisation-wide change of services, structures and culture, built around data and users.",
              "Slide 6 check"),
        9: mc("Which three building blocks make up digital public infrastructure?",
              [("Digital identity, data exchange and digital payments", True),
               ("Data, platforms and cloud", False),
               ("Websites, e-mail and social media", False)],
              "Slide 9: digital identity, data exchange and digital payments are shared building blocks that many services can use.",
              "Slide 9 check"),
        10: truefalse("In the multilateral model, states negotiate and decide, usually inside intergovernmental organisations.",
                      True, "Correct (slide 10). Examples: ITU, UN General Assembly resolutions, the Global Digital Compact negotiated by member states.",
                      "Not quite. Slide 10: in the multilateral model states negotiate and decide; in the multistakeholder model several groups shape policy together.",
                      "Slide 10 check"),
        15: mc("What does the EGDI NOT show?",
               [("Who actually uses digital public services", True),
                ("The scope and quality of online government services", False),
                ("Internet users, mobile and broadband subscriptions", False)],
               "Slide 15: the index shows capacity and supply, not who actually uses services. Combine it with disaggregated data, e.g. by gender or age.",
               "Slide 15 check"),
        16: mc("Which three levels of the digital divide does the module distinguish?",
               [("Access, skills, and use and benefit", True),
                ("Income, age and education", False),
                ("Hardware, software and networks", False)],
               "Slide 16: divides exist at three levels (access, skills, use and benefit), and gender cuts across all of them.",
               "Slide 16 check"),
    }
    slides = []
    for n in range(1, 25):
        lines = st.get(n, [])
        title = lines[0] if lines else f"Slide {n}"
        if n == 1:
            title = "Digital Transformation and Global Governance"
        alt = f"Slide {n}: " + " ".join(lines)
        if len(alt) > 600:
            alt = alt[:597] + "..."
        img = pkg.image(os.path.join(ASSETS, "slides_2x1", f"slide{n:02d}.png"))
        elements = [{
            "x": 0, "y": 0, "width": 100, "height": 100,
            "action": sub("H5P.Image", {"file": img, "alt": alt, "decorative": False, "title": title}, f"Slide {n}"),
            "alwaysDisplayComments": False, "backgroundOpacity": 0, "displayAsButton": False, "invisible": False,
        }]
        if n in questions:
            elements.append({
                "x": 88, "y": 76, "width": 9, "height": 18,
                "action": questions[n],
                "alwaysDisplayComments": False, "backgroundOpacity": 0,
                "displayAsButton": True, "buttonSize": "big", "title": "Check your understanding",
                "invisible": False,
            })
        slides.append({"elements": elements, "keywords": [{"main": title}], "slideBackgroundSelector": {}})
    params = {
        "presentation": {"slides": slides, "keywordListEnabled": True, "keywordListAlwaysShow": False,
                         "keywordListAutoHide": False, "keywordListOpacity": 90, "globalBackgroundSelector": {}},
        "override": {"activeSurface": False, "hideSummarySlide": False, "showSolutionButton": "on",
                     "retryButton": "on", "enablePrintButton": False},
    }
    save("M3-05_Explain_CoursePresentation", "M3 Explain: interactive lecture (24 slides, 5 checks)",
         "H5P.CoursePresentation", params, pkg, "Explain",
         "M3_..._Slides.pptx, all 24 slides; checks on slides 6, 9, 10, 15, 16", "LO-1, LO-2, LO-3", gender=True)


def e07_sort_milestones():
    params = {
        "taskDescription": p("Put the five milestones of global digital governance in chronological order, "
                             "oldest first (slide 11)."),
        "paragraphs": [
            "World Summit on the Information Society (WSIS), Geneva and Tunis: the Tunis Agenda creates the IGF",
            "First Internet Governance Forum: annual multistakeholder dialogue convened by the UN Secretary-General",
            "OECD Recommendation on Digital Government Strategies",
            "UN Secretary-General's Roadmap for Digital Cooperation",
            "UN Global Digital Compact, adopted with the Pact for the Future at the Summit of the Future",
        ],
        "overallFeedback": [{"from": 0, "to": 99, "feedback": "Not yet. Tip: the IGF was created by the Tunis Agenda, so it cannot come before WSIS."},
                            {"from": 100, "to": 100, "feedback": "Correct order: WSIS (2003-05), first IGF (2006), OECD Recommendation (2014), UN Roadmap (2020), Global Digital Compact (2024)."}],
        "behaviour": {"scoringMode": "positions", "applyPenalties": False, "duplicatesInterchangeable": True,
                      "addButtonsForMovement": True, "enableRetry": True, "enableSolutionsButton": True},
    }
    save("M3-07_Explain_SortParagraphs_Milestones", "M3 Explain: milestones of global digital governance",
         "H5P.SortParagraphs", params, Package("M3 Explain: milestones", "H5P.SortParagraphs"), "Explain",
         "Slide 11; eTextbook 1.2.3", "LO-1 (LO-Obj 2)")


def e09_hotspots():
    pkg = Package("M3 Explain: EGDI explained", "H5P.ImageHotspots")
    img = pkg.image(os.path.join(ASSETS, "slides", "slide15.png"))

    def hs(x, y, header, text, color="#4a1a40"):
        return {"position": {"x": x, "y": y, "legacyPositioning": False},
                "hotspotIconType": "default", "hotspotColor": color, "alwaysFullscreen": False,
                "header": header,
                "content": [sub("H5P.Text", {"text": text}, header)]}
    params = {
        "image": img,
        "backgroundImageAltText": "Slide 15: the EGDI combines three equally weighted indices, OSI, TII and HCI, into a score from 0 to 1.",
        "globalIconType": "icon", "globalIcon": "plus", "globalColor": "#e07b5d",
        "hotspots": [
            hs(24, 41, "OSI - Online Services Index",
               "<p>Scope and quality of online government services.</p><p><strong>2024:</strong> Estonia 0.9954, Albania 0.8144 (gap 0.1810).</p>"),
            hs(46.5, 41, "TII - Telecommunications Infrastructure Index",
               "<p>Internet users, mobile and broadband subscriptions.</p><p><strong>2024:</strong> Estonia 0.9731, Albania 0.7750 (gap 0.1981, the largest component gap).</p>"),
            hs(69, 41, "HCI - Human Capital Index",
               "<p>Adult literacy, school enrolment and years of schooling.</p><p><strong>2024:</strong> Estonia 0.9497, Albania 0.8106 (gap 0.1391).</p>"),
            hs(94, 41, "EGDI - the composite score",
               "<p>Average of the three components; each has one third of the weight. Score from 0 to 1.</p>"
               "<p><strong>2024:</strong> Estonia 0.9727 (rank 2), Albania 0.8000 (rank 62). Estonia: (0.9954 + 0.9731 + 0.9497) / 3 = 0.9727.</p>"
               "<p>Kosovo is outside the Survey's coverage of 193 UN Member States, so it has no official EGDI score.</p>"),
            hs(3, 77, "Limits of the index",
               "<p>The index shows capacity and supply, not who actually uses services. It does not show how equally "
               "women and men, older people or rural residents use them. Combine it with disaggregated data "
               "(e.g. by gender or age) and with the EU eGovernment Benchmark where available.</p>", "#118a8b"),
        ],
    }
    save("M3-09_Explain_ImageHotspots_EGDI", "M3 Explain: the EGDI and its components (2024 data)",
         "H5P.ImageHotspots", params, pkg, "Explain",
         "Slide 15; eTextbook table 1.3 (UN DESA 2024, Technical Appendix, Table 2.4)", "LO-2", gender=True)


def e10_blanks():
    params = {
        "text": p("EU Digital Decade: fill in the 2030 targets of the Digital Compass (slide 13, table 1.2)."),
        "questions": [
            "<p>Skills: at least *80%/80 %/80* of people aged 16-74 have basic digital skills.</p>",
            "<p>Skills: at least *20 million/20,000,000/20000000/20 000 000* employed ICT specialists, with greater participation by *women*.</p>",
            "<p>Public services: *100%/100 %/100* online accessibility of key public services.</p>",
        ],
        "overallFeedback": [{"from": 0, "to": 99, "feedback": "Check slide 13 and table 1.2 and try again."},
                            {"from": 100, "to": 100, "feedback": "Correct. Note the gender target: more women among ICT specialists. Access to eID is distinct from its actual use."}],
        "behaviour": {"enableRetry": True, "enableSolutionsButton": True, "enableCheckButton": True,
                      "autoCheck": False, "caseSensitive": False, "showSolutionsRequiresInput": True,
                      "separateLines": False, "acceptSpellingErrors": False},
    }
    save("M3-10_Explain_FillBlanks_DigitalDecade", "M3 Explain: EU Digital Decade targets",
         "H5P.Blanks", params, Package("M3 Explain: Digital Decade targets", "H5P.Blanks"), "Explain",
         "Slide 13; eTextbook table 1.2 (Decision (EU) 2022/2481)", "LO-1 (LO-Obj 2)", gender=True)


def e11_question_set():
    params = {
        "introPage": {"showIntroPage": True, "title": "Checkpoint: 4 questions",
                      "introduction": p("Practice quiz (not graded). You see feedback after every answer and can retry. Questions Q4-Q7 of the Module 3 question bank (DRAFT v0.1).")},
        "progressType": "dots",
        "passPercentage": 50,
        "questions": [qb_mc(n) for n in (4, 5, 6, 7)],
        "disableBackwardsNavigation": False,
        "randomQuestions": False,
        "endGame": {"showResultPage": True, "showSolutionButton": True, "showRetryButton": True,
                    "overallFeedback": [{"from": 0, "to": 49, "feedback": "Review slides 6-11 and try again."},
                                        {"from": 50, "to": 100, "feedback": "Good work: you are ready for the next part of the Explain phase."}]},
        "override": {"checkButton": True},
    }
    save("M3-11_Explain_QuestionSet_Checkpoint", "M3 Explain: checkpoint quiz Q4-Q7 (practice)",
         "H5P.QuestionSet", params, Package("M3 Explain: checkpoint", "H5P.QuestionSet"), "Explain",
         "Question bank Q4-Q7 (set B)", "LO-1, LO-2")


def e14_dragtext_gender():
    params = {
        "taskDescription": p("Slide 16: complete the three levels of the digital divide and the gender lens. Drag the words into the gaps."),
        "textField": (
            "Who has a connection and a device? This is the *access* divide.\n"
            "Who can use services safely and with confidence? This is the *skills* divide.\n"
            "Who actually uses digital services and gains from them? This is the divide in *use* and benefit.\n"
            "Globally, fewer *women* than men use the Internet (ITU).\n"
            "Women are under-represented among *ICT specialists* and in digital policymaking.\n"
            "\"Digital by default\" services can widen these gaps unless *assisted channels* and skills measures exist."
        ),
        "distractors": "*hardware prices* *GDP*",
        "overallFeedback": [{"from": 0, "to": 99, "feedback": "Check slide 16 and try again."},
                            {"from": 100, "to": 100, "feedback": "Correct. Gaps in access, skills and participation have causes that policy can address (connection, devices, skills, assisted channels); they are larger in low-income countries."}],
        "behaviour": {"enableRetry": True, "enableSolutionsButton": True, "enableCheckButton": True, "instantFeedback": False},
    }
    save("M3-14_Explain_DragText_GenderDivide", "M3 Explain: the gender digital divide (access, skills, use)",
         "H5P.DragText", params, Package("M3 Explain: gender digital divide", "H5P.DragText"), "Explain",
         "Slide 16; question Q3; eTextbook 1.2.4 (ITU 2023)", "LO-3 (LO-Obj 4)", gender=True)


def e15_engage_minidiagnosis():
    """Set A (Q1-Q3) as a stand-alone, ungraded warm-up. Used in the Engage phase next to the video."""
    questions = []
    for n in (1, 2, 3):
        q, correct, fb = QB[n]
        questions.append(truefalse(q, correct, "Well done! " + fb, "Good try! " + fb, f"Q{n}"))
    params = {
        "introPage": {"showIntroPage": True, "title": "Mini-diagnosis: true or false?",
                      "introduction": ("<p><strong>Opening question:</strong> Which public service did you last use online, "
                                       "and who made it possible?</p><p>Think about it for a moment, then answer three "
                                       "true/false questions. Not graded - there are no wrong guesses here.</p>")},
        "progressType": "dots",
        "passPercentage": 0,
        "questions": questions,
        "endGame": {"showResultPage": True, "showSolutionButton": True, "showRetryButton": True,
                    "overallFeedback": [{"from": 0, "to": 100, "feedback": "Thank you! Keep your answers in mind - the Explore and Explain phases come back to all three ideas."}]},
        "override": {"checkButton": True},
    }
    save("M3-15_Engage_QuestionSet_MiniDiagnosis", "M3 Engage: mini-diagnosis Q1-Q3 (not graded)",
         "H5P.QuestionSet", params, Package("M3 Engage: mini-diagnosis", "H5P.QuestionSet"), "Engage",
         "Question bank Q1-Q3 (set A); MPT Engage opening question", "LO-1", gender=True)


# ---- Interactive Book from the eTextbook ----------------------------------
def textbook_chapters():
    d = docx.Document(TEXTBOOK)
    body = d.element.body
    chapters, cur, in_scope = [], None, False
    starts = [r"^1\.2\.1\b", r"^1\.2\.2\b", r"^1\.2\.3\b", r"^1\.2\.4\b", r"^1\.2\.5\b", r"^1\.3\b", r"^1\.4\b"]
    stop = r"^1\.5\b"
    list_open = False

    def flush_list():
        nonlocal list_open
        if list_open:
            cur["blocks"][-1]["html"] += "</ul>"
            list_open = False

    for child in body.iterchildren():
        tag = child.tag.split("}")[1]
        if tag == "p":
            para = docx.text.paragraph.Paragraph(child, d)
            text = para.text.strip()
            has_img = bool(child.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip"))
            if any(re.match(s, text) for s in starts):
                if cur:
                    flush_list()
                cur = {"title": text, "blocks": [{"kind": "html", "html": ""}]}
                chapters.append(cur)
                in_scope = True
                continue
            if re.match(stop, text):
                in_scope = False
                if cur:
                    flush_list()
                continue
            if not in_scope:
                continue
            if has_img:
                flush_list()
                cur["blocks"].append({"kind": "image"})
                cur["blocks"].append({"kind": "html", "html": ""})
                continue
            if not text:
                continue
            style = para.style.name if para.style is not None else ""
            is_list = "List" in style or child.find(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}numPr") is not None
            esc = html.escape(text, quote=False)
            block = cur["blocks"][-1]
            if is_list:
                if not list_open:
                    block["html"] += "<ul>"
                    list_open = True
                block["html"] += f"<li>{esc}</li>"
                continue
            flush_list()
            if re.match(r"^(Table|Figure) 1\.\d", text):
                block["html"] += f"<p><strong>{esc}</strong></p>"
            elif text.startswith("Source:"):
                block["html"] += f"<p><em>{esc}</em></p>"
            else:
                block["html"] += f"<p>{esc}</p>"
        elif tag == "tbl" and in_scope and cur:
            flush_list()
            tbl = docx.table.Table(child, d)
            rows = []
            for ri, r in enumerate(tbl.rows):
                cell = "th" if ri == 0 else "td"
                rows.append("<tr>" + "".join(f"<{cell}>{html.escape(c.text.strip(), quote=False)}</{cell}>"
                                             for c in r.cells) + "</tr>")
            cur["blocks"][-1]["html"] += '<table class="h5p-table" border="1" style="border-collapse:collapse;width:100%">' + "".join(rows) + "</table>"
    if cur:
        flush_list()
    return chapters


BOOK_QUESTIONS = [
    mc("According to the chapter, which example is digitalisation?",
       [("A visa application filled in online, routed automatically to the responsible officer and paid by card", True),
        ("A paper visa application scanned and stored as a file", False),
        ("Redesigning services, structures, skills and culture around data and users", False)],
       "Section 1.2.1: scanning is digitisation; changing an existing process with digital technology is digitalisation; organisation-wide redesign is digital transformation.",
       "1.2.1 check"),
    mc("Which three building blocks of digital public infrastructure does the chapter name?",
       [("Digital identity, secure data exchange and digital payments", True),
        ("Cloud computing, artificial intelligence and platforms", False),
        ("Websites, e-mail and social media", False)],
       "Section 1.2.2: three building blocks are usually named: digital identity, secure data exchange between institutions, and digital payments.",
       "1.2.2 check"),
    mc("What is the legal status of the Global Digital Compact?",
       [("It is politically, not legally, binding", True),
        ("It is a treaty ratified by national parliaments", False),
        ("It is an EU regulation", False)],
       "Section 1.2.3: the Compact is politically, not legally, binding; its importance lies in the fact that all UN member states agreed on a common agenda.",
       "1.2.3 check"),
    mc("According to the ITU (2023), about what share of women and men used the Internet in 2023?",
       [("About 65% of women and 70% of men", True),
        ("About 70% of women and 65% of men", False),
        ("The same share of women and men", False)],
       "Section 1.2.4: about 70% of men and 65% of women used the Internet in 2023, i.e. 244 million more men than women were online; the gap is larger in low-income countries.",
       "1.2.4 check"),
    mc("In the 2024 data for Estonia and Albania, which EGDI component shows the largest gap?",
       [("Telecommunications Infrastructure Index (0.1981)", True),
        ("Online Services Index (0.1810)", False),
        ("Human Capital Index (0.1391)", False)],
       "Section 1.2.5: the largest component gap is in telecommunications infrastructure. This identifies an area for further investigation; it does not show which reform caused it.",
       "1.2.5 check"),
    mc("Which lesson does the 2017 ID-card chip vulnerability in Estonia illustrate?",
       [("The need for incident response and alternative authentication", True),
        ("That digital identity should not be used by public services", False),
        ("That data exchange needs no oversight", False)],
       "Section 1.3: certificates for 760,000 cards were suspended; the case illustrates the need for incident response and alternative authentication.",
       "1.3 check"),
    mc("Discussion question 3 asks what the EGDI does not measure. Which answer fits the chapter?",
       [("How equally different groups, for example women and men, use the services", True),
        ("The scope of online services", False),
        ("Telecommunications infrastructure", False)],
       "Section 1.2.4: the national composite does not establish how equally different groups use services or how satisfied they are; data broken down by sex and age are needed.",
       "1.4 check"),
]


def e12_interactive_book():
    pkg = Package("M3 Explain: eTextbook chapter (Interactive Book)", "H5P.InteractiveBook")
    fig = pkg.image(os.path.join(ASSETS, "textbook", "figure1_1.png"))
    chapters = []
    for ch, question in zip(textbook_chapters(), BOOK_QUESTIONS):
        content = [{"content": sub("H5P.AdvancedText", {"text": f"<h2>{html.escape(ch['title'])}</h2>"}, ch["title"]),
                    "useSeparator": "disabled"}]
        for blk in ch["blocks"]:
            if blk["kind"] == "html" and blk["html"].strip():
                content.append({"content": sub("H5P.AdvancedText", {"text": blk["html"]}, "Text"), "useSeparator": "auto"})
            elif blk["kind"] == "image":
                content.append({"content": sub("H5P.Image", {
                    "file": fig, "decorative": False, "title": "Figure 1.1",
                    "alt": ("Figure 1.1: governance rules (lawful use of data, oversight, participation) connect three "
                            "building blocks - digital identity, secure data exchange, digital payments - to public "
                            "services designed around user needs, which raise three questions: who can use it (gender "
                            "and accessibility), are rights protected, and what is its footprint.")}, "Figure 1.1"),
                    "useSeparator": "auto"})
        content.append({"content": question, "useSeparator": "enabled"})
        chapters.append({"library": "H5P.Column", "params": {"content": content}, "title": ch["title"]})
    params = {
        "showCoverPage": True,
        "bookCover": {"coverDescription": (
            "<p><strong>C6 eTextbook: Digital Transformation and Global Governance</strong>, sections 1.2.1-1.4. "
            "Authors: Selim Daku, Dukagjin Leka and Refik Ramadani (AGILE package C6, chapter draft v0.1). "
            "Each section ends with one comprehension question.</p>")},
        "chapters": chapters,
        "behaviour": {"defaultTableOfContents": True, "progressIndicators": True, "progressAuto": True,
                      "displaySummary": True, "enableRetry": True},
    }
    save("M3-12_Explain_InteractiveBook_eTextbook", "M3 Explain: C6 eTextbook chapter, sections 1.2.1-1.4",
         "H5P.InteractiveBook", params, pkg, "Explain", "M3_LectureText_eTextbook (sections 1.2.1-1.4)",
         "LO-1, LO-2, LO-3", gender=True)


# ---- Branching Scenario ----------------------------------------------------
def e13_branching():
    def text_node(title, body, next_id):
        return {"type": sub("H5P.AdvancedText", {"text": body}, title), "showContentTitle": True,
                "nextContentId": next_id, "forceContentFinished": "useBehavioural", "contentBehaviour": "useBehavioural"}

    def bq(question, alts):
        return {"type": sub("H5P.BranchingQuestion", {"branchingQuestion": {"question": p(question), "alternatives": alts}},
                            "Decision"),
                "showContentTitle": False, "forceContentFinished": "useBehavioural", "contentBehaviour": "useBehavioural"}

    content = [
        # 0
        text_node("The brief", (
            "<p><strong>Scenario.</strong> You are a policy analyst at Kosovo's Ministry of Foreign Affairs and Diaspora. "
            "The minister wants consular services - appointments, document requests and certificates for citizens abroad "
            "and the diaspora - to become <em>digital by default</em> within one year.</p>"
            "<p>Your task: advise on the first steps and on how to check that nobody is left out. "
            "(Slides 9, 14 and 16; question Q12; the X-Road case and lessons for Kosovo.)</p>"), 1),
        # 1
        bq("What do you recommend as the first step?", [
            {"text": "Close the counters and move every consular service online at once", "nextContentId": 2},
            {"text": "Go online, but keep assisted channels (counter, phone, help from consular staff) and test the service with different user groups", "nextContentId": 3},
            {"text": "First connect the consular system to authorised domestic registers (data exchange, once-only), then go online", "nextContentId": 4},
        ]),
        # 2
        text_node("Consequence: digital only", (
            "<p>Online applications rise, but some people can no longer get the service: those without a connection or a "
            "device of their own, without digital skills, or without an individual e-mail account and online payment.</p>"
            "<p><strong>Who is left out?</strong> The gender digital divide works through <em>access, skills and use</em>: "
            "globally fewer women than men use the Internet, and the gap is larger in low-income countries. A gender-sensitive "
            "review would test whether care responsibilities, control over devices, affordability or digital skills affect "
            "access. Older people and diaspora members with weak connectivity face the same barriers.</p>"
            "<p>Q12: digital-by-default services need assisted channels and digital-skills measures, otherwise they can widen "
            "existing divides.</p>"), 5),
        # 3
        text_node("Consequence: online with assisted channels", (
            "<p>The service goes online, and people who cannot use it independently still have an effective way to obtain it. "
            "Testing with different user groups shows where the design fails before it becomes a barrier.</p>"
            "<p>This follows slide 16: \"digital by default\" services can widen gaps <em>unless assisted channels and skills "
            "measures exist</em>.</p>"), 5),
        # 4
        text_node("Consequence: data exchange first", (
            "<p>Like Estonia's X-Road, a data-exchange layer lets institutions ask each other for data instead of asking "
            "citizens again: the once-only principle in practice.</p>"
            "<p>But Kosovo first needs a documented legal basis, good data quality, clear institutional responsibilities and a "
            "correction process. <strong>Who might be left out?</strong> Diaspora members whose records in domestic registers "
            "are missing or outdated - and anyone who still cannot use a digital channel, so an assisted route is needed too.</p>"), 5),
        # 5
        bq("The service is running. How will you know whether it is inclusive?", [
            {"text": "Count the number of services available on the portal", "nextContentId": -1,
             "feedback": {"title": "Not enough evidence",
                          "subtitle": "A portal's service count alone does not show that services are integrated or equally accessible (e-Kosova case, eTextbook 1.3).",
                          "endScreenScore": 0}},
            {"text": "Track completion rates, requests for assisted access, time and cost to applicants - broken down by sex, age and location where lawful and proportionate", "nextContentId": -1,
             "feedback": {"title": "Strong evaluation design",
                          "subtitle": "These measures show who uses the service and who still needs help - the evidence a gender lens asks for (eTextbook 1.2.4 and 1.3).",
                          "endScreenScore": 0}},
            {"text": "Rely on the country's EGDI score", "nextContentId": -1,
             "feedback": {"title": "The index cannot answer this",
                          "subtitle": "The EGDI shows capacity and supply, not who actually uses services (slide 15). Kosovo also has no official EGDI score.",
                          "endScreenScore": 0}},
        ]),
    ]
    params = {
        "branchingScenario": {
            "title": "Digital by default: who is left out?",
            "startScreen": {"startScreenTitle": "<p>The ministry moves consular services to digital by default</p>",
                            "startScreenSubtitle": "<p>You are the analyst. Choose the measures - and see who each choice leaves out.</p>"},
            "endScreens": [{"endScreenTitle": "<p>End of the scenario</p>",
                            "endScreenSubtitle": "<p>Use what you found in your Digital Governance Comparison Brief (risk analysis and recommendations).</p>",
                            "contentId": -1, "endScreenScore": 0}],
            "content": content,
            "scoringOptionGroup": {"scoringOption": "no-score", "includeInteractionsScores": False},
            "behaviour": {"enableBackwardsNavigation": True, "forceContentFinished": False, "randomizeBranchingQuestions": False},
        },
    }
    save("M3-13_Elaborate_BranchingScenario_DigitalByDefault", "M3 Elaborate: digital by default - who is left out?",
         "H5P.BranchingScenario", params, Package("M3 Elaborate: digital by default", "H5P.BranchingScenario"),
         "Elaborate", "Slides 9, 14, 16; Q12; eTextbook 1.2.4 and 1.3 (X-Road, Kosovo)", "LO-3", gender=True)


# ---- Interactive Videos (need the video files) -----------------------------
def iv(code, title, video, vtt, interactions, phase, source, lo, gender=False):
    pkg = Package(title, "H5P.InteractiveVideo")
    vid = pkg.file(video, "videos", "video/mp4")
    tracks = []
    if vtt:
        tracks.append({"label": "English", "kind": "subtitles", "srcLang": "en",
                       "track": pkg.file(vtt, "files", "text/vtt")})
    params = {
        "interactiveVideo": {
            "video": {"files": [vid], "startScreenOptions": {"title": title, "hideStartTitle": False},
                      "textTracks": {"videoTrack": tracks, "defaultTrackLabel": "English" if tracks else ""}},
            "assets": {"interactions": interactions, "bookmarks": [], "endscreens": []},
            "summary": {"task": {"library": "H5P.Summary 1.10", "params": {}}, "displayAt": 3},
        },
        "override": {"autoplay": False, "loop": False, "showSolutionButton": "on", "retryButton": "on",
                     "preventSkippingMode": "none"},
    }
    save(code, title, "H5P.InteractiveVideo", params, pkg, phase, source, lo, gender)


def interaction(t, action, label, pause=True, display="poster"):
    return {"duration": {"from": t, "to": t + 10}, "pause": pause, "displayType": display,
            "buttonOnMobile": False, "label": f"<p>{html.escape(label)}</p>",
            "x": 20, "y": 15, "width": 30, "height": 20, "libraryTitle": label, "action": action}


def e01_engage_iv(video, vtt):
    opening = sub("H5P.Text", {"text": "<p><strong>Before we start:</strong> Which public service did you last use online, and who made it possible?</p>"}, "Opening question")
    acts = [interaction(1, opening, "Opening question")]
    for i, (n, t) in enumerate(zip((1, 2, 3), (45, 90, 135))):
        q, correct, fb = QB[n]
        acts.append(interaction(t, truefalse(q, correct, "Well done! " + fb, "Good try! " + fb, f"Q{n}"), f"Q{n}"))
    iv("M3-01_Engage_InteractiveVideo", "M3 Engage: What is digital governance?", video, vtt, acts, "Engage",
       "Video Intro (Engage); questions Q1-Q3", "LO-1", gender=True)


def e06_explain_iv(video, vtt):
    slide11 = os.path.join(ASSETS, "slides", "slide11.png")
    acts = []
    # the Image interaction needs its own file inside this package
    pkg_img = {"path": "images/slide11.png", "mime": "image/png", "copyright": {"license": "U"}, "width": 1600, "height": 900}
    acts.append(interaction(40, qb_mc(7), "Question: IGF"))
    acts.append(interaction(70, sub("H5P.Image", {"file": pkg_img, "alt": "Slide 11: milestones of global digital governance - WSIS 2003-05, first IGF 2006, OECD Recommendation 2014, UN Roadmap 2020, Global Digital Compact 2024", "decorative": False}, "Milestones (slide 11)"), "Milestones (slide 11)", pause=False, display="button"))
    acts.append(interaction(110, qb_mc(11), "Question: multistakeholder"))
    title = "M3 Explain: Who governs the digital world?"
    pkg = Package(title, "H5P.InteractiveVideo")
    pkg.files["images/slide11.png"] = slide11
    vid = pkg.file(video, "videos", "video/mp4")
    tracks = [{"label": "English", "kind": "subtitles", "srcLang": "en", "track": pkg.file(vtt, "files", "text/vtt")}] if vtt else []
    params = {
        "interactiveVideo": {
            "video": {"files": [vid], "startScreenOptions": {"title": title, "hideStartTitle": False},
                      "textTracks": {"videoTrack": tracks, "defaultTrackLabel": "English" if tracks else ""}},
            "assets": {"interactions": acts, "bookmarks": [], "endscreens": []},
            "summary": {"task": {"library": "H5P.Summary 1.10", "params": {}}, "displayAt": 3},
        },
        "override": {"autoplay": False, "showSolutionButton": "on", "retryButton": "on"},
    }
    save("M3-06_Explain_InteractiveVideo", title, "H5P.InteractiveVideo", params, pkg, "Explain",
         "Video (Explain); Q7, Q11; slide 11", "LO-1 (LO-Obj 2)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engage-video")
    ap.add_argument("--engage-vtt")
    ap.add_argument("--explain-video")
    ap.add_argument("--explain-vtt")
    ap.add_argument("--portal-ee", default=os.path.join(ASSETS, "portals", "portal_estonia.png"))
    ap.add_argument("--portal-ks", default=os.path.join(ASSETS, "portals", "portal_kosovo.png"))
    ap.add_argument("--portal-date", default="14.12.2026")
    a = ap.parse_args()
    os.makedirs(BUILD, exist_ok=True)
    print("Library definitions from:", LIBS.source)
    if a.engage_video:
        e01_engage_iv(a.engage_video, a.engage_vtt)
    e15_engage_minidiagnosis()
    e02_dialog_cards()
    e03_dnd_levels()
    if os.path.exists(a.portal_ee) and os.path.exists(a.portal_ks):
        e04_juxtaposition(a.portal_ee, a.portal_ks, a.portal_date)
    else:
        print("  (skipped M3-04: portal screenshots missing)")
    e05_course_presentation()
    if a.explain_video:
        e06_explain_iv(a.explain_video, a.explain_vtt)
    e07_sort_milestones()
    e08_dnd_actors()
    e09_hotspots()
    e10_blanks()
    e11_question_set()
    e12_interactive_book()
    e13_branching()
    e14_dragtext_gender()
    with open(os.path.join(BUILD, "elements.json"), "w", encoding="utf-8") as f:
        json.dump(REPORT, f, ensure_ascii=False, indent=1)
    types = {r["type"] for r in REPORT}
    print(f"\n{len(REPORT)} elements, {len(types)} types, gender lens: {sum(r['gender'] for r in REPORT)}")


if __name__ == "__main__":
    main()
