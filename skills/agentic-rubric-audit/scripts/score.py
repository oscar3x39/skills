#!/usr/bin/env python3
"""Summarise rubric scores without inventing precision.

Input (stdin or a file path): JSON object of facets, each mapping a dimension
to 0-3, "Unknown" or "N/A":

    {"system": {"Verification": 2, "Evaluation": "Unknown", "Durable Execution": "N/A"},
     "personal": {"Problem Framing": 3}}

For each facet it prints K (scored), U (Unknown), A (N/A), the scored average,
evidence coverage K/(K+U), and when U > 0 the range the full average could take.
Facets are never merged. Standard library only, Python 3.9+.
"""
import json
import sys

UNKNOWN, NA, MAX = "unknown", "n/a", 3


def summarise(dims):
    scores, unknown, na = [], [], []
    for name, value in dims.items():
        if isinstance(value, bool):
            raise ValueError(f"{name}: expected 0-3, 'Unknown' or 'N/A', got {value!r}")
        if isinstance(value, int) and 0 <= value <= MAX:
            scores.append(value)
        elif isinstance(value, str) and value.strip().lower() == UNKNOWN:
            unknown.append(name)
        elif isinstance(value, str) and value.strip().lower() == NA:
            na.append(name)
        else:
            raise ValueError(f"{name}: expected 0-3, 'Unknown' or 'N/A', got {value!r}")
    k, u, total = len(scores), len(unknown), sum(scores)
    out = {"K": k, "U": u, "A": len(na), "unknown": unknown, "na": na}
    out["scored_average"] = round(total / k, 2) if k else None
    out["coverage"] = round(k / (k + u), 2) if k + u else None
    out["range_if_unknown"] = (
        [round(total / (k + u), 2), round((total + MAX * u) / (k + u), 2)] if u else None
    )
    return out


def main(argv):
    raw = open(argv[1]).read() if len(argv) > 1 else sys.stdin.read()
    facets = json.loads(raw)
    if not isinstance(facets, dict) or not all(isinstance(v, dict) for v in facets.values()):
        raise ValueError("expected {facet: {dimension: score}}")
    print(json.dumps({f: summarise(d) for f, d in facets.items()}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main(sys.argv)
    except (ValueError, json.JSONDecodeError, OSError) as e:
        print(f"score.py: {e}", file=sys.stderr)
        sys.exit(1)
