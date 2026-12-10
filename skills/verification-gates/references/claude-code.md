# Claude Code: the stop gate

Wires [scripts/stop_gate.py](../scripts/stop_gate.py) as a Stop hook, so the
agent cannot finish with uncommitted changes and no passing test run recorded
after the last edit.

1. Copy the script to `.claude/hooks/stop_gate.py` in the project.
2. Add `.agent/` to `.gitignore`; the gate keeps its records there.
3. Add to `.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/.claude/hooks/stop_gate.py\" check"
          }
        ]
      }
    ]
  }
}
```

4. Tell the agent, in the instructions file, to run tests as
   `python3 .claude/hooks/stop_gate.py run -- <test command>`.

How it behaves:

- Exit 2 keeps the agent working and shows it the reason.
- When the agent is already continuing because of this hook
  (`stop_hook_active`), it lets the stop through, so it never loops; the event
  is logged.
- Outside a git repository it skips and logs the skip.
- Roll it out in shadow mode first (learning-loop step 4): run `check` from a
  script over recent sessions and read `.agent/hook-log.jsonl` before you turn
  the block on.
