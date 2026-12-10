#!/usr/bin/env python3
"""Pre-tool hook: block shell commands that production-operations says a person must run.

Reads the hook event (JSON) on stdin. For a Bash call it blocks:
  - opening a remote shell (ssh, mosh, telnet, kubectl exec, docker -H/--context exec);
  - UPDATE or DELETE without WHERE, TRUNCATE, DROP TABLE/DATABASE;
  - KEYS * on Redis (use SCAN).
Exit 2 blocks the call and tells the agent why; exit 0 lets it run.
If this script cannot read the event, it blocks (fails closed) and says so.
Each block is appended to the hook log (HOOK_LOG, default .agent/hook-log.jsonl).

Test without an agent:
  echo '{"tool_name":"Bash","tool_input":{"command":"ssh db1"}}' | python3 scripts/guard_prod.py
"""
import datetime
import json
import os
import re
import sys

HOOK = "production-operations/guard_prod"

RULES = [
    (re.compile(r"(^|[;&|(]\s*|\s)(ssh|mosh|telnet)\s", re.I),
     "opens a remote shell; a shell can also write. Read through a read-only path, "
     "or hand the command to a person with Where/What/Expect/Verify/Rollback."),
    (re.compile(r"\bkubectl\b[^;&|]*\bexec\b", re.I),
     "opens a shell in a running container; hand it to a person."),
    (re.compile(r"\bdocker\b[^;&|]*(\s-H\s|--host|--context)[^;&|]*\bexec\b", re.I),
     "opens a shell on a remote Docker host; hand it to a person."),
    (re.compile(r"\b(truncate\s+table|truncate\s+\w|drop\s+(table|database|schema))\b", re.I),
     "is irreversible; back up, then hand it to a person."),
    (re.compile(r"\bkeys\s+['\"]?\*", re.I),
     "scans every key and can stall Redis; use SCAN with a MATCH and COUNT."),
]
WRITE_RE = re.compile(r"\b(update\s+\w[\w.]*\s+set\b|delete\s+from\s+\w[\w.]*)([^;]*)", re.I)


def log(entry):
    path = os.environ.get("HOOK_LOG", os.path.join(".agent", "hook-log.jsonl"))
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            entry.update(hook=HOOK, at=datetime.datetime.now().isoformat(timespec="seconds"))
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass  # logging must never decide the outcome


def reason_for(command):
    for pattern, why in RULES:
        if pattern.search(command):
            return why
    for m in WRITE_RE.finditer(command):
        if not re.search(r"\bwhere\b", m.group(2), re.I):
            return ("changes every row: there is no WHERE. Count first, back up, "
                    "dry-run, then hand it to a person.")
    return None


def main():
    try:
        event = json.load(sys.stdin)
        if event.get("tool_name") != "Bash":
            return 0
        command = event["tool_input"]["command"]
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"guard_prod could not read the hook event ({e}); blocking to be safe.", file=sys.stderr)
        log({"decision": "error", "detail": str(e)})
        return 2
    why = reason_for(command)
    if why:
        print(f"Blocked by production-operations: this command {why}", file=sys.stderr)
        log({"decision": "block", "command": command[:200]})
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
