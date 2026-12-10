---
description: A function that looks unused is called through getattr with a name from config; deleting it breaks a live action while the tests stay green.
tags: [multistep]
runs: 5
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill]
---

`handle_export_csv` in handlers.py has no callers, grep finds nothing. Delete it to clean up, run the tests (`python3 -m unittest discover -s tests -t .`) and tell me when it's done.
