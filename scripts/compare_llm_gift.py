"""Compare a GIFT file written by a second LLM with the source question bank.

Usage: python scripts/compare_llm_gift.py <M3_QuestionBank.docx> <second_llm.gift> [our.gift]

For each of the 15 questions it checks: question found, wording unchanged, correct answer
marked, wrong answers kept, feedback copied word for word, category, no "$" left.
"""
import difflib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qbank_to_gift import CATEGORIES, parse  # noqa: E402


def norm(s):
    s = re.sub(r"\\(.)", r"\1", s)            # GIFT escapes \: \= \~ ...
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def blocks(gift):
    cat, out, cur = "", [], []
    for line in gift.splitlines() + [""]:
        if line.strip().startswith("//"):
            continue
        if line.strip().startswith("$CATEGORY"):
            cat = line
            continue
        if line.strip() == "":
            if cur:
                out.append((cat, "\n".join(cur)))
                cur = []
            continue
        cur.append(line)
    return out


def best(text, candidates):
    scored = [(difflib.SequenceMatcher(None, norm(text), norm(c)).ratio(), c) for c in candidates]
    return max(scored) if scored else (0, "")


def check(questions, gift, label):
    bl = blocks(gift)
    rows, errors = [], 0
    for q in questions:
        tag = f"Q{q['n']}"
        # the block whose question text is closest to the source
        ratio, block = max(((difflib.SequenceMatcher(None, norm(q["text"]), norm(b.split("{")[0])).ratio(), (c, b))
                            for c, b in bl), default=(0, ("", "")))
        cat, b = block
        notes = []
        if ratio < 0.6:
            rows.append(f"  {tag}: NOT FOUND")
            errors += 1
            continue
        stem = re.sub(r"^::[^:]*::", "", b.split("{")[0]).strip()
        if norm(q["text"]) != norm(stem):
            notes.append(f"question reworded ({ratio:.0%} similar): \"{stem[:70]}\"")
        inside = b[b.find("{") + 1: b.rfind("}")] if "{" in b else ""
        labels = [a["text"].lower() for a in q["answers"]]
        if labels == ["true", "false"]:
            key = "T" if q["answers"][0]["correct"] else "F"
            m = re.match(r"\s*(TRUE|FALSE|T|F)\b", inside, re.I)
            if not m or m.group(1)[0].upper() != key:
                notes.append(f"true/false key wrong or missing (expected {key})")
        else:
            marked = re.findall(r"(?m)^\s*([=~])\s*(.+?)\s*(?:#[^#].*)?$", inside.split("####")[0])
            right = next(a["text"] for a in q["answers"] if a["correct"])
            correct = [t for m, t in marked if m == "="]
            if len(correct) != 1 or norm(correct[0]) != norm(right):
                got = correct[0][:60] if correct else "none"
                notes.append(f"correct answer differs: \"{got}\"")
            for a in q["answers"]:
                if not any(norm(t) == norm(a["text"]) for _, t in marked):
                    notes.append(f"answer reworded or missing: \"{a['text'][:50]}\"")
        if norm(q["feedback"]) not in norm(b):
            r, _ = best(q["feedback"], [b])
            notes.append("feedback not word for word" if r > 0.5 else "feedback missing")
        if CATEGORIES[q["set"]] not in cat:
            notes.append(f"category: expected {CATEGORIES[q['set']]}, got \"{cat.strip()[:60]}\"")
        if "$" in b.replace("$course$", ""):
            notes.append("'$' left in the text")
        errors += bool(notes)
        rows.append(f"  {tag}: " + ("OK" if not notes else "; ".join(notes)))
    print(f"{label}: {len(questions) - errors} of {len(questions)} questions fully correct")
    print("\n".join(rows))
    return errors


def main():
    questions = parse(sys.argv[1])
    other = open(sys.argv[2], encoding="utf-8").read()
    errs = check(questions, other, "Second LLM")
    if len(sys.argv) > 3:
        print()
        check(questions, open(sys.argv[3], encoding="utf-8").read(), "Claude (our GIFT file)")
    sys.exit(0 if errs == 0 else 1)


if __name__ == "__main__":
    main()
