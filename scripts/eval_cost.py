#!/usr/bin/env python3
"""Compare what each eval case cost with and without the plugin.

Usage: python3 scripts/eval_cost.py <aggregate-result.json> [--markdown]

Reads one `claude plugin eval` result and prints, per case, the mean turns,
agent cost (USD) and seconds per run in each arm, and the change. Fewer turns
and less cost for the same score is the "work faster" evidence; a higher score
that costs more turns is a trade, not a win. Python 3.9+ stdlib only.
"""
import json
import sys

FIELDS = [("turns", "Turns"), ("costUsd", "Cost $"), ("durationSeconds", "Seconds")]


def mean(runs, key):
    vals = [r[key] for r in runs if isinstance(r.get(key), (int, float))]
    return sum(vals) / len(vals) if vals else None


def summarize(result):
    rows = []
    for case in result.get("cases", []):
        arms = case.get("arms", {})
        with_runs, without_runs = arms.get("with", []), arms.get("without", [])
        row = {"case": case.get("name", "?")}
        for key, _ in FIELDS:
            row[key] = (mean(with_runs, key), mean(without_runs, key))
        rows.append(row)
    total = {"case": "All"}
    for key, _ in FIELDS:
        w = [r[key][0] for r in rows if r[key][0] is not None]
        wo = [r[key][1] for r in rows if r[key][1] is not None]
        total[key] = (sum(w) / len(w) if w else None, sum(wo) / len(wo) if wo else None)
    return rows, total


def fmt(v, key):
    if v is None:
        return "-"
    return f"{v:.3f}" if key == "costUsd" else f"{v:.1f}"


def delta(pair, key):
    w, wo = pair
    if w is None or wo is None:
        return "-"
    d = w - wo
    sign = "+" if d > 0 else ""
    return sign + fmt(d, key)


def render(rows, total, markdown):
    head = ["Case"]
    for _, label in FIELDS:
        head += [f"{label} with", f"{label} without", "Δ"]
    lines = []
    if markdown:
        lines.append("| " + " | ".join(head) + " |")
        lines.append("|" + "---|" * len(head))
    else:
        lines.append("\t".join(head))
    for row in rows + [total]:
        cells = [row["case"]]
        for key, _ in FIELDS:
            cells += [fmt(row[key][0], key), fmt(row[key][1], key), delta(row[key], key)]
        if markdown:
            if row is total:
                cells = [f"**{c}**" for c in cells]
            lines.append("| " + " | ".join(cells) + " |")
        else:
            lines.append("\t".join(cells))
    return "\n".join(lines)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    with open(args[0], encoding="utf-8") as f:
        result = json.load(f)
    rows, total = summarize(result)
    if not rows:
        print("no cases in result", file=sys.stderr)
        return 1
    print(render(rows, total, "--markdown" in argv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
