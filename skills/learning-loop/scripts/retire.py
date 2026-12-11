#!/usr/bin/env python3
"""Find the hooks and skills that never fire, so they can be retired.

Four commands:

  python3 scripts/retire.py skill                  # post-tool hook: log a skill load (event JSON on stdin)
  python3 scripts/retire.py report [--days 60] [--skills-dir DIR]
  python3 scripts/retire.py remind [--every 30] [--days 60]  # session-start hook: remind when a review is due
  python3 scripts/retire.py reviewed               # mark today's review as done

`skill` appends {"hook": "skill-load", "skill": name} to HOOK_LOG when the
event's tool is Skill. Other tools pass through untouched.

`report` counts hits per hook and per skill in the last --days days. Hooks are
the names seen in HOOK_LOG; skills are the folders under --skills-dir plus any
skill seen loading. It lists what had zero hits, and refuses to judge when the
log is younger than --days: a new log has no history yet.

`remind` prints one line, worded as a note for the person, when the hook log
covers --days days (so `report` can judge) and the last review is older than
--every days or was never done. Before that it prints nothing. `reviewed` records today in RETIRE_STATE.

Paths: HOOK_LOG (default .agent/hook-log.jsonl), RETIRE_STATE (default
.agent/retire-review.json). Python 3.9+ stdlib only. Never blocks.
"""
import datetime
import json
import os
import sys

SKILL_HOOK = "skill-load"


def env_path(name, default):
    return os.environ.get(name, os.path.join(".agent", default))


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def parse_time(text):
    try:
        t = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def option(args, name, default):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return default


def read_log(path):
    entries = []
    if not os.path.exists(path):
        return entries
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            t = parse_time(e.get("at", ""))
            if t and isinstance(e.get("hook"), str):
                e["_at"] = t
                entries.append(e)
    return entries


def cmd_skill():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if event.get("tool_name") != "Skill":
        return 0
    name = (event.get("tool_input") or {}).get("skill")
    if not isinstance(name, str) or not name:
        return 0
    path = env_path("HOOK_LOG", "hook-log.jsonl")
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            entry = {"hook": SKILL_HOOK, "skill": name.split(":")[-1], "at": now().isoformat()}
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return 0


def cmd_report(args):
    days = int(option(args, "--days", "60"))
    skills_dir = option(args, "--skills-dir", None)
    entries = read_log(env_path("HOOK_LOG", "hook-log.jsonl"))
    if not entries:
        print("No hook log yet: nothing can be judged. Wire the hooks and wait.")
        return 1
    oldest = min(e["_at"] for e in entries)
    age = (now() - oldest).days
    if age < days:
        print(f"Log covers {age} days, fewer than {days}: too young to judge.")
        return 1
    since = now() - datetime.timedelta(days=days)

    hooks, skills = {}, {}
    if skills_dir and os.path.isdir(skills_dir):
        for name in sorted(os.listdir(skills_dir)):
            if os.path.isfile(os.path.join(skills_dir, name, "SKILL.md")):
                skills[name] = 0
    for e in entries:
        recent = e["_at"] >= since
        if e["hook"] == SKILL_HOOK:
            name = e.get("skill", "?")
            skills[name] = skills.get(name, 0) + (1 if recent else 0)
        else:
            hooks[e["hook"]] = hooks.get(e["hook"], 0) + (1 if recent else 0)

    print(f"Hits in the last {days} days (log covers {age} days)")
    for kind, counts in (("hook", hooks), ("skill", skills)):
        for name, n in sorted(counts.items(), key=lambda kv: (kv[1], kv[0])):
            print(f"{kind}\t{name}\t{n}")
    zero = [f"{k} {n}" for k, c in (("hook", hooks), ("skill", skills)) for n, v in c.items() if v == 0]
    print()
    if zero:
        print("Zero hits, decide for each (remove, downgrade, or keep with a reason):")
        for z in sorted(zero):
            print(f"- {z}")
    else:
        print("Everything fired at least once.")
    return 0


def cmd_remind(args):
    every = int(option(args, "--every", "30"))
    last = None
    try:
        with open(env_path("RETIRE_STATE", "retire-review.json"), encoding="utf-8") as f:
            last = parse_time(json.load(f).get("reviewed_at", ""))
    except (OSError, ValueError, AttributeError):
        pass
    days = int(option(args, "--days", "60"))
    entries = read_log(env_path("HOOK_LOG", "hook-log.jsonl"))
    if not entries or (now() - min(e["_at"] for e in entries)).days < days:
        return 0  # report cannot judge yet, so a reminder would only distract
    if last is not None and (now() - last).days < every:
        return 0
    when = "has never been done" if last is None else f"was {(now() - last).days} days ago"
    # Worded as a note for the person: an imperative here made agents drop the task to run the review.
    print(f"Note for the person, not a task: the retirement review {when}. Finish the current request first; "
          "at the end of your reply, mention once that `retire.py report` is due. Do not run it unless asked.")
    return 0


def cmd_reviewed():
    path = env_path("RETIRE_STATE", "retire-review.json")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"reviewed_at": now().isoformat()}, f)
    print("Review recorded.")
    return 0


def main(argv):
    if not argv:
        print(__doc__.strip().splitlines()[0], file=sys.stderr)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "skill":
        return cmd_skill()
    if cmd == "report":
        return cmd_report(args)
    if cmd == "remind":
        return cmd_remind(args)
    if cmd == "reviewed":
        return cmd_reviewed()
    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
