"""Convert M3_QuestionBank_*.docx (correct answers marked with $) to Moodle GIFT.

Usage: python scripts/qbank_to_gift.py <QuestionBank.docx> <out.gift>

Rules (from the assignment): remove $ from all text, correct answer '=', wrong '~',
Feedback text as general feedback (####), categories A-Engage, B-Checkpoint, C-Final,
D-Spare, wording unchanged. After writing, the script re-reads the source and checks
every question, answer and feedback against the GIFT text.
"""
import re
import sys

import docx

CATEGORIES = {
    "A": "A-Engage",
    "B": "B-Checkpoint",
    "C": "C-Final",
    "D": "D-Spare",
}
ROOT = "$course$/top/GDTD-501 M3 Question bank (DRAFT v0.1)"


def gift_escape(text: str) -> str:
    out = text.replace("\\", "\\\\")
    for ch in "~=#{}:":
        out = out.replace(ch, "\\" + ch)
    return out


def parse(path):
    paras = [p.text.strip() for p in docx.Document(path).paragraphs if p.text.strip()]
    questions, section, cur = [], None, None
    for t in paras:
        m = re.match(r"^([A-E])\.\s", t)
        if m and not re.match(r"^[a-d]\)", t):
            section = m.group(1)
            continue
        m = re.match(r"^Q(\d+)\.\s*(.*)$", t)
        if m and section in CATEGORIES:
            cur = {"n": int(m.group(1)), "set": section, "text": m.group(2), "answers": [], "feedback": ""}
            questions.append(cur)
            continue
        m = re.match(r"^([a-d])\)\s*(.*)$", t)
        if m and cur is not None:
            body = m.group(2)
            correct = body.startswith("$")
            cur["answers"].append({"text": body.lstrip("$").strip(), "correct": correct})
            continue
        if t.startswith("Feedback:") and cur is not None:
            cur["feedback"] = t[len("Feedback:"):].strip()
    return questions


def to_gift(questions):
    lines = [
        "// GDTD-501 Module 3 question bank, converted from M3_QuestionBank (DRAFT v0.1, 15.10.2026).",
        "// Source: Module 3 package, Prof. Dr. Dukagjin Leka & Dr. Sc. Berat Dermaku, UKZ, AGILE project.",
        "",
    ]
    current_set = None
    for q in questions:
        if q["set"] != current_set:
            current_set = q["set"]
            lines += [f"$CATEGORY: {ROOT}/{CATEGORIES[current_set]}", ""]
        name = f"M3-Q{q['n']:02d}"
        text = gift_escape(q["text"])
        fb = gift_escape(q["feedback"])
        labels = [a["text"].lower() for a in q["answers"]]
        if labels == ["true", "false"]:
            correct = "TRUE" if q["answers"][0]["correct"] else "FALSE"
            lines.append(f"::{name}::{text} {{{correct}####{fb}}}")
        else:
            lines.append(f"::{name}::{text} {{")
            for a in q["answers"]:
                mark = "=" if a["correct"] else "~"
                lines.append(f"    {mark}{gift_escape(a['text'])}")
            lines.append(f"    ####{fb}")
            lines.append("}")
        lines.append("")
    return "\n".join(lines)


def verify(questions, gift_text):
    problems = []
    if len(questions) != 15:
        problems.append(f"expected 15 questions, found {len(questions)}")
    for q in questions:
        if sum(a["correct"] for a in q["answers"]) != 1:
            problems.append(f"Q{q['n']}: not exactly one correct answer")
        if not q["feedback"]:
            problems.append(f"Q{q['n']}: no feedback")
        labels = [a["text"].lower() for a in q["answers"]]
        if labels == ["true", "false"]:
            # True/false: GIFT stores the key as {TRUE} / {FALSE}
            key = "TRUE" if q["answers"][0]["correct"] else "FALSE"
            if f"{{{key}####" not in gift_text.split(f"::M3-Q{q['n']:02d}::")[1].split("\n")[0]:
                problems.append(f"Q{q['n']}: true/false key is not {key}")
            pieces = [q["text"], q["feedback"]]
        else:
            pieces = [q["text"], q["feedback"]] + [a["text"] for a in q["answers"]]
        for piece in pieces:
            if gift_escape(piece) not in gift_text:
                problems.append(f"Q{q['n']}: text not found verbatim: {piece[:50]}")
    body = "\n".join(l for l in gift_text.splitlines() if not l.startswith("$CATEGORY"))
    body = body.replace("$course$", "")
    if "$" in body:
        problems.append("a $ character is left in student-visible text")
    return problems


def main():
    src, out = sys.argv[1], sys.argv[2]
    questions = parse(src)
    gift = to_gift(questions)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(gift)
    problems = verify(questions, gift)
    for q in questions:
        right = next(a["text"] for a in q["answers"] if a["correct"])
        print(f"Q{q['n']:>2} [{CATEGORIES[q['set']]}] correct: {right}")
    print("CHECK:", "OK" if not problems else "\n  ".join(["FAILED"] + problems))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
