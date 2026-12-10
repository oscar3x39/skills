#!/usr/bin/env python3
"""IPIP 50-item Big-Five markers: print the questionnaire or score answers.

Items, keys and scoring follow https://ipip.ori.org/new_ipip-50-item-scale.htm
and https://ipip.ori.org/newScoringInstructions.htm. The IPIP is in the public
domain (https://ipip.ori.org/newPermission.htm).

Usage:
  python3 scripts/big_five.py questions            # numbered items + scale
  python3 scripts/big_five.py score answers.json   # {"1": 4, "2": 2, ...} all 50, 1-5

Scores are raw sums (10-50) and means (1-5) per trait. There are no population
norms here, so the output never claims a percentile. Stdlib only, Python 3.9+.
"""
import json
import sys

TRAITS = {
    "E": "Extraversion",
    "A": "Agreeableness",
    "C": "Conscientiousness",
    "S": "Emotional Stability",
    "O": "Intellect / Imagination",
}
CYCLE = "EACSO"  # item n belongs to CYCLE[(n - 1) % 5]
MINUS = {2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 29, 30, 32,
         34, 36, 38, 39, 44, 46, 49}  # 24 minus-keyed, 26 plus-keyed
ITEMS = [
    "Am the life of the party.", "Feel little concern for others.", "Am always prepared.",
    "Get stressed out easily.", "Have a rich vocabulary.", "Don't talk a lot.",
    "Am interested in people.", "Leave my belongings around.", "Am relaxed most of the time.",
    "Have difficulty understanding abstract ideas.", "Feel comfortable around people.",
    "Insult people.", "Pay attention to details.", "Worry about things.",
    "Have a vivid imagination.", "Keep in the background.", "Sympathize with others' feelings.",
    "Make a mess of things.", "Seldom feel blue.", "Am not interested in abstract ideas.",
    "Start conversations.", "Am not interested in other people's problems.",
    "Get chores done right away.", "Am easily disturbed.", "Have excellent ideas.",
    "Have little to say.", "Have a soft heart.",
    "Often forget to put things back in their proper place.", "Get upset easily.",
    "Do not have a good imagination.", "Talk to a lot of different people at parties.",
    "Am not really interested in others.", "Like order.", "Change my mood a lot.",
    "Am quick to understand things.", "Don't like to draw attention to myself.",
    "Take time out for others.", "Shirk my duties.", "Have frequent mood swings.",
    "Use difficult words.", "Don't mind being the center of attention.",
    "Feel others' emotions.", "Follow a schedule.", "Get irritated easily.",
    "Spend time reflecting on things.", "Am quiet around strangers.",
    "Make people feel at ease.", "Am exacting in my work.", "Often feel blue.",
    "Am full of ideas.",
]
SCALE = ["Very Inaccurate", "Moderately Inaccurate", "Neither Accurate Nor Inaccurate",
         "Moderately Accurate", "Very Accurate"]


def questions():
    lines = ["Describe yourself as you generally are now, not as you wish to be.",
             "Answer each item 1-5:"]
    lines += [f"  {i}. {s}" for i, s in enumerate(SCALE, 1)]
    lines.append("")
    lines += [f"{n}. {text}" for n, text in enumerate(ITEMS, 1)]
    return "\n".join(lines)


def score(answers):
    missing = [n for n in range(1, 51) if str(n) not in answers]
    if missing:
        raise ValueError(f"missing answers for items {missing}")
    totals = {k: 0 for k in TRAITS}
    for n in range(1, 51):
        v = answers[str(n)]
        if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 5:
            raise ValueError(f"item {n}: expected an integer 1-5, got {v!r}")
        totals[CYCLE[(n - 1) % 5]] += (6 - v) if n in MINUS else v
    return {TRAITS[k]: {"raw": t, "mean": round(t / 10, 2)} for k, t in totals.items()}


def main(argv):
    if len(argv) >= 2 and argv[1] == "questions":
        print(questions())
    elif len(argv) == 3 and argv[1] == "score":
        with open(argv[2], encoding="utf-8") as f:
            print(json.dumps(score(json.load(f)), indent=2))
    else:
        print(__doc__.strip().split("\n\n")[2], file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"big_five.py: {e}", file=sys.stderr)
        sys.exit(1)
