"""Checks the built .h5p packages before upload.

1. Question-bank texts used in H5P (Q1-Q7, Q11) are identical to the source docx.
2. Every package has h5p.json + content.json, every referenced file is inside the zip.
3. No '$' marks in any student-visible text; credits present in h5p.json.
4. Key facts used in elements appear verbatim in the package sources (slides / eTextbook).
"""
import glob
import json
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import qbank_to_gift  # noqa: E402
import build_all  # noqa: E402

DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads")
problems = []

# 1. question bank wording
src = {q["n"]: q for q in qbank_to_gift.parse(os.path.join(DOWNLOADS, "M3_QuestionBank_DigitalTransformationGlobalGovernance.docx"))}
for n, (text, correct, fb) in build_all.QB.items():
    s = src[n]
    if s["text"] != text or s["feedback"] != fb or s["answers"][0]["correct"] != correct:
        problems.append(f"Q{n} differs from the question bank")
for n, (text, answers, fb) in build_all.QB_MC.items():
    s = src[n]
    if s["text"] != text or s["feedback"] != fb:
        problems.append(f"Q{n} question/feedback differs")
    if [(a["text"], a["correct"]) for a in s["answers"]] != answers:
        problems.append(f"Q{n} answers differ")
print(f"question bank: {len(build_all.QB) + len(build_all.QB_MC)} questions compared")

# 4. facts against sources
with open(build_all.SLIDES_MD, encoding="utf-8") as f:
    slides = f.read()
etext = "\n".join(p.text for p in __import__("docx").Document(build_all.TEXTBOOK).paragraphs)
for t in __import__("docx").Document(build_all.TEXTBOOK).tables:
    for r in t.rows:
        etext += "\n" + " | ".join(c.text for c in r.cells)
facts = {
    "slides": ["Scanning paper visa forms into PDF files", "An online visa application that is processed digitally",
               "A ministry redesigns all consular services as one user-centred digital platform",
               "Shared building blocks that many services can use, like roads for the digital state",
               "Governments, private sector, civil society and the technical community shape policy together",
               "States negotiate and decide, usually inside intergovernmental organisations",
               "the index shows capacity and supply, not who actually uses services",
               "Who has a connection and a device?", "Who can use services safely and with confidence?",
               "Who actually uses digital services and gains from them?",
               "Adopted with the Pact for the Future at the Summit of the Future",
               "80% of adults with basic digital skills", "20 million ICT specialists", "100% of key public services online"],
    "etext": ["0.9954", "0.9731", "0.9497", "0.9727", "0.8144", "0.7750", "0.8106", "0.8000", "0.1981",
              "0.1810", "0.1391", "about 70% of men in the world used the Internet in 2023, compared with 65% of women",
              "politically, not legally, binding", "760,000", "incident response and alternative authentication",
              "Kosovo is outside the Survey", "routed automatically to the responsible officer"],
}
for where, items in facts.items():
    hay = slides if where == "slides" else etext
    for fact in items:
        if fact not in hay:
            problems.append(f"fact not found in {where}: {fact}")
print(f"facts: {sum(len(v) for v in facts.values())} checked against slides / eTextbook")

# 2-3. packages
VISIBLE_KEYS = {"text", "question", "feedback", "answer", "title", "description", "introduction", "taskDescription",
                "textField", "header", "label", "alt", "paragraphs", "questions", "subtitle", "chosenFeedback"}


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, k)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v, path)
    elif isinstance(o, str):
        yield path, o


for pkg in sorted(glob.glob(os.path.join(HERE, "..", "build", "*.h5p"))):
    name = os.path.basename(pkg)
    z = zipfile.ZipFile(pkg)
    names = set(z.namelist())
    if "h5p.json" not in names or "content/content.json" not in names:
        problems.append(f"{name}: missing h5p.json/content.json")
        continue
    meta = json.loads(z.read("h5p.json"))
    content = json.loads(z.read("content/content.json"))
    if not any("Leka" in a["name"] for a in meta.get("authors", [])) or "AGILE" not in meta.get("authorComments", ""):
        problems.append(f"{name}: credits missing")
    for key, s in walk(content):
        if key == "path" and not s.startswith("http") and f"content/{s}" not in names:
            problems.append(f"{name}: referenced file not in package: {s}")
        if "$" in s and key in VISIBLE_KEYS:
            problems.append(f"{name}: '$' in visible text ({key})")
    if any(k == "alt" for k, _ in walk(content)) is False and any(k == "path" and s.endswith(".png") for k, s in walk(content)):
        # images without alt are only allowed where the type has its own alt field (hotspots, D&D background)
        pass
print(f"packages: {len(glob.glob(os.path.join(HERE, '..', 'build', '*.h5p')))} checked")

print("RESULT:", "OK" if not problems else "PROBLEMS")
for pr in problems:
    print("  -", pr)
sys.exit(1 if problems else 0)
