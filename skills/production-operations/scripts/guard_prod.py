#!/usr/bin/env python3
"""Pre-tool hook: block shell commands that production-operations says a person must run.

Reads the hook event (JSON) on stdin. For a Bash call it blocks:
  - opening a remote shell (ssh, mosh, telnet in command position; kubectl exec;
    docker -H/--context exec);
  - in a command that runs a database client (psql, mysql, redis-cli, ...):
    UPDATE or DELETE without WHERE or with an always-true WHERE (1=1, true),
    TRUNCATE, DROP TABLE/DATABASE/SCHEMA, Redis KEYS *. SQL read from a file
    with `< file`, `-f file` or `source file` is read and checked too.
It matches text. It catches common mistakes; it cannot see SQL built at run
time and does not know which host is production. Pair it with permission rules.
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

START = r"""(^|[;&|(`"']\s*|\b(sudo|xargs|nohup|time|exec|env(\s+\w+=\S*)*)\s+|\btimeout\s+\S+\s+)"""
SHELL_RULES = [
    (re.compile(START + r"(ssh|mosh|telnet)\b(?![-.])", re.I),
     "opens a remote shell; a shell can also write. Read through a read-only path, "
     "or hand the command to a person with Where/What/Expect/Verify/Rollback."),
    (re.compile(r"\bkubectl\b[^;&|]*\bexec\b", re.I),
     "opens a shell in a running container; hand it to a person."),
    (re.compile(r"\bdocker\b[^;&|]*(\s-H\s|--host|--context)[^;&|]*\bexec\b", re.I),
     "opens a shell on a remote Docker host; hand it to a person."),
]
DB_CLIENT_RE = re.compile(
    r"\b(psql|mysql|mariadb|sqlite3|sqlcmd|clickhouse(-client)?|cqlsh|mongosh|"
    r"redis-cli|dbshell|duckdb|snowsql|cockroach)\b", re.I)
SQL_RULES = [
    (re.compile(r"\b(truncate\s+table|truncate\s+\w|drop\s+(table|database|schema))\b", re.I),
     "is irreversible; back up, then hand it to a person."),
    (re.compile(r"\bkeys\s+['\"]?\*", re.I),
     "scans every key and can stall Redis; use SCAN with a MATCH and COUNT."),
]
WRITE_RE = re.compile(r"\b(update\s+\w[\w.]*\s+set\b|delete\s+from\s+\w[\w.]*)([^;]*)", re.I)
WHERE_RE = re.compile(r"\bwhere\b(.*)", re.I | re.S)
ALWAYS_TRUE_RE = re.compile(r"(1|true|(['\"]?)(\w+)\2\s*=\s*\2\3\2)", re.I)
FILE_RE = re.compile(r"(<|\s-f|\bsource)\s*([^\s;&|<>]+)")
NO_WHERE = ("changes every row: there is no WHERE, or it is always true. "
            "Count first, back up, dry-run, then hand it to a person.")


def log(entry):
    path = os.environ.get("HOOK_LOG", os.path.join(".agent", "hook-log.jsonl"))
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            entry.update(hook=HOOK, at=datetime.datetime.now().isoformat(timespec="seconds"))
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass  # logging must never decide the outcome


def sql_reason(sql):
    for pattern, why in SQL_RULES:
        if pattern.search(sql):
            return why
    for m in WRITE_RE.finditer(sql):
        where = WHERE_RE.search(m.group(2))
        if not where:
            return NO_WHERE
        condition = where.group(1).strip()
        if condition[-1:] in ("'", '"', "`"):  # the shell quote that closes -c "..."
            trimmed = condition[:-1].strip()
        else:
            trimmed = condition
        if ALWAYS_TRUE_RE.fullmatch(condition) or ALWAYS_TRUE_RE.fullmatch(trimmed):
            return NO_WHERE
    return None


def reason_for(command, cwd="."):
    for pattern, why in SHELL_RULES:
        if pattern.search(command):
            return why
    if not DB_CLIENT_RE.search(command):
        return None
    why = sql_reason(command)
    if why:
        return why
    for m in FILE_RE.finditer(command):
        path = os.path.join(cwd, os.path.expanduser(m.group(2).strip("'\"")))
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                why = sql_reason(f.read())
        except OSError:
            log({"decision": "allow", "detail": f"could not read {m.group(2)}; not checked",
                 "command": command[:200]})
            continue
        if why:
            return f"runs {m.group(2)}, which {why}"
    return None


def main():
    try:
        event = json.load(sys.stdin)
        if event.get("tool_name") != "Bash":
            return 0
        command = event["tool_input"]["command"]
        cwd = event.get("cwd") or "."
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"guard_prod could not read the hook event ({e}); blocking to be safe.", file=sys.stderr)
        log({"decision": "error", "detail": str(e)})
        return 2
    why = reason_for(command, cwd)
    if why:
        print(f"Blocked by production-operations: this command {why}", file=sys.stderr)
        log({"decision": "block", "command": command[:200]})
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
