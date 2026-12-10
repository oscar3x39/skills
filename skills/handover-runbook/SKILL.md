---
name: handover-runbook
description: Write SOPs, runbooks, on-call guides and handover documents that someone else can follow without you - purpose, prerequisites, tested copy-pasteable commands labelled with where they run, expected output, verification, rollback and escalation. Use when writing or reviewing a runbook, deployment handover, on-call page or SOP, or when giving someone commands to run on a server.
---

# Handover runbook

A runbook is finished when a colleague who does not have your laptop, your
tools or your memory can follow it at 3 a.m. and know whether it worked.
**Every step says where it runs, what to type, what you should see, and how to
undo it, using only tools the reader has.** Documents fail this in two ways:
the actions drown in background, or the commands depend on something only the
author has.

## Method

### 1. Pick the document shape

| Shape | When | Top of the page |
|---|---|---|
| On-call runbook | Several symptoms, each with its own handling | A table: symptom, check command, what to do |
| Deployment handover | One path, run once per environment | Three lines: what is deployed, which environments, who runs it |
| SOP | A routine task repeated by different people | Purpose and when to use it, then numbered steps |

In an on-call runbook, add a row "nothing is wrong, this is a new environment
going live", pointing to the setup checklist, so a person deploying finds
their entry point.

### 2. Write the skeleton

Every document has these parts, in this order:

1. **Purpose**: one or two sentences on what this does and when to use it.
2. **Prerequisites**: access, accounts, tools and versions the reader needs.
   Collect every input someone must supply (credentials location, ticket,
   values from another team) in one table at step 0.
3. **Steps**: numbered. Inside a step, write sub-actions as plain sentences
   ("first check X; only if it shows Y, do Z") so numbers do not collide.
4. **Verification**: how the reader knows the whole thing worked.
5. **Rollback**: a "symptom, then what to do" table for the steps that can
   go wrong.
6. **Escalation**: who to contact, when (after which check fails or how long),
   and what to bring (the output of which commands).

Done when a reader can answer "what do I need before I start" without reading
past step 0.

### 3. Make every command runnable by someone else

Write each step in the same pattern:

```
On <host role or environment>, in <container or directory>, run:

    <raw command>

Expect: <the line or value that means success>
Undo: <the command or action that reverses it, or "read-only">
```

- Use raw shell, SQL or standard CLI tools. A command that calls your
  personal helper, an agent-only tool or a local alias cannot be handed over.
  Translate it into the plain command it wraps.
- No local paths, personal port mappings or your own host aliases. Use
  placeholders such as `<worker-container>` and show once, near the top, how
  to find the real name (for example `docker ps --format '{{.Names}}'`).
- Name the host by role or alias, never by IP.
- A long, quiet command starts with a line that prints progress, and the
  step says "this takes about N minutes; do not interrupt it".
- Mark each command read-only or write. For a write, add its impact (what
  changes, for whom) and its rollback right next to it.

### 4. Test the commands

- Run every read-only command yourself, in the target or a matching
  environment, and paste the real expected output, trimmed to the line that
  matters.
- For write commands, run them in a non-production environment or have the
  owner dry-run them. Record where each was tested.
- Do not ship a step whose output you have only imagined. If you cannot test
  it, mark it "untested" and say what would test it.

### 5. Keep the main line short

Ask: can a reader act within ten minutes of opening the page?

| Keep in the main line | Fold away or link |
|---|---|
| Check commands, config to paste, queries, the checklist | Background analysis, measurement tables, inventories |
| Warnings that cause damage if missed | Rejected options and why |
| | Incident history and long examples |

Never fold a warning that causes damage when missed (for example a condition
that must be `< '2099-12-31'`, not `< NOW()`). Folded is the same as unwritten.
If reference material is more than about a third of the page, fold more.

### 6. Write the correct practice, in neutral words

- Describe what to do. Do not write steps for checking whether someone else
  did it, and do not write warnings that read as blame. The subject is the
  situation ("if the job is still running"), not a person.
- Prefer "do X, because Y" to "do not do Z". Naming the wrong action invites
  it.
- Use plain engineering words (step, check, symptom). No metaphors or clever
  section names.
- Do not ship "to do", "not implemented yet" or empty placeholders. Finish
  the item, move it to a ticket, or delete it. If a value is missing, list
  what is missing and where to get it in your message to the requester, not
  in the document.

### 7. Hand commands over in a reply

When you give someone commands to run now, not in a document:

1. First sentence: "Your turn: on <host>, <what this does>, because <why you
   cannot run it>."
2. Then what to expect and how to tell if it went wrong.
3. Commands last, so they can be copied without scrolling back. Inline in the
   message, not in a file or clipboard on your machine.

### 8. Cold-read the document

Give it to someone, or a fresh agent with no context, who has only the
listed prerequisites. Note every point where they had to guess. Fix those,
then ship.

## Anti-patterns

- A runbook built on tools only the author has. It looks complete and nobody
  else can run it.
- Twelve chapters of analysis with the three commands that matter in chapter
  nine. The reader needs the action first.
- Expected output written from memory. The first real run shows something
  else and the reader cannot tell whether that is failure.
- Writes without rollback, or a rollback that was never tried.
- Hard-coded container names, ports or paths from one machine.
- Shipping "TBD" sections, which tell the reader the page cannot be trusted.

## Rubric link

Raises **Context Engineering** and **Human-in-the-loop**. Evidence for a 3:
runbooks where every command names where it runs, an expected output from a
real run, and a rollback; a cold read by someone without the author's setup
that needed no help; and one incident or handover where the page was followed
as written.

## Checklist

- [ ] The shape matches the use: on-call table, single-path handover or SOP
- [ ] Purpose, prerequisites, steps, verification, rollback, escalation are present
- [ ] Every command uses tools the reader has, with no local paths or personal tools
- [ ] Every command says where it runs and what output to expect
- [ ] Every write has its impact and rollback next to it
- [ ] Commands were run, and where each was tested is recorded
- [ ] Damaging warnings sit in the main line, not folded
- [ ] A cold read found no step that needed guessing
