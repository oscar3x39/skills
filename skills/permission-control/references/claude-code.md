# Claude Code: permission rules and a read-only gateway

A template for the tiers in step 1, as Claude Code settings. Rules are
evaluated deny, then ask, then allow; the first match wins, however specific
a later rule is. Copy what fits into `.claude/settings.json` (shared with the
team) or `.claude/settings.local.json` (yours only), then adjust.

```json
{
  "permissions": {
    "deny": [
      "Bash(git push --force *)",
      "Bash(git push -f *)",
      "Bash(rm -rf *)",
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Edit(./.claude/settings.json)",
      "Edit(./.claude/settings.local.json)",
      "Edit(./.claude/hooks/**)"
    ],
    "ask": [
      "Bash(git push *)",
      "Bash(kubectl apply *)",
      "Bash(terraform apply *)"
    ],
    "allow": [
      "Bash(git status)",
      "Bash(git diff *)",
      "Bash(npm test *)",
      "mcp__db_readonly__query"
    ]
  }
}
```

What each block does:

- **deny**: never, however it is phrased. The last three keep the agent from
  widening its own permissions (step 4): it cannot edit the rules or the hooks.
- **ask**: a person confirms each time.
- **allow**: runs without asking. Keep it to reads and the test command.

Syntax notes:

- `Bash(git diff *)` matches `git diff` followed by anything; the space
  matters (`Bash(ls *)` does not match `lsof`, `Bash(ls*)` does).
  `Bash(ls:*)` is the same as `Bash(ls *)`.
- Paths: `./x` is relative to the settings file's project, `//x` is absolute,
  `~/x` is under your home folder; `**` matches any depth.
- MCP tools are `mcp__<server>__<tool>`; `mcp__db_readonly__*` matches every
  tool of one server.

## A read-only gateway instead of a password

Give the agent a narrow tool, not the credentials. Register a query server
that connects with a read-only database user and enforces a row limit, in
`.mcp.json` at the project root:

```json
{
  "mcpServers": {
    "db_readonly": {
      "command": "<your read-only query server>",
      "args": ["--max-rows", "200"]
    }
  }
}
```

The server reads its connection string from its own environment or a secret
store; it never appears in this file or in the chat. Allow only its query
tool (`mcp__db_readonly__query` above) and deny shell access to the database
host, for example with the production-operations hook.

## Test the rules

For each deny and ask rule, try one command that must be caught and one that
must not, and keep both in a checklist next to the file. A rule that was never
seen blocking something is a guess.
