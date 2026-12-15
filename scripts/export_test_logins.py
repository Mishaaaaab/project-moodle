"""Collects the test accounts' first passwords from the "New user account" e-mails in Mailpit
into deliverables/test_logins.csv (git-ignored). Prints only usernames, never passwords.

Usage: python scripts/export_test_logins.py
"""
import csv
import json
import os
import re
import urllib.request

API = "http://localhost:8025/api/v1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "deliverables", "test_logins.csv")


def get(path):
    with urllib.request.urlopen(API + path) as r:
        return json.load(r)


def main():
    roles = {}
    with open(os.path.join(ROOT, "content", "users", "gdtd501_users.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            roles[row["username"]] = (row["firstname"] + " " + row["lastname"], row["role1"], row["group1"])

    logins = {}
    for m in get("/messages?limit=500")["messages"]:
        if not m["Subject"].endswith("New user account"):
            continue
        text = get("/message/" + m["ID"])["Text"]
        u = re.search(r"username:\s*(\S+)", text)
        p = re.search(r"password:\s*(\S+)", text)
        if u and p:
            logins[u.group(1)] = p.group(1)

    rows = []
    for username, (name, role, group) in roles.items():
        rows.append([username, logins.get(username, "(no e-mail found)"), name, role, group])
    env = dict(l.strip().split("=", 1) for l in open(os.path.join(ROOT, ".env"), encoding="utf-8") if "=" in l and not l.startswith("#"))
    if "QA_STUDENT_PASSWORD" in env:
        rows.append(["qa.student", env["QA_STUDENT_PASSWORD"], "QA Student (technical test)", "student", "MOOC"])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["username", "first password (must be changed at first login)", "name", "role", "group"])
        w.writerows(rows)
    print(f"{len(rows)} accounts written to {OUT}")
    print("usernames:", ", ".join(r[0] for r in rows))


if __name__ == "__main__":
    main()
