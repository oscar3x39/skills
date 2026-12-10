# skills

A growing collection of design principles for working with coding agents,
packaged as [Claude Code](https://code.claude.com) skills.

Each skill is one idea that held up in daily use: a habit that keeps an agent
honest, or a way to judge whether an agent setup is any good. New ones are
added as they prove themselves; old ones are revised or removed when they stop
paying for their place.

## Principles

| Skill | The idea | How it loads |
|---|---|---|
| [verify-first](skills/verify-first/SKILL.md) | Check every name, behaviour and past conclusion against a primary source before answering. Say what is missing instead of guessing. A bug-fix test counts only after it has failed without the fix. | Automatically, when the situation in its description comes up |
| [agentic-rubric-audit](skills/agentic-rubric-audit/SKILL.md) | Score agent systems by fitness and evidence, not by how many agents or hooks they have. 11 system dimensions, 5 personal ones, 0–3 with Unknown and N/A kept honest. | On demand: `/skills:agentic-rubric-audit assess <target>` |

## Install

Inside Claude Code:

```
/plugin marketplace add oscar3x39/skills
/plugin install skills@oscar3x39-skills
```

Plugin skills are namespaced: `/skills:verify-first`, `/skills:agentic-rubric-audit`.

Or copy a single skill by hand:

```bash
git clone https://github.com/oscar3x39/skills.git
mkdir -p ~/.claude/skills
cp -R skills/skills/verify-first ~/.claude/skills/
```

A hand-copied skill is invoked without the prefix, e.g. `/verify-first`.

The skills are plain Markdown. Other agents can use them by putting the
`SKILL.md` text in their instructions; the `scripts/` need only Python 3.9+.

## What makes it into this repo

A principle is added when it:

1. **Fixed a real, repeated failure**, not a hypothetical one.
2. **Is general.** No company, product, customer or stack-specific detail;
   examples are made up.
3. **Is checkable.** It says what to verify or what evidence counts, not just
   "be careful". Anything that must hold every time belongs in a tool or gate,
   not in prose; a skill asks, a gate enforces.
4. **Fits in one SKILL.md.** Long tables and templates go to `references/`,
   loaded only when needed; arithmetic and formatting go to `scripts/`.

## Adding a skill

```
skills/<name>/
  SKILL.md          frontmatter (name, description) + the principle and steps
  references/       optional: detail the agent reads on demand
  scripts/          optional: deterministic helpers, stdlib only
tests/              tests for any script
```

1. Write `skills/<name>/SKILL.md`. The `description` says *when* to use it, in
   the words a user would actually type.
2. Add a row to the table above and a line to [CHANGELOG.md](CHANGELOG.md).
3. Run the checks:

   ```bash
   claude plugin validate ./
   python3 -m unittest discover tests
   ```

4. Bump `version` in `.claude-plugin/plugin.json`.

## Related

[agent-harness-patterns](https://github.com/oscar3x39/agent-harness-patterns)
turns some of these habits into hooks that block when the habit is skipped.

## License

[MIT](LICENSE)
