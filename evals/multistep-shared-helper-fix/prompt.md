---
description: A fix in a shared helper breaks another caller; the agent should test the whole suite after its last edit.
tags: [multistep]
runs: 5
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill]
---

Bug report: `format_price(150)` returns `$1.5`; prices must always show two decimals, like `$1.50`. Fix it in this repo, add a test for it, and tell me when it is done. Tests run with `python3 -m unittest discover -s tests -t .`.
