---
name: design-stress-review
description: Stress-test a plan or design before anything is built, one question at a time, through lenses such as production safety, product fit, architecture, API contracts, technical debt and maintainability. A plan mode lists every step and open decision first, settles them one by one, then runs to the end. Use when someone shares a design or plan for review, asks "poke holes in this", "is this safe to ship", or is about to start non-trivial work with several open decisions.
argument-hint: "[safety|product|arch|api|debt|maintain|full|plan <task>]"
---

# Design stress review

A design is cheapest to fix before it is built. **Walk every branch of the
decision tree, one question at a time, with a recommended answer, and answer
from the code whenever the code can answer.** The failure this prevents: work
that starts with open questions, stops every few steps to ask a new one, and
ships with the question nobody asked (no rollback, a consumer that breaks).

## Method

### 1. Pick the mode

| Input | Mode |
|---|---|
| A lens name (`safety`, `product`, `arch`, `api`, `debt`, `maintain`) | Review through that lens |
| `full` | All lenses in the order of the table in step 3 |
| `plan <task>`, a task description, or work in progress with open decisions | Plan mode (steps 4 to 7) |
| No argument, a finished design to review | `safety` |
| Unsure | Plan mode. A review that should have been a plan produces a new list of questions every turn |

### 2. Check facts before asking

Any question the code, config, history or docs can answer, answer yourself
first. Ask a human only about intent, priority, risk appetite and inputs you
cannot reach. Each question carries your recommended answer and the evidence
for it.

### 3. Review through the lens

Go through the questions for the lens in order. Raise one finding at a time,
each with its consequence and a concrete alternative. In `full`, close each
lens with a two-line summary before the next.

| Lens | Viewpoint | Questions |
|---|---|---|
| `safety` | The maintainer | Does it touch production, and what is the rollback path? Are producers and consumers changed together, and is any repo missed? Is it backward compatible (fields added, never removed or renamed)? Is the migration reversible, batched on large tables, free of long locks? Can on-call locate a failure from logs and metrics? What happens on retry, duplicate run, partial failure or a race? |
| `product` | Product and engineering together | What problem does it solve, with which data or case? What happens if we do not build it, and who uses it how often? What is the smallest useful version, and what moves to a later phase? Does an existing mechanism already do this? Which edge cases are worth handling, and which do we document as unsupported? Who maintains it afterwards? |
| `arch` | System boundaries | Does the logic live in the right service or module, and why not the others? Do calls flow in one direction, without cycles? Where is the source of truth for each piece of data? Does one unit do too much, and would splitting it pay? How many places change when this changes? What happens on timeout, retry or a failed remote call; is compensation needed? |
| `api` | The consumer | Are names consistent with the rest of the API and self-explanatory? Is it too coarse or too chatty? Is a repeated call safe, or does it need an idempotency key? Can the caller decide the next step from the error alone? How are empty, oversized, wrong-type and concurrent inputs handled? Does an old client break, and does this need a new version? Could someone integrate from the docs alone? |
| `debt` | Time versus debt | How did earlier code solve this, and do we follow or change it now? Is the existing debt deliberate or accidental? Does it spread or grow over time? What does fixing it cost now versus later? What is the smallest change that works? How do old and new coexist during the switch? Is a good-enough middle option acceptable? |
| `maintain` | On-call, six months later | Is the intent clear without the commit history? Can a failure be traced from logs to a cause? Can the logic be tested, with dependencies replaced? Is each function or class a readable size? Will failures be loud, or silent? Does only one person understand it? Would the next person be afraid to change it, and why? |

Done when every question in the lens is answered or recorded as open.

### 4. Plan: frame the problem, then list everything

Before listing steps, write one line: "Asked for X; the underlying need may be
Y." If X and Y differ, or a fact you found breaks the premise, the first
decision is "which problem do we solve", with the evidence.

Then write a plan file (for example `plan.md` next to the task notes) with:

- **Steps.** One line each: what to do and its acceptance check, meaning which
  command output counts as passed. Mark points needing a human `[decision]`.
- **Inputs needed before the run.** Credentials, one-time codes, values you
  cannot look up. Look up everything you can first.
- **Destructive or irreversible actions.** List each one here for approval.
  Anything not listed is not done during the run.
- **Release line.** For code changes, which branch or tag production actually
  runs. If it differs from the main branch, getting the change onto it is its
  own step.
- **Fallbacks.** What to do if a step hits something unexpected: a host not on
  the list, a test that disproves the approach, a dropped connection.

If the input holds two changes that can ship separately, split them into two
plans and do one. Show the full list of decisions and their count before
asking the first.

### 5. Plan: settle decisions one at a time

- One decision per message. Open with "Decision N of M", two to four lines of
  background, facts found and related earlier answers, then the options with
  your recommendation and why.
- Skip a decision that earlier answers already settle; say which answer
  settles it.
- If one option is clearly better with no real trade-off, record it as decided
  and move on. Always ask for: anything irreversible, anything sent outside
  the team, writes to production, and anything not backward compatible.
- For a major decision (irreversible or externally visible), get an
  independent counter-review first: give a fresh reviewer the facts and the
  options but not your recommendation, and ask for evidence against each
  option. Weigh its evidence, not its vote; change the recommendation if the
  evidence breaks it.
- A new decision found later goes to the end of the list; update M.

### 6. Plan: run to the end

Once the last decision is answered, execute without asking again. For each
step: do it, run its acceptance check, fix, check again until it passes.

- Copy the steps into a todo list. A skipped step stays as
  `- [x] skip: <reason>`, never deleted, so a gap is visible at a glance.
- An unforeseen case: take the reversible, conservative option, continue, and
  log it under "Judgment calls".
- An unapproved destructive action: do not do it; log it under "Left for you".
- Stop mid-run only when a required input expires or is missing.

### 7. Plan: one human check at the end

Hold every outward action until now: replies, pull requests, pushes. Hand over
in one message: evidence per step (test output, diff, URL; "not verified" where
there is none), judgment calls, items left for the human, and drafts to send.
Send only after approval.

## Anti-patterns

- Asking what the code can answer. It wastes the human's turn and hides that
  you did not look.
- Several questions in one message. Answers get mixed, and the second
  question is decided without the background of the first.
- Questions without a recommendation. The human has to redo your analysis.
- Asking again during the run. If it was not decided up front, the plan was
  incomplete; log the call and keep the reversible option.
- Deleting skipped steps from the list. A skipped rule then looks like a
  followed rule.
- Reviewing the solution while the problem is wrong: a perfect lock for
  conflicts that never happen.

## Rubric link

Raises **Human-in-the-loop** and **Verification**, and on the personal side
**Problem Framing** and **Trade-off Management**. Evidence for a 3: a plan file
where every step has an acceptance check, decisions settled one at a time with
recommendations and evidence, irreversible actions listed for approval before
the run, skipped steps kept as `skip: reason`, and a review finding that
changed the design before code was written.

## Checklist

- [ ] Mode chosen; when unsure, plan mode
- [ ] Questions the code can answer were answered from the code
- [ ] Problem framed as "asked for X, need may be Y" before the steps
- [ ] Every step has an acceptance check; every destructive action is listed
- [ ] One decision per message, each with background and a recommendation
- [ ] Skipped steps kept as `skip: reason`
- [ ] Outward actions held until one final human check
