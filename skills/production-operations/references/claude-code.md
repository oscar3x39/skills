# Claude Code: the production guard

Wires [scripts/guard_prod.py](../scripts/guard_prod.py) as a PreToolUse hook.
It blocks remote shells (`ssh`, `kubectl exec`, ...) and, in commands that
run a database client, `UPDATE`/`DELETE` without `WHERE` or with an
always-true one (`WHERE 1=1`), `TRUNCATE`, `DROP` and Redis `KEYS *`,
including SQL read from a file (`mysql db < fix.sql`, `psql -f fix.sql`). It
tells the agent to hand the command to a person instead.

It does not know which host is production, so it also blocks these commands
against a local database, for example a schema file with `DROP TABLE IF
EXISTS`. Run those yourself, or narrow the patterns in your copy.

1. Copy the script to `.claude/hooks/guard_prod.py` in the project, or to
   `~/.claude/hooks/` to guard every project.
2. Add `.agent/` to `.gitignore`.
3. Add to `.claude/settings.json` (for the home folder, use the full path
   instead of `${CLAUDE_PROJECT_DIR}`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/.claude/hooks/guard_prod.py\""
          }
        ]
      }
    ]
  }
}
```

4. Try it before you rely on it:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"ssh db1"}}' | python3 .claude/hooks/guard_prod.py; echo "exit $?"   # 2
echo '{"tool_name":"Bash","tool_input":{"command":"git status"}}' | python3 .claude/hooks/guard_prod.py; echo "exit $?"  # 0
```

Why a settings hook and not a hook in this skill's frontmatter: Claude Code
supports hooks in skill frontmatter, but which variable points at the skill's
own folder inside such a hook is not documented, so the script path could not
be made reliable. A settings hook is always on, which is what a guard should be.

The guard matches text, so it can be fooled by a command built at run time.
Pair it with the permission rules in permission-control (path and MCP tool
rules do not depend on how a shell command is written) and a read-only path
for reads.
