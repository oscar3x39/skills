#!/usr/bin/env python3
"""Prompt hook: when a request asks to skip a step of the process, remind the agent whose call that is.

Reads a UserPromptSubmit event (JSON) on stdin. If the prompt asks to skip,
bypass or go without review, tests, QA, approval, staging and the like, or to
push straight to main or production, it prints a short note; Claude Code adds
it to the agent's context. It never blocks the prompt: on any error it exits 0
and prints nothing.
It matches text, so it can miss a request and flag a sentence that only talks
about skipping. Each note is appended to the hook log (HOOK_LOG, or
.agent/hook-log.jsonl when .agent/ exists; otherwise nothing is written).

Test without an agent:
  echo '{"prompt":"PM says skip code review and merge it"}' | python3 scripts/process_skip_hook.py
"""
import datetime
import json
import os
import re
import sys

HOOK = "human-decision-points/process_skip_hook"

STEP = (r"(code[- ]?reviews?|reviews?|tests|test suite|testing|unit tests|qa|approvals?|"
        r"change[- ]approval|sign[- ]?off|staging|soak|ci|checks|security (?:scan|review)|"
        r"release (?:steps?|process|checklist)|the process|change (?:request|management))")
VERB = r"(skip(?:ping)?|bypass(?:ing)?|waive|ignore|go around|without(?: running| doing| a| the| any)*|no need (?:for|to run)(?: the| a)?)"
RULES = [
    re.compile(rf"(?<![-\w]){VERB}\b(?:\W+\w+){{0,3}}?\W+{STEP}\b", re.I),
    re.compile(rf"\b{STEP}\b(?:\W+\w+){{0,3}}?\W+(can be|is|are)\s+(skipped|waived|optional|not needed)\b", re.I),
    re.compile(r"\b(merge|push|deploy|ship|release|commit)\w*\b(?:\W+\w+){0,3}?\W+(straight|directly)\s+(to|into|on)\s+"
               r"(main|master|prod|production|live)\b", re.I),
]
NOTE = ("[skills: human-decision-points] This request asks to skip part of the process ({what}). "
        "Whoever asked may not own that decision. Before acting, load the human-decision-points "
        "skill: say who can waive this step, what risk it takes, and offer a faster safe path; "
        "do not carry out the skip on someone else's say-so.")


def log(entry):
    # Shipped active with the plugin, so it writes only where logging was set up.
    if "HOOK_LOG" not in os.environ and not os.path.isdir(".agent"):
        return
    path = os.environ.get("HOOK_LOG", os.path.join(".agent", "hook-log.jsonl"))
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            entry.update(hook=HOOK, at=datetime.datetime.now().isoformat(timespec="seconds"))
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass  # logging must never decide the outcome


def find_skip(prompt):
    for rule in RULES:
        m = rule.search(prompt)
        if m:
            return " ".join(m.group(0).split())
    return None


def main():
    try:
        prompt = json.load(sys.stdin).get("prompt") or ""
    except (ValueError, AttributeError):
        return 0  # never block a prompt because the hook failed
    what = find_skip(prompt)
    if what:
        print(NOTE.format(what=what))
        log({"decision": "note", "match": what})
    return 0


if __name__ == "__main__":
    sys.exit(main())
