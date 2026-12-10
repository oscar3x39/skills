# Setup

Run once per project, or when the user asks to redo it. It turns the
"First week at a new team" steps in FRAMEWORK.md into an interview. Change
no file until the user approves the draft in step 5.

## 1. Read what exists

Look for agent instructions (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules/`),
agent settings and hooks, CI config, and any release or rollback notes.
Summarise what you found in three to five lines. Missing access: say which
file you could not read.

## 2. Ask, one question at a time

At most five questions. Skip any the files already answer. Restate what you
learned before each new question.

1. What do you build, on which stack, and what runs in production?
2. Can the agent reach production, credentials or shared data?
3. What went wrong the last few times an agent helped you, or where do you
   lose the most time?
4. Do you already have rules or skills you want to keep?
5. Do you want a few skills, only the gaps, or the whole set?

## 3. Choose the skills

| What the user named | Skills |
|---|---|
| Invented names, wrong facts, stale conclusions | verify-first, vendor-doc-verify |
| "Fixed" or "done" without proof | verification-gates, debugging |
| Releases that surprised someone | change-risk |
| Risky commands or data fixes on production | production-operations |
| The agent did something it should have asked about | permission-control, human-decision-points |
| Too many questions, or decisions taken without asking | human-decision-points |
| Long sessions, forgotten rules, large bills | context-architecture, token-economy |
| The same mistake again | learning-loop |
| Reviews that miss bugs | code-review, design-stress-review |
| Confusion across services or teams | architecture-map, api-handoff, work-status |
| Handover or on-call pain | handover-runbook |
| New dependencies nobody checked | supply-chain-audit |
| Security alerts that pile up or get dismissed | vulnerability-response, code-review |

- **A few:** at most five skills, from the rows the user named.
- **Only the gaps:** run agentic-rubric-audit on the current setup and take
  the skill for each dimension below 2 (the map is in FRAMEWORK.md).
- **Whole set:** all of them.
- If the agent can reach production, always include permission-control,
  change-risk and production-operations, whatever the choice.

## 4. Draft the instructions section

Write a section of at most 40 lines, between the markers
`<!-- skills:start -->` and `<!-- skills:end -->`, containing:

- one line on what the project is;
- the four rules from step 4 of the start skill, in one line each;
- a routing table limited to the chosen skills;
- where the skills live, and the review date from step 6.

It is an index. Do not copy skill content into it.

## 5. Show, then write

Show the full draft and the target file. Write only after the user says yes.

- A file the agent already reads exists: add the section, or replace the
  text between existing markers. Never touch the rest of the file.
- None exists: create `CLAUDE.md` for Claude Code, `AGENTS.md` for other
  agents.

Then go back to the start skill and do the task the user came with.

## 6. Set a review

Thirty days later, run agentic-rubric-audit again and remove routes and
skills that prevented nothing (learning-loop). If the agent can schedule a
task, offer one; otherwise the date in the section is the reminder.
