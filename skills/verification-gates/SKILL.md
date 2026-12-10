---
name: verification-gates
description: Decide what evidence must exist before work is called done or a bug fixed, scaled to the risk of the change, and which gates check it mechanically. Use when asked to write a PR description, release note or status update that says something is fixed or done; when the only evidence is one local run; when setting up "done" criteria or stop hooks for a coding agent; when "all tests pass" was not true or tests were loosened to go green; or when deciding who verifies a risky change.
---

# Verification gates

An agent's "done" is a claim, not evidence. **Done means a passing test run
made after the last edit, with evidence that grows with the risk of the
change, checked by someone other than the writer.** This skill prevents the
most common silent failure: a confident "verified" over code that changed
after the run, tests that were weakened to pass, or a list of ten items where
four were only half done.

This skill decides how much evidence a change needs and how it is gated.
Checking individual claims and commands before giving them is
[verify-first](../verify-first/SKILL.md); do not repeat it here.

## Method

### 1. Tier the change before you start

Tier by what the change touches, not by what the task description says. The
first matching row sets the minimum tier. The agent may raise a tier, never
lower it.

| Tier | Typical change |
|---|---|
| Critical | Writes to production or shared data; migrations and data fixes; auth, tokens, encryption; anything irreversible |
| High | Two or more repos or services; message contracts, queue config, cross-service APIs; one piece of data written to two stores |
| Medium | Business logic inside one service |
| Low | Docs, comments, notes; text that does not change behaviour |

Write the tier and its reason where the task is tracked: "Tier: High (changes
the order-created event payload)". Done means the tier is recorded before the
first edit.

### 2. Require the evidence for that tier

Each tier includes everything from the tiers above it in this table.

| Tier | Evidence before "done" |
|---|---|
| Low | Read the changed file back and confirm it landed complete |
| Medium | A test that failed before the change and passes after it, then the full suite green after the last edit |
| High | Acceptance criteria frozen before coding by a fresh-context agent (step 3); a mutation check on the changed lines; a real end-to-end call or integration test; deploy order and rollback written down |
| Critical | A human runs the write command after reading it; the agent only prepares it. What to watch after deploy, and when, is written down |

If a piece of evidence cannot be produced (no test harness, no staging), say
which one is missing and mark the item "not verified: <reason>". Never leave
it as "to be checked".

### 3. Freeze acceptance criteria before coding (High and above)

- A fresh-context agent writes them. Give it only the original request, the
  system contracts (routes, event payloads, schemas) and known incidents. Do
  not give it your plan or draft: it would inherit your blind spots.
- Save them to a file and record its hash. That is the frozen version.
- To change a criterion, keep the original, write why, re-check the tier and
  get a human to approve. Never lower the bar because the implementation
  cannot pass it.
- Each criterion needs a command whose output shows it holds. Config, file
  permissions and server settings count too: give a `grep`, `curl` or read
  command.

### 4. Check the tests themselves

A green suite proves nothing if the tests cannot fail.

- **Mutation check.** Mutate the changed lines (flip a condition, drop a
  call). Every mutant should make a test fail. For each survivor, add a test
  or write why it is acceptable.
- **Tamper check.** Treat these as weakening a test: fewer assertions, a new
  skip or expected-failure mark, fewer test cases, a changed expected value.
  Each needs a written reason in the final message, per file.
- **Neutralized runs.** `pytest || true`, `; exit 0`, `set +e` cannot fail.
  They never count as evidence.

### 5. The writer never verifies its own work

The context that wrote the change remembers "I edited that file" as "that
item is done". Send verification to a fresh agent that has not seen your
reasoning.

| Output | How a fresh agent verifies it |
|---|---|
| A file written | Reads it back: complete, right path, not truncated |
| Code | Runs the tests or the real path; judges behaviour, not appearance |
| A list of N required items | Gets the original N items, not your transcription, plus the current commit. Marks each "in effect", "changed but not in effect" or "not changed". For the middle one, it names which half is missing (old data not migrated, one consumer not updated) |
| A high-risk judgment | Does the work again independently; compare the two |
| A batch of findings | Tries to refute each one; keep only what survives |

Brief the verifier with its own rules: sub-agents do not inherit the main
agent's instructions. When it reports a negative ("this item has no
effect"), check one yourself before you accept it.

### 6. Gate "done" on recorded runs

At stop time, a gate compares the working tree with the last passing test run.

1. Record each test run with pass or fail and a fingerprint of the working
   tree (staged, unstaged and untracked content).
2. When the agent tries to finish: no code changes, or the last passing run
   matches the current tree, allows. Otherwise run a configured verify
   command and allow only on success, or block and name the files changed
   since the last pass.
3. Ignore paths that do not need tests (docs, notes).
4. After two blocks in a row, let the agent stop with a visible "finished
   without evidence" warning. A gate that can never be satisfied must not
   trap the session.

[scripts/stop_gate.py](scripts/stop_gate.py) does both halves: `run --
<test command>` records the run with a tree fingerprint, and `check` is the
stop hook. It ignores docs and notes, and lets the second stop in a row
through with a logged warning instead of running a verify command. It
records whatever command it is given (`run -- true` counts as a pass), and it
fires in any repository with uncommitted changes, so it is a reminder that
cannot be skipped silently, not proof that tests ran. Wiring for
Claude Code is in [references/claude-code.md](references/claude-code.md).

## Enforcement

| Rule | Layer | Why there |
|---|---|---|
| Tier table and evidence per tier | 2. Skill | A method for work that changes code, not every task |
| "Done needs a passing run after the last edit" | 3. Stop hook with tree fingerprint | Agents skip it when it is only text; the event has what is needed to check it |
| No weakened tests without a reason | 3. Stop hook reading the session's test-file diffs | Mechanical shape: assertion counts, skip marks, changed expected values |
| Frozen acceptance criteria | 3. Hook that blocks "done" while a criterion has no evidence | Criteria in a file can be checked against command output |
| Critical writes run by a human | 4. Permission deny or ask rule | Must hold however the request is phrased |
| Who verifies | 1. Instructions, plus a review step in the workflow | Judgment; a hook cannot tell who wrote what |

A gate that matches words in the transcript ("tested", "verified") is not
verification. It checks that the agent typed a word, not that a test ran.
Gate on recorded runs, diffs and exit codes.

Every gate needs a test that shows it blocks, and a replay of past sessions
that shows it does not block normal work. A gate that crashes must say so,
not fail open in silence.

## Anti-patterns

- "All tests pass" from a run made before the last edit. Fingerprint the tree.
- Rewriting the expected value until the test goes green. The bug is now
  encoded in the test.
- Asking the same context that wrote the code to review it. It confirms its
  own plan.
- Letting the implementer write the acceptance criteria after coding. The
  criteria will describe what was built, not what was asked.
- A stop hook that looks for the word "verified". The agent learns the word.
- Treating "another agent reviewed it" as proof. Each criterion still needs
  command output.

## Rubric link

Raises **Verification** and **Governance**. Evidence for a 3: a tier recorded
per change; a stop gate that blocked a stale "done" in a real session; a
tamper gate with a test that catches a loosened assertion; one High change
with criteria frozen before the first commit and a mutation report.

## Checklist

- [ ] The tier is recorded with a reason, and was not lowered
- [ ] The last passing test run is newer than the last edit
- [ ] Every new test was seen failing without the change
- [ ] Every weakened test has a written reason
- [ ] High and above: criteria were frozen before coding, by a fresh context
- [ ] A fresh agent, not the writer, verified the result
- [ ] Anything unverified is labelled "not verified: <reason>"
