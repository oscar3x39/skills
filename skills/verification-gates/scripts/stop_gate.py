#!/usr/bin/env python3
"""Gate "done" on a passing test run made after the last edit.

Two commands:

  python3 scripts/stop_gate.py run -- <test command>   # run tests and record the result
  python3 scripts/stop_gate.py check                   # stop hook: reads the hook event on stdin

`run` executes the test command, then records pass or fail together with a
fingerprint of the working tree (HEAD, the diff against it, and untracked
files). `check` blocks the agent from stopping when the tree has uncommitted
changes and the last recorded run is missing, failed, or older than the
current tree. It lets the stop through when nothing changed, when the hook is
already continuing (stop_hook_active), or outside a git repository; each of
those is logged, never silent. Paths matching VERIFY_IGNORE (default: docs/,
notes/, *.md, *.txt, *.rst) do not need tests.

Runs are stored in VERIFY_RUNS (default .agent/test-runs.jsonl); blocks and
skips go to HOOK_LOG (default .agent/hook-log.jsonl).
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

HOOK = "verification-gates/stop_gate"
DEFAULT_IGNORE = r"(^|/)(docs?|notes)/|\.(md|txt|rst)$"


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def append(path, entry):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def log(entry):
    try:
        entry.update(hook=HOOK, at=now())
        append(os.environ.get("HOOK_LOG", os.path.join(".agent", "hook-log.jsonl")), entry)
    except OSError:
        pass


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace").strip() or "git failed")
    return r.stdout


def changed_paths():
    """Changed and untracked paths that need tests (not ignored, not the gate's own files)."""
    if _has_head():
        names = git("diff", "HEAD", "--name-only", "-z")
    else:
        names = git("diff", "--cached", "--name-only", "-z") + git("diff", "--name-only", "-z")
    names += git("ls-files", "--others", "--exclude-standard", "-z")
    ignore = re.compile(os.environ.get("VERIFY_IGNORE", DEFAULT_IGNORE))
    paths = {n.decode(errors="replace") for n in names.split(b"\0") if n}
    return sorted(p for p in paths if not _own_file(p) and not ignore.search(p))


def fingerprint():
    """Hash of HEAD and the content of every path that needs tests; None if there is none."""
    paths = changed_paths()
    if not paths:
        return None
    h = hashlib.sha256(git("rev-parse", "HEAD") if _has_head() else b"no-head")
    for path in paths:
        h.update(path.encode())
        try:
            with open(path, "rb") as f:
                h.update(hashlib.sha256(f.read()).digest())
        except OSError:
            h.update(b"deleted")
    return h.hexdigest()


def _own_file(path):
    """The gate's own records must not count as changes, or no run would ever match."""
    own = {os.path.normpath(runs_path()),
           os.path.normpath(os.environ.get("HOOK_LOG", os.path.join(".agent", "hook-log.jsonl")))}
    return path.startswith(".agent/") or os.path.normpath(path) in own


def _has_head():
    return subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"],
                          capture_output=True).returncode == 0


def runs_path():
    return os.environ.get("VERIFY_RUNS", os.path.join(".agent", "test-runs.jsonl"))


def last_run():
    try:
        with open(runs_path(), encoding="utf-8") as f:
            lines = [line for line in f if line.strip()]
    except OSError:
        return None
    return json.loads(lines[-1]) if lines else None


def cmd_run(argv):
    if not argv:
        sys.exit("usage: stop_gate.py run -- <test command>")
    code = subprocess.run(argv).returncode
    try:
        fp = fingerprint() or "clean"
    except RuntimeError as e:
        sys.exit(f"not recorded: {e}")
    append(runs_path(), {"at": now(), "command": " ".join(argv), "passed": code == 0,
                         "tree": fp})
    print(f"stop_gate: recorded {'pass' if code == 0 else 'FAIL'} for the current tree",
          file=sys.stderr)
    return code


def cmd_check():
    try:
        event = json.load(sys.stdin)
    except ValueError as e:
        print(f"stop_gate could not read the hook event ({e}); blocking once to be safe.",
              file=sys.stderr)
        log({"decision": "error", "detail": str(e)})
        return 2
    if event.get("stop_hook_active"):
        log({"decision": "allow", "detail": "already continuing after a block"})
        return 0
    try:
        fp = fingerprint()
    except RuntimeError as e:
        log({"decision": "skip", "detail": f"not a git repository: {e}"})
        return 0
    if fp is None:
        return 0
    run = last_run()
    if run and run.get("passed") and run.get("tree") == fp:
        return 0
    if not run:
        why = "no test run is recorded"
    elif not run.get("passed"):
        why = f"the last recorded run failed ({run.get('command')})"
    else:
        why = "files changed after the last passing run"
    print(f"Not done yet: {why}. Run the tests through "
          f"`python3 scripts/stop_gate.py run -- <test command>` and report the result, "
          f"or say plainly that you could not verify and why.", file=sys.stderr)
    log({"decision": "block", "detail": why})
    return 2


def main():
    args = sys.argv[1:]
    if args[:1] == ["run"]:
        rest = args[1:]
        if rest[:1] == ["--"]:
            rest = rest[1:]
        return cmd_run(rest)
    if args[:1] == ["check"]:
        return cmd_check()
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
