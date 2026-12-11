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

## Retirement: log skill loads and remind every 30 days

Wires [scripts/retire.py](../scripts/retire.py). Copy it to `.claude/hooks/`
and merge into `.claude/settings.json`:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Skill",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/.claude/hooks/retire.py\" skill"
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/.claude/hooks/retire.py\" remind"
          }
        ]
      }
    ]
  }
}
```

How it behaves:

- The post-tool hook logs `{"hook": "skill-load", "skill": "<name>"}` when the
  agent loads a skill. A skill the person starts by typing `/<name>` does not
  go through the Skill tool, so it is not logged; count those by hand or
  leave such skills out of the zero-hit judgment.
- The tool input field `skill` is not in the hooks reference. Checked in a
  real session (Claude Code 2.1.345, `claude -p` with this wiring): a skill the
  agent loads is logged; a typed `/<name>` is not. If a later version renames
  the field, the hook logs nothing: check that skill loads appear after
  wiring it.
- Session-start output is added to the agent's context. The reminder stays
  silent until the log covers the report window (60 days), and is worded as
  a note for the person: an earlier imperative wording ("run `retire.py
  report`") made the agent drop the request and run the review (7 turns
  instead of 3 in the same check).
- `report` refuses to judge until the log covers the full window (60 days by
  default).
