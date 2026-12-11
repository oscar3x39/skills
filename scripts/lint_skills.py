#!/usr/bin/env python3
"""Check every skills/<name>/SKILL.md against STYLE.md.

Usage: python3 scripts/lint_skills.py [repo_root]
Exit 0 when clean, 1 with one line per problem. Python 3.9+ stdlib only.
"""
import os
import re
import sys

REQUIRED = ["Method", "Anti-patterns", "Rubric link", "Checklist"]
MAX_LINES = 200
MAX_DESCRIPTION = 300
# Every description is in context on every turn; the total is a fixed cost per run.
MAX_TOTAL_DESCRIPTION = 6500
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def check_skill(skill_dir, denylist):
    name = os.path.basename(skill_dir)
    path = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(path):
        return [f"{name}: missing SKILL.md"]
    text = open(path, encoding="utf-8").read()
    problems = []

    fm = frontmatter(text)
    if fm is None:
        return [f"{name}: missing frontmatter"]
    for line in re.match(r"^---\n(.*?)\n---\n", text, re.S).group(1).splitlines():
        key, _, value = line.partition(":")
        value = value.strip()
        if not line.startswith(" ") and value[:1] not in ("'", '"', "[", "{", "|", ">") and (
                ": " in value or " #" in value):
            problems.append(f"{name}: frontmatter {key.strip()} has ': ' or ' #' unquoted; "
                            "strict YAML parsers reject it. Quote the value or reword")
    if not NAME_RE.match(name) or len(name) > 64:
        problems.append(f"{name}: directory must be kebab-case, at most 64 chars (Agent Skills spec)")
    if fm.get("name") != name:
        problems.append(f"{name}: frontmatter name {fm.get('name')!r} != directory")
    desc = fm.get("description", "")
    if not desc:
        problems.append(f"{name}: missing description")
    elif len(desc) > MAX_DESCRIPTION:
        problems.append(f"{name}: description is {len(desc)} chars (max {MAX_DESCRIPTION})")
    if desc and "use when" not in desc.lower() and "when_to_use" not in fm:
        problems.append(f"{name}: description lacks 'Use when' and there is no when_to_use")

    lines = text.count("\n") + 1
    if lines > MAX_LINES:
        problems.append(f"{name}: SKILL.md is {lines} lines (max {MAX_LINES})")

    if not re.search(r"^# \S", text, re.M):
        problems.append(f"{name}: missing '# Title'")
    found = re.findall(r"^## (.+?)\s*$", text, re.M)
    missing = [s for s in REQUIRED if s not in found]
    if missing:
        problems.append(f"{name}: missing sections {missing}")
    else:
        order = [found.index(s) for s in REQUIRED]
        if order != sorted(order):
            problems.append(f"{name}: sections out of order, expected {REQUIRED}")
    if "## Checklist" in text and not re.search(r"^- \[ \] ", text.split("## Checklist", 1)[1], re.M):
        problems.append(f"{name}: Checklist has no '- [ ]' items")

    for target in re.findall(r"\]\(((?:references|scripts)/[^)#\s]+)\)", text):
        if not os.path.exists(os.path.join(skill_dir, target)):
            problems.append(f"{name}: broken link {target}")

    corpus = ""
    for root, _, files in os.walk(skill_dir):
        for f in files:
            if f.endswith((".md", ".py", ".json")):
                corpus += open(os.path.join(root, f), encoding="utf-8").read().lower() + "\n"
    for term in denylist:
        if term in corpus:
            problems.append(f"{name}: contains denylisted term (see .isolation-denylist)")
            break
    return problems


def load_denylist(root):
    path = os.path.join(root, ".isolation-denylist")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [t.strip().lower() for t in f if t.strip() and not t.startswith("#")]


def main(argv):
    root = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    skills = os.path.join(root, "skills")
    denylist = load_denylist(root)
    problems = []
    names = sorted(d for d in os.listdir(skills) if os.path.isdir(os.path.join(skills, d)))
    for d in names:
        problems += check_skill(os.path.join(skills, d), denylist)
    total = 0
    for d in names:
        path = os.path.join(skills, d, "SKILL.md")
        if os.path.isfile(path):
            total += len((frontmatter(open(path, encoding="utf-8").read()) or {}).get("description", ""))
    if total > MAX_TOTAL_DESCRIPTION:
        problems.append(f"all skills: descriptions total {total} chars (max {MAX_TOTAL_DESCRIPTION})")
    for p in problems:
        print(p)
    print(f"{len(names)} skills checked, {len(problems)} problems"
          + ("" if denylist else " (no .isolation-denylist)"), file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
