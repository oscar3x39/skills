#!/usr/bin/env python3
"""Improvement backlog for the learning loop: one JSON object per line.

Write items only through this script, so ids stay unique and fields valid.

  python3 scripts/backlog.py add --source "..." --problem "..." --category unverified-claim --severity high
  python3 scripts/backlog.py search unverified-claim     # category, or any text
  python3 scripts/backlog.py list [--status open] [--stale 30]
  python3 scripts/backlog.py update C-004 --status mechanized --mechanism "stop hook: tests-after-last-edit"
  python3 scripts/backlog.py stats
  python3 scripts/backlog.py validate

The file defaults to .agent/backlog.jsonl; set --file or BACKLOG_FILE to change it.
--today YYYY-MM-DD fixes the date (for tests and replays).
"""
import argparse
import datetime
import json
import os
import re
import sys

SEVERITIES = ("low", "medium", "high")
STATUSES = ("open", "mechanized", "closed", "dismissed")
REQUIRED = ("id", "date", "source", "problem", "category", "severity",
            "recurrence", "status", "updated")
ID_RE = re.compile(r"^C-(\d{3,})$")
CATEGORY_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def load(path):
    if not os.path.exists(path):
        return []
    items = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if line.strip():
                try:
                    items.append(json.loads(line))
                except json.JSONDecodeError:
                    sys.exit(f"{path}:{n}: not valid JSON")
    return items


def save(path, items):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def problems(items):
    found, seen = [], set()
    for i, item in enumerate(items, 1):
        where = item.get("id", f"line {i}")
        for field in REQUIRED:
            if not item.get(field):
                found.append(f"{where}: missing {field}")
        if not ID_RE.match(str(item.get("id", ""))):
            found.append(f"{where}: id must look like C-001")
        if item.get("id") in seen:
            found.append(f"{where}: duplicate id")
        seen.add(item.get("id"))
        if item.get("severity") not in SEVERITIES:
            found.append(f"{where}: severity must be one of {', '.join(SEVERITIES)}")
        if item.get("status") not in STATUSES:
            found.append(f"{where}: status must be one of {', '.join(STATUSES)}")
        if not CATEGORY_RE.match(str(item.get("category", ""))):
            found.append(f"{where}: category must be kebab-case")
    return found


def next_id(items):
    nums = [int(m.group(1)) for m in (ID_RE.match(str(i.get("id", ""))) for i in items) if m]
    return f"C-{max(nums, default=0) + 1:03d}"


def cmd_add(args, items, today):
    if not CATEGORY_RE.match(args.category):
        sys.exit("category must be kebab-case, e.g. unverified-claim")
    earlier = [i for i in items if i.get("category") == args.category]
    item = {
        "id": next_id(items),
        "date": today,
        "source": args.source,
        "problem": args.problem,
        "category": args.category,
        "severity": args.severity,
        "recurrence": earlier[0]["id"] if earlier else "first",
        "root_cause": args.root_cause or "",
        "candidate": args.candidate or "",
        "status": "open",
        "mechanism": "",
        "updated": today,
    }
    items.append(item)
    print(item["id"] + (f" (repeat of {item['recurrence']}: make it a mechanism, not a sentence)"
                        if earlier else ""))
    return True


def cmd_search(args, items, today):
    q = args.query.lower()
    hits = [i for i in items if i.get("category") == args.query
            or q in json.dumps(i, ensure_ascii=False).lower()]
    for i in hits:
        print(f"{i['id']}  {i['status']:<10} {i['category']:<20} {i['problem']}")
    if not hits:
        print("no match")
    return False


def cmd_list(args, items, today):
    day = datetime.date.fromisoformat(today)
    for i in items:
        if args.status and i.get("status") != args.status:
            continue
        if args.stale is not None:
            if i.get("status") != "open":
                continue
            age = (day - datetime.date.fromisoformat(i["updated"])).days
            if age < args.stale:
                continue
        print(f"{i['id']}  {i['status']:<10} {i['updated']}  {i['category']:<20} {i['problem']}")
    return False


def cmd_update(args, items, today):
    match = [i for i in items if i.get("id") == args.id]
    if not match:
        sys.exit(f"{args.id}: not found")
    item = match[0]
    if args.status == "mechanized" and not (args.mechanism or item.get("mechanism")):
        sys.exit("mechanized needs --mechanism: name the hook, test or rule that now enforces it")
    if args.status:
        item["status"] = args.status
    if args.mechanism:
        item["mechanism"] = args.mechanism
    item["updated"] = today
    print(f"{item['id']} {item['status']}")
    return True


def cmd_stats(args, items, today):
    cats = {}
    for i in items:
        c = cats.setdefault(i.get("category"), {"items": 0, "repeats": 0, "open": 0})
        c["items"] += 1
        c["repeats"] += i.get("recurrence") != "first"
        c["open"] += i.get("status") == "open"
    print(json.dumps({"total": len(items), "by_category": cats}, indent=2, sort_keys=True))
    return False


def cmd_validate(args, items, today):
    found = problems(items)
    for p in found:
        print(p)
    if found:
        sys.exit(1)
    print(f"{len(items)} items, 0 problems")
    return False


def main(argv=None):
    p = argparse.ArgumentParser(description="Learning-loop improvement backlog")
    p.add_argument("--file", default=os.environ.get("BACKLOG_FILE", ".agent/backlog.jsonl"))
    p.add_argument("--today", default=datetime.date.today().isoformat())
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add")
    a.add_argument("--source", required=True)
    a.add_argument("--problem", required=True)
    a.add_argument("--category", required=True)
    a.add_argument("--severity", required=True, choices=SEVERITIES)
    a.add_argument("--root-cause")
    a.add_argument("--candidate")

    s = sub.add_parser("search")
    s.add_argument("query")

    l = sub.add_parser("list")
    l.add_argument("--status", choices=STATUSES)
    l.add_argument("--stale", type=int, metavar="DAYS")

    u = sub.add_parser("update")
    u.add_argument("id")
    u.add_argument("--status", choices=STATUSES)
    u.add_argument("--mechanism")

    sub.add_parser("stats")
    sub.add_parser("validate")

    args = p.parse_args(argv)
    try:
        datetime.date.fromisoformat(args.today)
    except ValueError:
        sys.exit("--today must be YYYY-MM-DD")
    items = load(args.file)
    if args.cmd != "validate":
        found = problems(items)
        if found:
            sys.exit("backlog is invalid, run validate:\n" + "\n".join(found))
    handler = {"add": cmd_add, "search": cmd_search, "list": cmd_list,
               "update": cmd_update, "stats": cmd_stats, "validate": cmd_validate}[args.cmd]
    if handler(args, items, args.today):
        save(args.file, items)


if __name__ == "__main__":
    main()
