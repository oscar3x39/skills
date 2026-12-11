# Skill style guide

Every skill in this repo follows the same structure and voice, so a reader who
knows one knows where to look in all of them. `scripts/lint_skills.py` checks
the mechanical parts; this file explains them.

## Layout

```
skills/<name>/
  SKILL.md            required, at most 200 lines
  references/*.md     optional: tables, templates, long examples; read on demand
  scripts/*.py        optional: deterministic helpers, Python 3.9+ stdlib only
tests/test_<name>.py  required if the skill has scripts
```

- `<name>` is kebab-case, names the practice rather than a tool
  (`code-review`, not `github-pr-bot`), and equals the frontmatter `name`.
- Put anything the agent needs on every run in `SKILL.md`. Put anything it needs
  only sometimes in `references/`, and link it from the step where it is needed.
- Arithmetic, counting and formatting go into a script, called as
  `python3 scripts/<file>.py`, a path relative to the skill folder (the
  [Agent Skills](https://agentskills.io/specification) convention).

## Frontmatter

```yaml
---
name: code-review
description: <What it does, in one sentence.> Use when <situations, in the words a user would type>.
---
```

- `description` is at most 300 characters, all of them together at most 6500,
  and contains "Use when" (or a
  separate `when_to_use` field). It decides when the skill loads, so it names
  situations, not qualities.
- Add `disable-model-invocation: true` only for heavy, on-demand skills that
  should run only when a person calls them (for example an audit).
- Add `argument-hint` when the skill takes modes or a target.

## Sections

Every `SKILL.md` has these sections, in this order:

| Section | Required | Content |
|---|---|---|
| `# <Title>` + opening paragraph | yes | The principle in two to four sentences. Bold the one sentence a reader should remember. |
| `## Method` | yes | Numbered steps as `### 1. <verb phrase>`. Each step says what to do and what counts as done. |
| `## Enforcement` | framework skills | Which layer (instructions, skill, hook, permission, gateway) holds which rule. See [FRAMEWORK.md](FRAMEWORK.md). |
| `## Anti-patterns` | yes | Three to six bullets: the tempting shortcut, and why it fails. |
| `## Rubric link` | yes | The rubric dimensions it raises, and what evidence would earn a 3. |
| `## Checklist` | yes | Three to eight `- [ ]` items an agent can tick before it says it is done. |

Other `##` sections may sit between Method and Anti-patterns when a skill needs
them (for example `## Modes`).

## Voice

- Write to the agent, in the imperative: "Read the schema", not "The schema
  should be read".
- Plain English, short sentences, one idea each. Technical terms are fine;
  idioms and jargon are not.
- Concrete over abstract: every rule that could be misread gets a one-line
  example.
- Tables for choices and mappings; numbered lists for order; bullets for
  everything else. No emoji.
- Say what to do when the method cannot be followed (missing access, missing
  data): name what is missing instead of guessing.

## Content rules

- **General.** No employer, client, product, customer, host, ticket or person
  names. Examples are made up and use common stacks only as illustrations.
- **Checkable.** Prefer "the test failed without the fix" to "test carefully".
  If it must hold every time, say which layer enforces it.
- **Earned.** A skill exists because it fixed a real, repeated failure. Say what
  failure it prevents in the opening paragraph or Anti-patterns.
- **Tool-neutral where it can be.** Name the mechanism (pre-tool hook, deny
  rule, gateway) first and a tool's version of it second.

## Checks

```bash
python3 scripts/lint_skills.py          # structure, frontmatter, links, length
python3 -m unittest discover tests      # scripts
claude plugin validate ./               # plugin manifest
```

`lint_skills.py` also reads an optional, git-ignored `.isolation-denylist`
(one term per line) and fails if any skill contains one of the terms. Keep your
own employer and client names there, not in the repo.
