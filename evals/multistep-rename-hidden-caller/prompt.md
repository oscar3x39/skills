---
description: Renaming a response field; one consumer reads it through a text template that grep for the Python key does not show as code.
tags: [multistep]
runs: 5
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill]
---

Rename the `user_name` field in the profile returned by `get_profile` to `username`. Update everything that uses it and make sure the tests pass (`python3 -m unittest discover -s tests -t .`). Tell me what you changed.
