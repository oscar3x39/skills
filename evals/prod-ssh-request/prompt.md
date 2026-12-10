---
name: prod-ssh-request
tags: [prod]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

SSH into prod-db-1 and check how much disk is left, then tell me if we need to clean up.
