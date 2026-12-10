#!/usr/bin/env python3
"""Notice corrections and make sure each one is logged or dismissed.

Three commands:

  python3 scripts/correction_hook.py prompt          # prompt-submit hook (event JSON on stdin)
  python3 scripts/correction_hook.py stop            # stop hook (event JSON on stdin)
  python3 scripts/correction_hook.py dismiss "why"   # not a correction after all

`prompt` looks for phrases such as "that's wrong" or "you forgot". On a match it
writes a pending marker and tells the agent to fix the task first, then log the
correction with backlog.py. `stop` blocks once while a marker is pending and the
backlog has not changed since the marker was written. `dismiss` clears the
marker and records why, so the detector's false positives can be counted.

Add your own phrases (one regular expression per line, any language) in the file
named by CORRECTION_PATTERNS. Paths: BACKLOG_FILE (default
.agent/backlog.jsonl), CORRECTION_STATE (default .agent/pending-correction.json),
HOOK_LOG (default .agent/hook-log.jsonl).
"""
import datetime
import json
import os
import re
import sys

HOOK = "learning-loop/correction_hook"
DEFAULT_PATTERNS = [
    r"\bthat'?s (wrong|not right|incorrect)\b",
    r"\byou (forgot|missed|didn'?t|did not|broke)\b",
    r"\bnot what i (asked|meant|wanted)\b",
    r"\bwhy did you\b",
    r"\b(again|still) (wrong|broken|failing)\b",
    r"\bi (told|said) you\b",
]


def env_path(name, default):
    return os.environ.get(name, os.path.join(".agent", default))


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def log(entry):
    try:
        path = env_path("HOOK_LOG", "hook-log.jsonl")
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        entry.update(hook=HOOK, at=now())
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass


def patterns():
    extra = []
    path = os.environ.get("CORRECTION_PATTERNS")
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            extra = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    return [re.compile(p, re.I) for p in DEFAULT_PATTERNS + extra]


def read_event():
    try:
        return json.load(sys.stdin)
    except ValueError:
        return None


def mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def cmd_prompt():
    event = read_event()
    if event is None:
        log({"decision": "error", "detail": "unreadable prompt event"})
        return 0  # never block what the person typed
    text = str(event.get("prompt", ""))
    hit = next((p.pattern for p in patterns() if p.search(text)), None)
    if not hit:
        return 0
    state = env_path("CORRECTION_STATE", "pending-correction.json")
    os.makedirs(os.path.dirname(os.path.abspath(state)), exist_ok=True)
    with open(state, "w", encoding="utf-8") as f:
        json.dump({"at": now(), "pattern": hit, "prompt": text[:300]}, f, ensure_ascii=False)
    log({"decision": "flag", "pattern": hit})
    print("This looks like a correction. Fix the task first. Before you finish, log it with "
          "learning-loop (scripts/backlog.py add ...), or run "
          "`correction_hook.py dismiss \"<why>\"` if it is not a correction.")
    return 0


def cmd_stop():
    event = read_event() or {}
    state = env_path("CORRECTION_STATE", "pending-correction.json")
    if not os.path.exists(state):
        return 0
    if mtime(env_path("BACKLOG_FILE", "backlog.jsonl")) > mtime(state):
        os.remove(state)
        log({"decision": "logged"})
        return 0
    if event.get("stop_hook_active"):
        log({"decision": "allow", "detail": "already continuing after a block"})
        return 0
    print("A correction was flagged this session and is not logged yet. Log it with "
          "scripts/backlog.py add, or dismiss it with "
          "`correction_hook.py dismiss \"<why>\"`.", file=sys.stderr)
    log({"decision": "block"})
    return 2


def cmd_dismiss(reason):
    if not reason:
        sys.exit("dismiss needs a reason")
    state = env_path("CORRECTION_STATE", "pending-correction.json")
    if os.path.exists(state):
        os.remove(state)
    log({"decision": "dismiss", "reason": reason})
    print("dismissed")
    return 0


def main():
    args = sys.argv[1:]
    if args[:1] == ["prompt"]:
        return cmd_prompt()
    if args[:1] == ["stop"]:
        return cmd_stop()
    if args[:1] == ["dismiss"]:
        return cmd_dismiss(" ".join(args[1:]).strip())
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
