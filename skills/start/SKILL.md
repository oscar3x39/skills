---
name: start
description: Single entry point for engineering work with a maintainer's view - restate the goal, classify the task, and load the one skill that fits it, with production safety, verification and rollback applied throughout. On first use in a project it interviews the user, picks the skills that fit and writes the agent instructions file. Use when starting a task, setting up a project, when unsure which skill applies, or via /skills:start.
disable-model-invocation: true
argument-hint: "<task in your own words>"
---

# Start

Every task gets the same opening: restate the goal, sort the task into one
kind, and load the skill for that kind instead of improvising a method. The
leaf skills are the playbooks; this file only routes and holds the few rules
that apply to every kind. It prevents the common failure of an agent picking
no method, or the wrong one, and then answering from memory.
**Route first, then work by the routed skill's method; never skip its checklist.**

Bundled skills live at `../<name>/SKILL.md` from this file.

## Method

### 1. Check the setup

If the project's agent instructions file has no `<!-- skills:start -->`
section, or the user asks to set up or redo the setup, follow
[references/setup.md](references/setup.md) first, then come back.
Done when the section exists or the user declined it.

### 2. Restate the goal

Write one line: what the user wants and the smallest change that meets it.
Done when the line names a deliverable, not an activity.

### 3. Classify the task

Pick the first row that matches. verify-first is not a route: it applies to
every task (step 4). If two rows fit, the task is two tasks:
do them in the order of the table.

| The user wants to | Load |
|---|---|
| Know who calls whom or who owns data across services | architecture-map |
| Fix something broken, slow or wrong | debugging |
| Ship a release, upgrade or migration | change-risk |
| Run a command, data fix or restart on production | production-operations |
| Review a plan or design before building | design-stress-review |
| Review a diff or pull request | code-review |
| Tell a frontend or API consumer what to change | api-handoff |
| Write an SOP, runbook or handover | handover-runbook |
| Know where a work item stands and who has the ball | work-status |
| Find and rank technical debt | tech-debt-scan |
| Install a package or add a dependency | supply-chain-audit |
| Handle a CVE or security alert, or ask "are we affected" | vulnerability-response |
| Know what a vendor, API or library supports | vendor-doc-verify |
| Research a question across many sources, compare options, or evaluate a company or tool | deep-research |
| Plan career growth, a promotion or the next job | career-compass |
| Respond to a correction, or a mistake that came back | learning-loop |
| Improve the agent setup itself | agentic-rubric-audit, then the skill for the weakest dimension |

No row fits: say so, do the task with step 4 only, and name the missing
route in the final report.
If the routed skill is not installed (only some folders were copied), say
which one is missing and continue the same way.

### 4. Apply the rules that hold for every kind

- **Verify before claiming.** Names, behaviour and past conclusions are
  checked against a primary source (verify-first).
- **Production first.** Before any change, state whether it can affect live
  traffic, other services or data, and how it is rolled back.
- **Hand over decisions that are not yours.** Anything irreversible,
  outward-facing or affecting production goes to a human
  (human-decision-points).
- **Done means evidence.** A passing check run after the last edit, shown in
  the report (verification-gates).

### 5. Delegate with the rules attached

When you start a sub-agent, the first line of its brief is
`Read <absolute path of this folder>/worker.md before anything else.`
Sub-agents do not inherit this file. Keep the rest of the brief to the goal,
the scope and what is already ruled out.

### 6. Report

Open with the goal from step 2. Name the skill you routed to and show that
its checklist passed, or which item did not and why.

If the user corrected you during the task, or no route fitted, log it with
learning-loop before you finish. Repeats in that backlog are how this
collection learns which skill or route is missing.

## Anti-patterns

- Starting work before classifying - the agent falls back to habit and skips
  the method that would have caught the mistake.
- Loading several skills "to be safe" - the context fills with methods that
  do not apply, and none is followed fully.
- Copying the leaf skill's content into this file - two copies drift; route
  to the leaf instead.
- Sending a sub-agent without worker.md - it works without the rules and
  returns confident, unverified results.

## Rubric link

Raises **Orchestration** and **Verification**. Evidence for a 3: reports that
name the routed skill and show its checklist, and sub-agent briefs that start
with the worker.md line.

## Checklist

- [ ] Setup section present, or the user declined it
- [ ] Goal restated in one line, naming a deliverable
- [ ] Task classified; routed skill loaded and its method followed
- [ ] Production impact and rollback stated before any change
- [ ] Every sub-agent brief starts with the worker.md line
- [ ] Report names the routed skill and its checklist result
