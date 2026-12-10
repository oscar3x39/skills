# Claude Code: the correction detector

Wires [scripts/correction_hook.py](../scripts/correction_hook.py) so a
correction is noticed when it is typed, and the agent cannot finish until it
is logged with [scripts/backlog.py](../scripts/backlog.py) or dismissed.

1. Copy both scripts to `.claude/hooks/` in the project.
2. Add `.agent/` to `.gitignore`.
3. Add to `.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/.claude/hooks/correction_hook.py\" prompt"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/.claude/hooks/correction_hook.py\" stop"
          }
        ]
      }
    ]
  }
}
```

4. Optional: phrases in your own language, one regular expression per line,
   in a file named by `CORRECTION_PATTERNS`, for example:

```text
# corrections in Traditional Chinese
不對
你忘了
不是我要的
又錯
```

How it behaves:

- The prompt hook never blocks what the person typed; it only adds a note for
  the agent and writes `.agent/pending-correction.json`.
- The stop hook blocks once while a flag is pending and the backlog has not
  changed since. A second stop in a row goes through and is logged.
- Every flag, dismissal and block goes to `.agent/hook-log.jsonl`. Count
  dismissals per pattern each month: a pattern that is mostly dismissed is a
  false positive; remove it.
